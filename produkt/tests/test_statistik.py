"""Tests af spillerstatistik og topscorerliste (issue #13)."""

import pytest

from fodbold import cli, db, deltagelse, kampe, maal, spillere


@pytest.fixture
def forbindelse():
    forb = db.forbind(":memory:")
    yield forb
    forb.close()


def linje_med(ud, tekst):
    return [l for l in ud.splitlines() if tekst in l][0]


def test_spillerstatistik_2_kampe_1_maal_1_assist(forbindelse, capsys):
    anna = spillere.opret_spiller(forbindelse, "Anna", 9, "angriber")
    bo = spillere.opret_spiller(forbindelse, "Bo", 10, "midtbane")
    k1 = kampe.registrer_kamp(forbindelse, "2026-11-01", "Vejle B", "hjemme", "1-0")
    k2 = kampe.registrer_kamp(forbindelse, "2026-11-08", "AGF", "ude", "1-1")
    for kamp_id in (k1, k2):
        deltagelse.registrer_deltagelse(forbindelse, kamp_id, anna)
        deltagelse.registrer_deltagelse(forbindelse, kamp_id, bo)
    maal.registrer_maal(forbindelse, k1, anna, bo)
    maal.registrer_maal(forbindelse, k2, bo, anna)

    statistik = {s["navn"]: s for s in spillere.hent_spillerstatistik(forbindelse)}
    assert (statistik["Anna"]["kampe"], statistik["Anna"]["maal"],
            statistik["Anna"]["assists"]) == (2, 1, 1)

    kode = cli.main(["statistik", "spillere"], forbindelse=forbindelse)

    assert kode == 0
    assert linje_med(capsys.readouterr().out, "Anna").split() == [
        "9", "Anna", "2", "1", "1"
    ]


def test_kampe_taeller_deltagelse_uden_maal(forbindelse):
    spiller = spillere.opret_spiller(forbindelse, "Carl", 4, "forsvar")
    kamp_id = kampe.registrer_kamp(forbindelse, "2026-11-01", "Vejle B", "hjemme", "0-0")
    deltagelse.registrer_deltagelse(forbindelse, kamp_id, spiller)

    [s] = spillere.hent_spillerstatistik(forbindelse)
    assert (s["kampe"], s["maal"], s["assists"]) == (1, 0, 0)


def test_spiller_uden_kampe_har_nuller(forbindelse):
    spillere.opret_spiller(forbindelse, "Dina", 1, "maalmand")

    [s] = spillere.hent_spillerstatistik(forbindelse)
    assert (s["kampe"], s["maal"], s["assists"]) == (0, 0, 0)


def test_topscorerliste_spiller_med_3_maal(forbindelse, capsys):
    anna = spillere.opret_spiller(forbindelse, "Anna", 9, "angriber")
    bo = spillere.opret_spiller(forbindelse, "Bo", 10, "midtbane")
    spillere.opret_spiller(forbindelse, "Carl", 4, "forsvar")
    kamp_id = kampe.registrer_kamp(forbindelse, "2026-11-01", "Vejle B", "hjemme", "4-0")
    for _ in range(3):
        maal.registrer_maal(forbindelse, kamp_id, anna, bo)
    maal.registrer_maal(forbindelse, kamp_id, bo)

    topscorere = spillere.hent_topscorere(forbindelse)
    assert [(s["navn"], s["maal"]) for s in topscorere] == [("Anna", 3), ("Bo", 1)]

    kode = cli.main(["statistik", "topscorere"], forbindelse=forbindelse)

    assert kode == 0
    ud = capsys.readouterr().out
    assert linje_med(ud, "Anna").split() == ["1", "9", "Anna", "3"]
    assert linje_med(ud, "Bo").split() == ["2", "10", "Bo", "1"]
    assert "Carl" not in ud


def test_topscorerliste_uden_maal(forbindelse, capsys):
    spillere.opret_spiller(forbindelse, "Anna", 9, "angriber")

    kode = cli.main(["statistik", "topscorere"], forbindelse=forbindelse)

    assert kode == 0
    assert capsys.readouterr().out.strip() == "Ingen mål registreret."


@pytest.mark.parametrize("handling", ["spillere", "topscorere"])
def test_fejlmeddelelse_uden_spillere(forbindelse, capsys, handling):
    kode = cli.main(["statistik", handling], forbindelse=forbindelse)

    assert kode == 1
    assert capsys.readouterr().out.strip() == cli.INGEN_SPILLERE


def test_kampstatistik_viser_maal_og_assists_pr_kamp(forbindelse):
    anna = spillere.opret_spiller(forbindelse, "Anna", 9, "angriber")
    bo = spillere.opret_spiller(forbindelse, "Bo", 10, "midtbane")
    k1 = kampe.registrer_kamp(forbindelse, "2026-11-01", "Vejle B", "hjemme", "2-0")
    k2 = kampe.registrer_kamp(forbindelse, "2026-11-08", "AGF", "ude", "0-0")
    maal.registrer_maal(forbindelse, k1, anna, bo)
    maal.registrer_maal(forbindelse, k1, bo)

    statistik = kampe.hent_kampstatistik(forbindelse)
    assert [(k["id"], k["maal"], k["assists"]) for k in statistik] == [
        (k1, 2, 1), (k2, 0, 0)
    ]


def test_kamp_deltager_via_cli(forbindelse, capsys):
    spiller = spillere.opret_spiller(forbindelse, "Anna", 9, "angriber")
    kamp_id = kampe.registrer_kamp(forbindelse, "2026-11-01", "Vejle B", "hjemme", "0-0")

    kode = cli.main(
        ["kamp", "deltager", "--kamp", str(kamp_id), "--spiller", str(spiller)],
        forbindelse=forbindelse,
    )

    assert kode == 0
    assert deltagelse.hent_deltagere(forbindelse, kamp_id) == [spiller]


def test_kamp_deltager_via_cli_afviser_ukendt_kamp(forbindelse, capsys):
    spiller = spillere.opret_spiller(forbindelse, "Anna", 9, "angriber")

    kode = cli.main(
        ["kamp", "deltager", "--kamp", "999", "--spiller", str(spiller)],
        forbindelse=forbindelse,
    )

    assert kode == 1
    assert "Fejl" in capsys.readouterr().out
