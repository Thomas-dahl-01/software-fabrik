import pytest

from fodbold import cli, db, spillere, traeninger


@pytest.fixture
def forbindelse():
    forb = db.forbind(":memory:")
    yield forb
    forb.close()


@pytest.fixture
def hold(forbindelse):
    """Tre spillere og én træning."""
    anders = spillere.opret_spiller(forbindelse, "Anders", 9, "angriber")
    bo = spillere.opret_spiller(forbindelse, "Bo", 1, "maalmand")
    carl = spillere.opret_spiller(forbindelse, "Carl", 5, "forsvar")
    traening_id = traeninger.opret_traening(forbindelse, "2026-12-01")
    return traening_id, anders, bo, carl


def test_opret_traening_gemmer_dato(forbindelse):
    traening_id = traeninger.opret_traening(forbindelse, "2026-12-01")

    assert traeninger.hent_traening(forbindelse, traening_id) == {
        "id": traening_id,
        "dato": "2026-12-01",
    }


def test_opret_traening_afviser_ugyldig_dato(forbindelse):
    with pytest.raises(ValueError):
        traeninger.opret_traening(forbindelse, "1. december")
    assert forbindelse.execute("SELECT COUNT(*) FROM traeninger").fetchone()[0] == 0


def test_hent_ukendt_traening_giver_none(forbindelse):
    assert traeninger.hent_traening(forbindelse, 999) is None


def test_registrer_fremmoede_gemmer_ja(forbindelse, hold):
    traening_id, anders, bo, _ = hold

    traeninger.registrer_fremmoede(forbindelse, traening_id, [anders, bo])

    raekker = forbindelse.execute(
        "SELECT traening_id, spiller_id, moedte_op FROM traening_deltagelse "
        "ORDER BY spiller_id"
    ).fetchall()
    assert [tuple(r) for r in raekker] == [
        (traening_id, anders, "ja"),
        (traening_id, bo, "ja"),
    ]


def test_spiller_registreres_kun_en_gang_pr_traening(forbindelse, hold):
    traening_id, anders, _, _ = hold

    traeninger.registrer_fremmoede(forbindelse, traening_id, [anders, anders])
    traeninger.registrer_fremmoede(forbindelse, traening_id, [anders])

    assert traeninger.hent_fremmoedte(forbindelse, traening_id) == [anders]


def test_ukendt_traening_eller_spiller_afvises_uden_at_gemme(forbindelse, hold):
    traening_id, anders, _, _ = hold

    with pytest.raises(ValueError):
        traeninger.registrer_fremmoede(forbindelse, 999, [anders])
    with pytest.raises(ValueError):
        traeninger.registrer_fremmoede(forbindelse, traening_id, [anders, 999])

    assert traeninger.hent_fremmoedte(forbindelse, traening_id) == []


def test_hent_fremmoedte_kun_for_den_valgte_traening(forbindelse, hold):
    traening_id, anders, bo, carl = hold
    anden = traeninger.opret_traening(forbindelse, "2026-12-03")
    traeninger.registrer_fremmoede(forbindelse, traening_id, [carl, anders])
    traeninger.registrer_fremmoede(forbindelse, anden, [bo])

    assert traeninger.hent_fremmoedte(forbindelse, traening_id) == sorted([anders, carl])
    assert traeninger.hent_fremmoedte(forbindelse, anden) == [bo]


def test_hent_fremmoede_viser_alle_spillere_med_ja_og_nej(forbindelse, hold):
    traening_id, anders, bo, carl = hold
    traeninger.registrer_fremmoede(forbindelse, traening_id, [anders])

    fremmoede = traeninger.hent_fremmoede(forbindelse, traening_id)

    assert [(s["navn"], s["moedte_op"]) for s in fremmoede] == [
        ("Bo", "nej"),
        ("Carl", "nej"),
        ("Anders", "ja"),
    ]


def test_cli_opret_traening(forbindelse, capsys):
    kode = cli.main(["traening", "opret", "--dato", "2026-12-01"], forbindelse=forbindelse)

    assert kode == 0
    assert "Oprettede træning 1" in capsys.readouterr().out
    assert traeninger.hent_traening(forbindelse, 1)["dato"] == "2026-12-01"


def test_cli_opret_traening_ugyldig_dato(forbindelse, capsys):
    kode = cli.main(["traening", "opret", "--dato", "i morgen"], forbindelse=forbindelse)

    assert kode == 1
    assert capsys.readouterr().out.startswith("Fejl:")


def test_cli_registrer_fremmoede(forbindelse, hold, capsys):
    traening_id, anders, bo, _ = hold

    kode = cli.main(
        ["traening", "fremmoede", "--traening", str(traening_id),
         "--spillere", str(anders), str(bo)],
        forbindelse=forbindelse,
    )

    assert kode == 0
    assert "2 spiller(e)" in capsys.readouterr().out
    assert traeninger.hent_fremmoedte(forbindelse, traening_id) == sorted([anders, bo])


def test_cli_registrer_fremmoede_ukendt_spiller(forbindelse, hold, capsys):
    traening_id, _, _, _ = hold

    kode = cli.main(
        ["traening", "fremmoede", "--traening", str(traening_id), "--spillere", "999"],
        forbindelse=forbindelse,
    )

    assert kode == 1
    assert capsys.readouterr().out.startswith("Fejl:")


def test_cli_vis_fremmoede_pr_spiller(forbindelse, hold, capsys):
    traening_id, anders, _, _ = hold
    traeninger.registrer_fremmoede(forbindelse, traening_id, [anders])

    kode = cli.main(
        ["traening", "vis", "--traening", str(traening_id)], forbindelse=forbindelse
    )

    assert kode == 0
    ud = capsys.readouterr().out
    assert "2026-12-01" in ud
    linjer = ud.splitlines()
    assert [l for l in linjer if "Anders" in l][0].split()[-1] == "ja"
    assert [l for l in linjer if "Bo" in l][0].split()[-1] == "nej"
    assert [l for l in linjer if "Carl" in l][0].split()[-1] == "nej"
    assert "Mødte op: 1 af 3" in ud


def test_cli_vis_ukendt_traening(forbindelse, capsys):
    kode = cli.main(["traening", "vis", "--traening", "42"], forbindelse=forbindelse)

    assert kode == 1
    assert "findes ikke" in capsys.readouterr().out


def test_startmenu_viser_traeningskommandoer(forbindelse, capsys):
    cli.main([], forbindelse=forbindelse)

    ud = capsys.readouterr().out
    for kommando in ["traening opret", "traening fremmoede", "traening vis"]:
        assert kommando in ud
