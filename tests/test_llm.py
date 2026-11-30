import pytest

import llm


class _Client:
    def __init__(self, eroare=None):
        self.models = self
        self.eroare = eroare

    def list(self):
        if self.eroare:
            raise self.eroare


def _patch(monkeypatch, variante):
    it = iter(variante)

    def fals():
        v = next(it)
        if v == "lipsa":
            raise SystemExit("cheie lipsă")
        return _Client(v), "m", "x"

    monkeypatch.setattr(llm, "make_client", fals)


def test_alege_primul_care_raspunde(monkeypatch):
    _patch(monkeypatch, ["lipsa", ConnectionError("jos"), None])
    assert llm.alege_furnizor(["a", "b", "c"]) == "c"


def test_niciunul_nu_raspunde(monkeypatch):
    _patch(monkeypatch, ["lipsa", ConnectionError("jos")])
    with pytest.raises(SystemExit) as e:
        llm.alege_furnizor(["a", "b"])
    assert "a" in str(e.value) and "b" in str(e.value)
