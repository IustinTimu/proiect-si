import asyncio

import pytest
from fastmcp import Client

from svc_finantare import mcp


def apel(nume, args, **kw):
    async def go():
        async with Client(mcp) as c:
            return await c.call_tool(nume, args, **kw)
    return asyncio.run(go())


def test_patru_instrumente_doar_citire():
    async def go():
        async with Client(mcp) as c:
            return await c.list_tools()
    tools = asyncio.run(go())
    assert {t.name for t in tools} == {"cauta_regulament", "citeste_buget", "verifica_buget", "get_reguli"}
    assert all(t.annotations.read_only_hint for t in tools)


def test_verifica_buget_plafon():
    r = apel("verifica_buget", {"fisier": "buget_plafon.csv"}).structured_content
    assert r["incalcari"][0]["regula"] == "R1"


def test_verifica_buget_ok():
    assert apel("verifica_buget", {"fisier": "buget_ok.csv"}).structured_content["ok"] is True


def test_cauta_intoarce_sectiunea():
    r = apel("cauta_regulament", {"intrebare": "convenții civile"}).structured_content["result"]
    assert r[0]["sectiune"] == "§6"


@pytest.mark.parametrize("f", ["../.env", "/etc/passwd", "nu_exista.csv"])
def test_cale_refuzata(f):
    r = apel("verifica_buget", {"fisier": f}, raise_on_error=False)
    assert r.is_error and "bugete/" in r.content[0].text


def test_format_invalid_e_eroare_de_instrument():
    r = apel("citeste_buget", {"fisier": "buget_format.csv"}, raise_on_error=False)
    assert r.is_error and "R6" in r.content[0].text
