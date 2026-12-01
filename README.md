# Asistent pentru cereri de finanțare BRD HUB START

Agent în linia de comandă (Laboratorul 7 SI) cu propriul server MCP (`svc_finantare.py`). Răspunde la întrebări despre regulamentul BRD HUB START și verifică bugetele din `bugete/` față de reguli (R1–R5). Un verificator (`verificare.py`) controlează cifrele și citările din răspuns și adaugă un bloc „Verificare” când ceva nu se potrivește cu rezultatele instrumentelor.

## Instalare

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # completează GEMINI_API_KEY
```

Opțional, local: instalează Ollama (`brew install ollama`), apoi `ollama pull qwen3:1.7b` (sau alt model de până la 8B, ex. `qwen2.5:7b`). `LLM_PROVIDERS=gemini,ollama` încearcă furnizorii în ordine și îl alege pe primul care răspunde.

## Rulare

- `python chat.py`: conversația (comenzi `/instrumente`, `/prompt`, `/reset`, `/iesire`)
- `npx @modelcontextprotocol/inspector --web --protocol-era modern python svc_finantare.py`: serverul MCP în Inspector
- `pytest`: testele
- Evaluarea: `python eval/ruleaza.py --furnizor gemini|ollama [--pauza 5]` (vezi „Evaluare”)

## Exemple

```
Tu: Verifică bugetul buget_conventie.csv
Agent: ... Încălcare R4 (linia 1.2): posibil contract cu persoană fizică [regula R4] ...
Tu: Pot plăti un trainer cu convenție civilă?
Agent: Nu, serviciile prin convenție civilă sunt excluse [regulament §6].
Tu: Ce spune regulamentul despre costurile neeligibile?
Agent: (fragmentele găsite, cu [regulament §N])
```

## Structura

- `svc_finantare.py`: server MCP (stdio): `cauta_regulament`, `citeste_buget`, `verifica_buget`, `get_reguli`
- `rag.py`, `buget.py`: căutare în regulament și reguli pe buget
- `verificare.py`: verificarea răspunsului față de rezultatele instrumentelor
- `agent.py`, `discovery.py`, `llm.py`: agentul și conectorul din Lab. 7 (`llm.alege_furnizor` alege furnizorul)
- `agent_finantare.py`: `AgentFinantare` (server stdio + verificare)
- `chat.py`: bucla de chat
- `documente/`, `bugete/`, `tests/`

## Evaluare

13 cazuri în `eval/cazuri.json` (B1–B5 bugete inventate, B6 bugetul real BRD al asociației, transcris în `bugete/buget_asus_real.csv`, Q1–Q5 regulament, N1–N2 întrebări fără răspuns în regulament). Un caz trece dacă instrumentele cerute au fost apelate și textele din `contine` apar (iar cele din `nu_contine` nu apar) în răspuns. Rezultatele complete: `eval/rezultate_<furnizor>.md`.

| Furnizor | Model | Trecute | Marcaje (verificare) |
|---|---|---|---|
| Gemini | gemini-3.5-flash-lite | 12/12 (rularea finală; prima rulare: 10/12) | 1 (B5, R4 euristic) |
| Ollama | qwen3:1.7b | _de completat_ | _de completat_ |

Ollama nu a fost rulat (nu e instalat). După `brew install ollama && ollama pull qwen3:1.7b`: `python eval/ruleaza.py --furnizor ollama` și copiază rezultatul în tabel.

Rezultatele depind de model (nedeterminist). Prima rulare cu Gemini a avut 10/12:
- B1: răspunsul a citat „[regula R1-R5]” deși nu există încălcări, deci `nu_contine: R1` a picat (verificatorul a marcat și el citarea). Cauză: formulare a modelului, nu eroare de buget.
- Q3: instrumentul a fost apelat, dar răspunsul nu conținea „10 luni”; cauza nu a fost investigată (rularea a avut mai multe reîncercări 429), iar la rulările următoare a trecut.
