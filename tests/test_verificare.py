from verificare import adauga_bloc, extrage_numere, verifica_raspuns

REZ = ['{"total": 44000.0, "procent_dezvoltare": 45.45, "incalcari": [], "ok": true}',
       '[{"sectiune": "§6", "text": "Sunt excluse contractele ... persoană fizică"}]']


def test_cifre_confirmate_scrise_romaneste():
    assert verifica_raspuns("Totalul este 44.000 lei, adică 45,45% dezvoltare [regula R2].", REZ + ['{"regula":"R2"}']) == []


def test_cifra_inventata():
    m = verifica_raspuns("Totalul este 52.000 lei.", REZ)
    assert len(m) == 1 and "52" in m[0]


def test_citare_dupa_punct():
    assert verifica_raspuns('Trainerul nu este eligibil. [regulament §6]', ['{"sectiune": "§6"}']) == []


def test_verdict_fara_sursa():
    assert len(verifica_raspuns("Trainerul cu convenție civilă nu este eligibil.", REZ)) == 1


def test_verdict_cu_sursa_gasita():
    assert verifica_raspuns("Convenția civilă nu este eligibilă [regulament §6].", REZ) == []


def test_citare_care_nu_a_fost_cautata():
    m = verifica_raspuns("Nu se cere co-finanțare [regulament §2].", REZ)
    assert len(m) == 1 and "§2" in m[0]


def test_bloc_doar_cand_exista_marcaje():
    assert adauga_bloc("ok", []) == "ok"
    assert adauga_bloc("x", ["y"]).endswith("Verificare:\n- y")


def test_formate_romanesti():
    assert extrage_numere("75.000 RON, 45,45%, 44 000 lei, 1.234,50 lei, 12 [regula R2] §6") == [75000, 45.45, 44000, 1234.5, 12]
    assert extrage_numere('{"total": 44000.0, "p": 45.45}') == [44000.0, 45.45]


def test_toleranta():
    assert verifica_raspuns("Total 44.000 lei.", ['{"t": 44000.9}']) == []
    assert len(verifica_raspuns("Procent 45,6%.", REZ)) == 1
