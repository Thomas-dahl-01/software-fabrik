import pytest

from fodbold import db, deltagelse, kampe, spillere


@pytest.fixture
def forbindelse():
    forb = db.forbind(":memory:")
    yield forb
    forb.close()


@pytest.fixture
def kamp_og_spiller(forbindelse):
    kamp_id = kampe.registrer_kamp(forbindelse, "2026-11-23", "Vejle B", "hjemme", "2-1")
    spiller_id = spillere.opret_spiller(forbindelse, "Anders", 9, "angriber")
    return kamp_id, spiller_id


def test_registrer_deltagelse_gemmer_spilleren(forbindelse, kamp_og_spiller):
    kamp_id, spiller_id = kamp_og_spiller

    assert deltagelse.registrer_deltagelse(forbindelse, kamp_id, spiller_id) is True
    assert deltagelse.hent_deltagere(forbindelse, kamp_id) == [spiller_id]


def test_samme_deltagelse_gemmes_kun_en_gang(forbindelse, kamp_og_spiller):
    kamp_id, spiller_id = kamp_og_spiller

    deltagelse.registrer_deltagelse(forbindelse, kamp_id, spiller_id)
    assert deltagelse.registrer_deltagelse(forbindelse, kamp_id, spiller_id) is True
    assert deltagelse.hent_deltagere(forbindelse, kamp_id) == [spiller_id]


def test_ukendt_kamp_eller_spiller_afvises(forbindelse, kamp_og_spiller):
    kamp_id, spiller_id = kamp_og_spiller

    assert deltagelse.registrer_deltagelse(forbindelse, 999, spiller_id) is False
    assert deltagelse.registrer_deltagelse(forbindelse, kamp_id, 999) is False
    assert deltagelse.hent_deltagere(forbindelse, kamp_id) == []
