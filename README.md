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
- `npx @modelcontextprotocol/inspector python svc_finantare.py`: serverul MCP în Inspector
- `pytest`: testele
- Evaluarea: se adaugă într-un pas următor.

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
