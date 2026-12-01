"""Verifică un răspuns față de rezultatele tool-urilor: cifre, citări, verdicte fără sursă."""
import re

from rag import norm

_CITARE = re.compile(r"§\s*\d+|\bR\d+\b")
_NUMAR = re.compile(r"\d{1,3}(?:[.  ]\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?")
_VERDICT = re.compile(r"\b(?:ne)?eligibil|\bpoti\b|\bnu se poate\b|\b(?:nu )?este permis")
_SURSA = re.compile(r"\[(?:regulament §\d+|regula r\d+)\]")


def extrage_numere(text: str) -> list[float]:
    rezultat = []
    for t in _NUMAR.findall(_CITARE.sub(" ", text)):
        if "," in t:
            t = re.sub(r"[.  ]", "", t).replace(",", ".")
        elif re.fullmatch(r"\d{1,3}([.  ]\d{3})+", t):
            t = re.sub(r"[.  ]", "", t)
        rezultat.append(float(t))
    return rezultat


def _afis(a: float) -> str:
    return str(int(a)) if a == int(a) else str(a)


def verifica_raspuns(raspuns: str, rezultate: list[str]) -> list[str]:
    marcaje = []
    text_rez = "\n".join(rezultate)
    valori = extrage_numere(text_rez)
    vazute = set()
    for a in extrage_numere(raspuns):
        if a in vazute:
            continue
        vazute.add(a)
        tol = 1 if a >= 100 else 0.1
        if not any(abs(a - v) <= tol for v in valori):
            marcaje.append(f"Cifra {_afis(a)} din răspuns nu apare în rezultatele consultate.")
    for sim, n in dict.fromkeys(re.findall(r"(§|\bR)\s*(\d+)", raspuns)):
        patern = rf"§\s*{n}\b" if sim == "§" else rf"\bR{n}\b"
        if not re.search(patern, text_rez):
            marcaje.append(f"Citarea {sim}{n} nu apare în rezultatele consultate.")
    for prop in re.split(r"(?<=[.!?])\s+(?!\[)|\n", raspuns):
        p = norm(prop)
        if _VERDICT.search(p) and not _SURSA.search(p):
            marcaje.append(f"Verdict fără sursă citată: „{prop.strip()}”")
    return marcaje


def adauga_bloc(raspuns: str, marcaje: list[str]) -> str:
    if not marcaje:
        return raspuns
    return raspuns + "\n\nVerificare:\n" + "\n".join(f"- {m}" for m in marcaje)
