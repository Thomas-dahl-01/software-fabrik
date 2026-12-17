import pytest

from fodbold import db, kampe, maal, spillere


@pytest.fixture
def forbindelse():
    forb = db.forbind(":memory:")
    yield forb
    forb.close()


@pytest.fixture
def kamp_og_spillere(forbindelse):
    kamp_id = kampe.registrer_kamp(forbindelse, "2026-11-23", "Vejle B", "hjemme", "2-1")
    scorer_id = spillere.opret_spiller(forbindelse, "Anders", 9, "angriber")
    assist_id = spillere.opret_spiller(forbindelse, "Bo", 10, "midtbane")
    return kamp_id, scorer_id, assist_id


def hent_maal(forbindelse):
    return [
        tuple(r)
        for r in forbindelse.execute(
            "SELECT kamp_id, scorer_id, assist_id FROM maal ORDER BY id"
        )
    ]


def test_tabellen_maal_har_de_rigtige_kolonner(forbindelse):
    kolonner = [r[1] for r in forbindelse.execute("PRAGMA table_info(maal)")]
    assert kolonner == ["id", "kamp_id", "scorer_id", "assist_id"]


def test_registrer_maal_med_assist_gemmer_en_raekke(forbindelse, kamp_og_spillere):
    kamp_id, scorer_id, assist_id = kamp_og_spillere

    assert maal.registrer_maal(forbindelse, kamp_id, scorer_id, assist_id) is True

    assert hent_maal(forbindelse) == [(kamp_id, scorer_id, assist_id)]


def test_registrer_maal_uden_assist_gemmer_null(forbindelse, kamp_og_spillere):
    kamp_id, scorer_id, _ = kamp_og_spillere

    assert maal.registrer_maal(forbindelse, kamp_id, scorer_id) is True
    assert maal.registrer_maal(forbindelse, kamp_id, scorer_id, None) is True

    assert hent_maal(forbindelse) == [(kamp_id, scorer_id, None)] * 2


def test_hvert_maal_er_en_raekke(forbindelse, kamp_og_spillere):
    kamp_id, scorer_id, assist_id = kamp_og_spillere

    maal.registrer_maal(forbindelse, kamp_id, scorer_id, assist_id)
    maal.registrer_maal(forbindelse, kamp_id, assist_id, scorer_id)

    assert hent_maal(forbindelse) == [
        (kamp_id, scorer_id, assist_id),
        (kamp_id, assist_id, scorer_id),
    ]
    # Kamptabellen røres ikke.
    assert len(kampe.hent_kampe(forbindelse)) == 1


@pytest.mark.parametrize(
    "felt, vaerdi",
    [
        ("kamp", 999),
        ("scorer", 999),
        ("assist", 999),
        ("kamp", None),
        ("scorer", None),
        ("kamp", "1"),
        ("scorer", True),
    ],
)
def test_ugyldige_id_returnerer_false_og_gemmer_intet(
    forbindelse, kamp_og_spillere, felt, vaerdi
):
    kamp_id, scorer_id, assist_id = kamp_og_spillere
    argumenter = {"kamp": kamp_id, "scorer": scorer_id, "assist": assist_id}
    argumenter[felt] = vaerdi

    resultat = maal.registrer_maal(
        forbindelse, argumenter["kamp"], argumenter["scorer"], argumenter["assist"]
    )

    assert resultat is False
    assert hent_maal(forbindelse) == []
