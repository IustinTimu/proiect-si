"""Serverul MCP al asistentului de finanțare BRD HUB START (stdio).

Instrumente (doar citire): cauta_regulament, citeste_buget, verifica_buget, get_reguli.
Test în Inspector: npx @modelcontextprotocol/inspector --web --protocol-era modern python svc_finantare.py
"""
import os
import re
from pathlib import Path
from typing import Annotated

os.environ.setdefault("FASTMCP_LOG_LEVEL", "WARNING")  # fără mesajul „Starting MCP server" în chat
from fastmcp import FastMCP  # noqa: E402
from fastmcp.exceptions import ToolError  # noqa: E402
from pydantic import Field  # noqa: E402

import buget  # noqa: E402
from rag import Index  # noqa: E402

BUGETE = Path(__file__).parent / "bugete"
CITIRE = {"readOnlyHint": True}

mcp = FastMCP("ro.usv.si/finantare", version="1.0.0")
index = Index.construieste()  # o dată, la pornire; fără index.json


def _linii(fisier: str) -> list[dict]:
    cale = (BUGETE / fisier).resolve()
    if not cale.is_relative_to(BUGETE.resolve()) or not cale.is_file():
        raise ToolError(f"Fișierul {fisier!r} nu este în bugete/ sau nu există.")
    try:
        return buget.citeste(cale)
    except buget.BugetInvalid as e:
        raise ToolError("Buget invalid: " + "; ".join(e.probleme))


@mcp.tool(annotations=CITIRE)
def cauta_regulament(
    intrebare: str,
    k: Annotated[int, Field(ge=1, le=8, description="Câte fragmente se întorc.")] = 3,
) -> list[dict]:
    """Caută în regulamentul BRD HUB START fragmentele potrivite întrebării. Fiecare are
    `sectiune` (§N), care trebuie citată în răspuns."""
    return [
        {"sectiune": (m.group() if (m := re.search(r"§\d+", r["titlu"])) else None),
         "titlu": r["titlu"], "text": r["text"], "scor": r["scor"]}
        for r in index.cauta(intrebare, k=k, metoda="bm25")
    ]


@mcp.tool(annotations=CITIRE)
def citeste_buget(fisier: str) -> dict:
    """Citește un buget CSV din bugete/ (nume de fișier): linii, subtotaluri pe categorii 1-5 și total."""
    linii = _linii(fisier)
    sub = buget.subtotaluri(linii)
    return {"linii": linii, "subtotaluri": {str(c): v for c, v in sub.items()},
            "total": round(sum(sub.values()), 2)}


@mcp.tool(annotations=CITIRE)
def verifica_buget(fisier: str) -> dict:
    """Verifică un buget din bugete/ după regulile R1-R5 (încălcări și avertismente, cu secțiunea §)."""
    return buget.verifica(_linii(fisier))


@mcp.tool(annotations=CITIRE)
def get_reguli() -> list[dict]:
    """Lista regulilor R1-R6 aplicate la verificarea bugetului."""
    return buget.REGULI


if __name__ == "__main__":
    mcp.run(show_banner=False)
