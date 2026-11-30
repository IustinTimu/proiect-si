"""Evaluare: rulează cazurile din cazuri.json prin AgentFinantare și scrie eval/rezultate_<furnizor>.md."""
import argparse
import asyncio
import json
import sys
from pathlib import Path

RADACINA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADACINA))

import llm  # noqa: E402
from rag import norm  # noqa: E402


def trecut(caz, raspuns, apeluri):
    r = norm(raspuns)
    return (all(i in apeluri for i in caz["instrumente"])
            and all(norm(t) in r for t in caz["contine"])
            and not any(norm(t) in r for t in caz["nu_contine"]))


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--furnizor", required=True)
    ap.add_argument("--pauza", type=float, default=5, help="secunde între cazuri (limite pe minut)")
    args = ap.parse_args()
    llm.alege_furnizor([args.furnizor])
    from agent_finantare import AgentFinantare  # după alegerea furnizorului

    cazuri = json.loads((RADACINA / "eval" / "cazuri.json").read_text(encoding="utf-8"))
    randuri, ok = [], 0
    async with AgentFinantare() as agent:
        for caz in cazuri:
            agent.reset()
            try:
                raspuns = await agent.ask(caz["intrebare"])
            except Exception as e:  # un caz picat nu oprește evaluarea
                raspuns = f"EROARE: {e}"
            t = trecut(caz, raspuns, agent.ultimele_apeluri)
            ok += t
            randuri.append(f"| {caz['id']} | {caz['intrebare']} | {', '.join(agent.ultimele_apeluri) or '-'} "
                           f"| {'da' if t else 'nu'} | {len(agent.ultimele_marcaje)} |")
            print(randuri[-1], flush=True)
            await asyncio.sleep(args.pauza)
    tabel = "\n".join(["| id | întrebare | instrumente | trecut | marcaje |", "|---|---|---|---|---|", *randuri,
                       "", f"Trecute: {ok}/{len(cazuri)}"])
    (RADACINA / "eval" / f"rezultate_{args.furnizor}.md").write_text(tabel + "\n", encoding="utf-8")
    print(tabel)


asyncio.run(main())
