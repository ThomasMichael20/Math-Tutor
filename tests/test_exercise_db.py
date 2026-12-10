"""TDD-Tests für app/tutor/exercise_db.py."""

from app.tutor.exercise_db import ExerciseDB, get_db, DBExercise


def test_db_loads():
    db = ExerciseDB()
    assert len(db.all()) > 0


def test_db_has_three_inhaltsfelder():
    db = ExerciseDB()
    infelder = db.inhaltsfelder()
    assert len(infelder) == 3
    ids = {i["id"] for i in infelder}
    assert ids == {"A", "G", "S"}


def test_inhaltsfeld_A_count():
    db = ExerciseDB()
    a_tasks = db.by_inhaltsfeld("A")
    # A1: 5, A2: 5, A3: 3 = 13
    assert len(a_tasks) == 13


def test_inhaltsfeld_G_count():
    db = ExerciseDB()
    g_tasks = db.by_inhaltsfeld("G")
    # G1: 3, G2: 3 = 6
    assert len(g_tasks) == 6


def test_inhaltsfeld_S_count():
    db = ExerciseDB()
    s_tasks = db.by_inhaltsfeld("S")
    # S1: 3, S2: 4 = 7
    assert len(s_tasks) == 7


def test_total_count():
    db = ExerciseDB()
    assert len(db.all()) == 13 + 6 + 7  # 26


def test_filter_by_stufe():
    db = ExerciseDB()
    ef = db.by_stufe("EF")
    qp = db.by_stufe("QP")
    lk = db.by_stufe("LK")
    # EF: A1(5) + G1(3) + S1(3) = 11
    assert len(ef) == 11
    # QP: A2-1,2,3,5(4) + A3-1,2(2) + G2(3) + S1(3) + S2-1,2(2) = 14
    assert len(qp) == 14
    # LK: A2 alle 5 + A3 alle 3 + G2 alle 3 + S2 alle 4 = 15
    assert len(lk) == 15


def test_filter_by_schwierigkeit():
    db = ExerciseDB()
    leicht = db.by_schwierigkeit("leicht")
    mittel = db.by_schwierigkeit("mittel")
    schwer = db.by_schwierigkeit("schwer")
    assert len(leicht) + len(mittel) + len(schwer) == 26
    assert len(leicht) > 0 and len(mittel) > 0 and len(schwer) > 0


def test_get_by_id():
    db = ExerciseDB()
    ex = db.get("A1-1")
    assert ex is not None
    assert ex.aufgabe_id == "A1-1"
    assert ex.thema == "Nullstellen ganzrationaler Funktionen"
    assert ex.inhaltsfeld == "A"


def test_get_nonexistent():
    db = ExerciseDB()
    assert db.get("NOTEXIST") is None


def test_themata_fuer_inhaltsfeld():
    db = ExerciseDB()
    themen = db.themen_fuer_inhaltsfeld("A")
    assert len(themen) == 3  # A1, A2, A3
    ids = {t["id"] for t in themen}
    assert ids == {"A1", "A2", "A3"}


def test_singleton_get_db():
    db1 = get_db()
    db2 = get_db()
    assert db1 is db2


def test_exercise_structure():
    db = ExerciseDB()
    for ex in db.all():
        assert isinstance(ex, DBExercise)
        assert ex.id
        assert ex.inhaltsfeld in {"A", "G", "S"}
        assert ex.thema
        assert ex.frage
        assert ex.expected
        assert ex.loesungsweg
        assert ex.schwierigkeit in {"leicht", "mittel", "schwer"}
        assert all(s in {"EF", "QP", "LK"} for s in ex.stufen)


def test_filter_combined():
    db = ExerciseDB()
    # A, QP, mittel
    res = db.filter(inhaltsfeld="A", stufe="QP", schwierigkeit="mittel")
    assert all(e.inhaltsfeld == "A" for e in res)
    assert all("QP" in e.stufen for e in res)
    assert all(e.schwierigkeit == "mittel" for e in res)