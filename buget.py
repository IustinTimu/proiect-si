"""Regulile bugetului BRD HUB START: citirea CSV-ului și verificarea lui (fără MCP, fără LLM)."""
import csv
import re
from pathlib import Path

from rag import norm

PLAFON = 75000
PROCENT_DEZVOLTARE = 0.40  # minim, din total
PRAG_INVENTAR = 5000
CUVINTE_R4 = ["conventie civila", "persoana fizica"]
CUVINTE_R5 = ["amenda", "penalitat", "dobanda", "premiu", "bursa", "leasing", "teren", "cladire", "curs valutar"]
COLOANE = ["cod_linie", "descriere", "unitate", "numar", "cost_unitar"]

REGULI = [
    {"id": "R1", "descriere": f"Totalul bugetului nu depășește {PLAFON} RON.", "sectiune": "§2", "tip": "incalcare"},
    {"id": "R2", "descriere": "Categoria 5 (Dezvoltare organizațională) reprezintă cel puțin 40% din total.", "sectiune": "§6", "tip": "incalcare"},
    {"id": "R3", "descriere": f"O linie de echipament (categoria 2) cu cost unitar >= {PRAG_INVENTAR} lei nu este eligibilă.", "sectiune": "§6", "tip": "incalcare"},
    {"id": "R4", "descriere": "Contractele de servicii cu persoane fizice (convenții civile) sunt excluse.", "sectiune": "§6", "tip": "incalcare"},
    {"id": "R5", "descriere": "Costuri neeligibile (amenzi, penalități, dobânzi, premii/burse, leasing, terenuri, clădiri, diferențe de curs).", "sectiune": "§6", "tip": "avertisment"},
    {"id": "R6", "descriere": "Fișierul CSV are formatul corect (coloane, numere, coduri de linie 1-5, cel puțin o linie).", "sectiune": None, "tip": "eroare de format"},
]


class BugetInvalid(ValueError):
    def __init__(self, probleme: list[str]):
        super().__init__("; ".join(probleme))
        self.probleme = probleme


def numar_ro(text: str) -> float:
    t = text.strip().replace(" ", "").replace(" ", "")
    if "," in t:  # virgula e separator zecimal, punctul doar de mii
        if not re.fullmatch(r"(\d{1,3}(\.\d{3})+|\d+),\d+", t):
            raise ValueError(f"număr invalid: {text!r}")
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):  # 44.000 = mii (doar fara virgula)
        t = t.replace(".", "")
    if not re.fullmatch(r"\d+(\.\d+)?", t):
        raise ValueError(f"număr invalid: {text!r}")
    return float(t)


def citeste(cale: Path) -> list[dict]:
    with open(cale, encoding="utf-8-sig", newline="") as f:
        citit = csv.DictReader(f)
        lipsa = [c for c in COLOANE if c not in (citit.fieldnames or [])]
        if lipsa:
            raise BugetInvalid([f"R6: coloane lipsă: {', '.join(lipsa)}"])
        randuri = list(citit)
    probleme, linii = [], []
    for n, r in enumerate(randuri, start=2):  # n = numărul liniei din fișier
        cod = (r["cod_linie"] or "").strip()
        if not re.fullmatch(r"[1-5]\.\d+", cod):
            probleme.append(f"R6: linia {n}: cod_linie invalid {cod!r} (se așteaptă 1.1 ... 5.x)")
        try:
            numar, cost = numar_ro(r["numar"] or ""), numar_ro(r["cost_unitar"] or "")
        except ValueError as e:
            probleme.append(f"R6: linia {n}: {e}")
            continue
        if re.fullmatch(r"[1-5]\.\d+", cod):
            linii.append({"cod_linie": cod, "categorie": int(cod[0]), "descriere": (r["descriere"] or "").strip(),
                          "unitate": (r["unitate"] or "").strip(), "numar": numar, "cost_unitar": cost,
                          "cost_total": round(numar * cost, 2)})
    if not randuri:
        probleme.append("R6: bugetul este gol (nicio linie)")
    if probleme:
        raise BugetInvalid(probleme)
    return linii


def subtotaluri(linii: list[dict]) -> dict[int, float]:
    s = {c: 0.0 for c in range(1, 6)}
    for l in linii:
        s[l["categorie"]] = round(s[l["categorie"]] + l["cost_total"], 2)
    return s


def verifica(linii: list[dict]) -> dict:
    sub = subtotaluri(linii)
    total = round(sum(sub.values()), 2)
    incalcari, avertismente = [], []
    if total > PLAFON:
        incalcari.append({"regula": "R1", "linie": None, "detalii": f"Totalul {total} depășește plafonul de {PLAFON}."})
    if round(sub[5] - PROCENT_DEZVOLTARE * total, 2) < 0:
        incalcari.append({"regula": "R2", "linie": None,
                          "detalii": f"Categoria 5 are {sub[5]} ({round(100 * sub[5] / total, 2)}%), sub minimul de 40% din {total}."})
    for l in linii:
        if l["categorie"] == 2 and l["cost_unitar"] >= PRAG_INVENTAR:
            incalcari.append({"regula": "R3", "linie": l["cod_linie"],
                              "detalii": f"Echipament cu cost unitar {l['cost_unitar']} >= {PRAG_INVENTAR}."})
        text = norm(l["descriere"] + " " + l["unitate"])
        for cuv in CUVINTE_R4:
            if cuv in text:
                incalcari.append({"regula": "R4", "linie": l["cod_linie"],
                                  "detalii": f"Posibil contract cu persoană fizică („{cuv}”): de verificat de om."})
                break
        for cuv in CUVINTE_R5:
            if cuv in text:
                avertismente.append({"regula": "R5", "linie": l["cod_linie"],
                                     "detalii": f"Posibil cost neeligibil („{cuv}”)."})
                break
    return {
        "total": total,
        "procent_dezvoltare": round(100 * sub[5] / total, 2) if total else 0.0,
        "incalcari": incalcari,
        "avertismente": avertismente,
        "marje": {"pana_la_plafon": round(max(0, PLAFON - total), 2),
                  "maxim_in_afara_dezvoltarii": round(max(0, min(sub[5] / PROCENT_DEZVOLTARE - total, PLAFON - total)), 2)},
        "ok": not incalcari,
    }
