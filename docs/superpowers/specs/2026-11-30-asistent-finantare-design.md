# Asistent pentru cereri de finanțare (BRD HUB START) — design

Data: 2026-11-30 · Materia: Sisteme Inteligente, proiect final

## 1. Intenția și de ce

Studentul face voluntariat într-o asociație studențească și scrie cereri de finanțare.
Cea mai frecventă problemă: bugete respinse sau corectate pentru greșeli care se puteau
prinde înainte de depunere (procentul de dezvoltare organizațională, echipamente peste
pragul de obiect de inventar, costuri neeligibile, plafonul grantului) și întrebări de tipul
„pot pune X pe buget?”, la care răspunsul este în regulament, dar greu de găsit.

Proiectul: un agent CLI care răspunde la întrebări despre regulamentul BRD HUB START
2026–2027 și verifică un buget, **cu sursă pentru fiecare verdict**. Cifrele și regulile
verificabile se calculează în cod, nu de model.

Este, în același timp, proiectul pentru materie: trebuie să respecte cerințele comune din
„Listă proiecte SI, 2026-2027” (vezi §4).

## 2. Scenariu

Utilizatorul (un membru al asociației) scrie, de exemplu:

- „Pot pune pe buget tricouri pentru voluntari?”
- „Putem plăti un trainer care e persoană fizică, cu convenție civilă?”
- „Verifică bugetul din `bugete/buget_ok.csv`.”
- „Câți bani mai pot pune la echipamente fără să stric procentul de 40%?”

Agentul alege instrumentele, răspunde în română și citează: `[regulament §6]` pentru o
secțiune din regulament sau `[regula R2]` pentru o regulă verificată în cod.

## 3. Obiective, non-obiective, anti-obiective

**Obiective**
- Q&A pe regulament prin RAG, cu citarea secțiunii.
- Verificarea unui buget CSV după regulile codificate (§6.3), cu raport structurat.
- Pas de verificare a răspunsului: afirmații fără sursă și cifre neconfirmate sunt marcate.
- Toate cerințele comune ale proiectului (§4).

**Non-obiective**
- Citirea directă a fișierului Excel (Anexa 1b) sau a PDF-ului — eventual la final, dacă rămâne timp.
- Alți finanțatori sau extragerea automată a regulilor de către model.
- Scrierea cererii de finanțare (Anexa 1a) de către agent.
- Interfață grafică.

**Anti-obiective** (ar face proiectul un eșec chiar dacă „merge”)
- Un verdict de eligibilitate fără sursă, prezentat ca sigur.
- O sumă sau un procent calculat de model și diferit de cel calculat în cod.
- Bugetul real al asociației trimis la un model din cloud: testele și demonstrația folosesc
  numai bugete inventate.

## 4. Constrângeri (din cerințele comune ale proiectului)

- Python, `venv`, `requirements.txt`, `.env.example`; nicio cheie în repository.
- Server MCP propriu (FastMCP, ca în laboratoare), testat separat cu MCP Inspector,
  apoi folosit de agent prin conector.
- Agentul: `MAX_STEPS`; erorile instrumentelor returnate modelului ca date; retry cu backoff
  la erori temporare ale furnizorului (există deja în `llm.py`, `RETRY_STATUS`).
- Cel puțin doi furnizori: Gemini (cloud) și Ollama (local). Ollama nu este instalat încă pe
  Mac-ul studentului (16 GB RAM: un model de 3–8B, de ex. `qwen2.5:7b` sau `llama3.2:3b`).
  „Selectează agentul funcțional din lista de furnizori”: la pornire, agentul încearcă
  furnizorii din `.env` în ordine și îl folosește pe primul care răspunde.
- Evaluare proprie: minimum 10 cazuri de test cu rezultat așteptat + tabel final.
- Livrabile: cod, `README.md`, raport 2–3 pagini, video de 5 minute.
- Folderul proiectului: `/Users/iustin/Documents/Facultate/SI/proiect-si/`, mediul virtual din
  `lab1-si` (sau propriu, din `requirements.txt`).

## 5. Abordări luate în calcul

| Abordare | Pe scurt | De ce da / nu |
|---|---|---|
| **A. CSV + Markdown + reguli în cod** (aleasă) | regulamentul ca `.md` pe secțiuni, bugetul ca CSV cu coloanele Anexei 1b, regulile verificabile codificate | refolosește cel mai mult din laboratoare; teste ușor de scris; accentul cade pe agent și verificare |
| B. Excel + PDF direct | `openpyxl` + `pypdf` | mai realist, dar timpul se duce pe parsarea șablonului (celule unite, liste derulante) |
| C. Agent generic, reguli extrase de model | modelul transformă orice regulament în JSON de reguli | pierde garanția „regulile sunt verificate în cod”; greu de evaluat |

Studentul a ales **A**.

## 6. Ce s-a decis despre cum se construiește

### 6.1 Arhitectură (refolosire din laboratoare)

```
chat.py ──> AgentFinantare (agent.py din lab. 4–7, MAX_STEPS, call_tool, log jsonl)
              │  conector: llm.py (Gemini / Ollama / mock), retry existent
              ├─ server MCP propriu: svc_finantare.py (stdio, FastMCP)
              │     cauta_regulament · citeste_buget · verifica_buget · get_reguli
              └─ verificator: verificare.py (pas după răspunsul modelului)
```

- RAG: `rag.py` din lab. 6 (fragmentare pe `##`, BM25 + embeddings), pe `documente/regulament_brd.md`.
- `documente/regulament_brd.md` se scrie o singură dată, din
  `~/Downloads/Regulament de finanțare BRD HUB START 26-27.docx.pdf` (conversie manuală,
  textul copiat fără rescriere). Fiecare secțiune a PDF-ului devine un titlu
  `## §N Titlu` cu **aceeași numerotare ca în PDF** (§1–§10), ca citările `[regulament §N]`,
  coloana „Sursa” a regulilor și cazurile de evaluare să indice aceeași secțiune. *(decizia autorului)*
- Serviciile clădirii din lab. 4 nu se mai folosesc; agentul pornește doar serverul propriu.
- Garda din lab. 7: nu e necesară (nu există instrumente cu efecte). Toate instrumentele sunt
  doar de citire (`readOnlyHint: true`).

### 6.2 Instrumentele serverului MCP

| Instrument | Intrare | Ieșire |
|---|---|---|
| `cauta_regulament(intrebare, k=3)` | text | fragmente `{sectiune, titlu, text, scor}` |
| `citeste_buget(fisier)` | cale CSV din `bugete/` | liniile, cu `cost_total = numar × cost_unitar` calculat în cod, și subtotalurile pe categorii 1–5 |
| `verifica_buget(fisier)` | cale CSV | `{total, procent_dezvoltare, incalcari: [{regula, linie, detalii}], avertismente: [...], marje, ok}` |
| `get_reguli()` | — | lista regulilor codificate (id, descriere, secțiunea din regulament) |

`marje` răspunde la întrebări ca „câți bani mai pot pune la echipamente fără să stric
procentul de 40%?”, fără ca modelul să facă aritmetica: `{pana_la_plafon, maxim_in_afara_dezvoltarii}`.
Prima este cât se mai poate adăuga până la 75.000 RON. A doua este cât se mai poate adăuga
în categoriile 1–4 fără ca dezvoltarea să scadă sub 40%, adică dezvoltare/0,4 − total, limitat
și de plafon. *(decizia autorului; numărul de instrumente rămâne 4)*

Fișierele se citesc numai din `bugete/` (cale validată: fără `..`, fără căi absolute).

### 6.3 Regulile codificate (din regulament)

| Id | Regula | Sursa | Tip |
|---|---|---|---|
| R1 | total ≤ 75.000 RON | §2 | încălcare |
| R2 | categoria 5 (Dezvoltare organizațională) = 40% din total | §6 | încălcare dacă < 40% (vezi nota) |
| R3 | o linie de echipament (categoria 2) cu cost unitar ≥ 5.000 lei nu e eligibilă | §6 | încălcare |
| R4 | contracte de servicii cu persoane fizice (convenții civile) sunt excluse | §6 | încălcare, după cuvinte-cheie în descriere/unitate |
| R5 | costuri neeligibile: amenzi, penalități, dobânzi, premii/burse în bani, leasing, terenuri, clădiri, diferențe de curs | §6 | avertisment, după cuvinte-cheie |
| R6 | coloane lipsă, numere invalide, cod linie inexistent | — | eroare de format |

Nota R2: regulamentul spune „o alocare de 40% din bugetul total”. Interpretarea aleasă:
minimum 40%. Se scrie explicit în raport ca interpretare.

„Total” înseamnă suma solicitată de la finanțator. Regulamentul spune „Nu se solicită
co-finanțare” (§2) și „Bugetul va cuprinde exclusiv costurile ce urmează a fi acoperite din
finanțarea obținută” (§6), deci CSV-ul nu are coloană de sursă de finanțare.

R4 și R5 sunt euristici pe cuvinte-cheie: marcate în raport ca „de verificat de om”,
nu ca verdict sigur. O potrivire R4 este totuși încălcare și face `ok=false`, iar R5 rămâne
avertisment și nu schimbă `ok`. *(decizia autorului)*

R6, „cod linie inexistent”, înseamnă: formatul nu e `<categorie>.<n>` sau categoria nu e între
1 și 5. Lista fixă de linii din Anexa 1b nu se folosește. *(decizia autorului)*

### 6.4 Formatul bugetului CSV

Coloane (din Anexa 1b): `cod_linie,descriere,unitate,numar,cost_unitar`.
`cod_linie` are forma `<categorie>.<n>` (1–5). Totalul liniei și subtotalurile le calculează
codul; nu se citesc din fișier.

### 6.5 Componenta distinctivă: răspuns verificabil

După ce modelul redactează răspunsul, `verificare.py`:
1. extrage toate valorile numerice afirmate (sume în lei/RON, procente) și le compară cu
   rezultatele instrumentelor din aceeași întrebare (toleranță de rotunjire 1 leu / 0,1%);
2. verifică faptul că fiecare frază cu verdict de eligibilitate („eligibil”, „nu este eligibil”,
   „poți”, „nu poți”) conține o citare `[regulament §N]` sau `[regula RN]`, iar secțiunea sau
   regula citată a apărut efectiv în rezultatele instrumentelor;
3. adaugă la finalul răspunsului un bloc „Verificare”: ce cifre și ce citări nu au putut fi
   confirmate. Răspunsul nu se rescrie, doar se marchează.

Verificarea se face în cod (regex + comparații), nu cu un al doilea apel la model.

### 6.6 Evaluarea

`eval/cazuri.json` + `eval/ruleaza.py`, minimum 12 cazuri, fiecare cu rezultatul așteptat
verificat automat (instrumente apelate, încălcări găsite, citare prezentă, „nu am găsit”):
- 5 bugete inventate în `bugete/`: unul corect, unul peste 75.000, unul cu dezvoltare sub 40%,
  unul cu laptop de 6.000 lei, unul cu convenție civilă și o amendă;
- 5 întrebări despre regulament cu răspuns cunoscut (activități eligibile, co-finanțare,
  durată maximă, avans 95%, termen raport final);
- 2 întrebări la care răspunsul corect este „Nu am găsit informația în regulament.”

Tabelul final: caz × furnizor (Gemini, Ollama) × trecut/picat, plus numărul de marcaje ale verificatorului.

## 7. Lăsat la alegerea constructorului

- Numele exacte ale fișierelor și claselor, cu excepția celor de mai sus.
- Lista exactă de cuvinte-cheie pentru R4/R5 și formatul precis al raportului JSON.
- Promptul de sistem (pe modelul `SYSTEM_RAG` din lab. 6: răspunde din surse, citează,
  „Nu am găsit...”).
- Modelul Ollama concret (în laboratoare era `qwen3:1.7b`; înainte de evaluare se verifică pe
  2–3 cazuri că modelul ales apelează instrumentele corect), și dacă se folosește BM25, embeddings sau ambele pentru RAG.
- Structura README-ului și a raportului.
