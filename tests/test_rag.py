from rag import Index


def test_conventie_civila_gaseste_sectiunea_6():
    r = Index.construieste().cauta("convenții civile persoană fizică", k=3, metoda="bm25")
    assert r and "§6" in r[0]["titlu"]


def test_cofinantare_gaseste_sectiunea_2():
    r = Index.construieste().cauta("co-finanțare", k=3, metoda="bm25")
    assert any("§2" in f["titlu"] for f in r)


def test_intrebare_fara_legatura_nu_gaseste_nimic():
    assert Index.construieste().cauta("abonament sală fitness", k=3, metoda="bm25") == []
