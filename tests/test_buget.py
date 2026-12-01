from pathlib import Path

import pytest

from buget import BugetInvalid, citeste, numar_ro, verifica

B = Path("bugete")


def regulile(cale):
    return [i["regula"] for i in verifica(citeste(cale))["incalcari"]]


def test_buget_ok():
    v = verifica(citeste(B / "buget_ok.csv"))
    assert v["ok"] and v["total"] == 44000 and v["procent_dezvoltare"] == 45.45
    assert v["incalcari"] == [] and v["avertismente"] == []
    assert v["marje"] == {"pana_la_plafon": 31000, "maxim_in_afara_dezvoltarii": 6000}
def test_plafon():         assert regulile(B / "buget_plafon.csv") == ["R1"]
def test_dezvoltare_mic(): assert regulile(B / "buget_dezvoltare_mic.csv") == ["R2"]
def test_echipament():     assert regulile(B / "buget_echipament.csv") == ["R3"]
def test_conventie_si_amenda():
    v = verifica(citeste(B / "buget_conventie.csv"))
    assert [i["regula"] for i in v["incalcari"]] == ["R4"] and not v["ok"]
    assert "de verificat de om" in v["incalcari"][0]["detalii"]
    assert [a["regula"] for a in v["avertismente"]] == ["R5"]
def test_format_aduna_toate_problemele():
    with pytest.raises(BugetInvalid) as e: citeste(B / "buget_format.csv")
    assert len(e.value.probleme) == 2 and all(p.startswith("R6:") for p in e.value.probleme)
@pytest.mark.parametrize("t,v", [("1234", 1234), ("1234.5", 1234.5), ("1234,5", 1234.5), ("1.234,50", 1234.5), ("44 000", 44000), ("44.000", 44000), ("1.234.567", 1234567), ("123,500", 123.5), ("1,234", 1.234), ("0,125", 0.125), ("12,345", 12.345)])
def test_numar_ro(t, v): assert numar_ro(t) == v
def test_buget_gol(tmp_path):
    f = tmp_path / "g.csv"; f.write_text("cod_linie,descriere,unitate,numar,cost_unitar\n", encoding="utf-8")
    with pytest.raises(BugetInvalid, match="gol"): citeste(f)
def test_diacritice_si_majuscule(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("cod_linie,descriere,unitate,numar,cost_unitar\n5.1,CONVENTIE CIVILA trainer,contract,1,1000\n", encoding="utf-8")
    assert "R4" in [i["regula"] for i in verifica(citeste(f))["incalcari"]]
@pytest.mark.parametrize("t", ["1,234.50", "1.23,5"])
def test_numar_ro_respinge_format_ambiguu(t):
    with pytest.raises(ValueError): numar_ro(t)
def test_exact_40_la_suta_nu_e_incalcare(tmp_path):
    f = tmp_path / "e.csv"
    f.write_text("cod_linie,descriere,unitate,numar,cost_unitar\n1.1,Catering,contract,1,1.8\n5.1,Trainer SRL,contract,1,1.2\n", encoding="utf-8")
    v = verifica(citeste(f))
    assert v["total"] == 3 and "R2" not in [i["regula"] for i in v["incalcari"]]
    assert v["marje"]["maxim_in_afara_dezvoltarii"] == 0


def test_buget_real_asus():
    # bugetul real BRD HUB START al asociației: 39,91% dezvoltare și două echipamente de fix 5.000 lei
    v = verifica(citeste(B / "buget_asus_real.csv"))
    assert v["total"] == 74890 and v["procent_dezvoltare"] == 39.91
    assert [(i["regula"], i["linie"]) for i in v["incalcari"]] == [("R2", None), ("R3", "2.1"), ("R3", "2.2")]
