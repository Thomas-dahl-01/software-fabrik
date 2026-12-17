"""Mål og assists: hvem scorede, og hvem lavede assist i en kamp."""

import sqlite3


def opret_tabel(forbindelse):
    """Opret tabellen `maal`, hvis den ikke findes.

    Hvert mål er én række. `assist_id` må være NULL, hvis målet ikke
    havde en assist.
    """
    forbindelse.execute(
        """
        CREATE TABLE IF NOT EXISTS maal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kamp_id INTEGER NOT NULL REFERENCES kampe(id),
            scorer_id INTEGER NOT NULL REFERENCES spillere(id),
            assist_id INTEGER REFERENCES spillere(id)
        )
        """
    )
    forbindelse.commit()


def _findes(forbindelse, tabel, raekke_id):
    """Returnér True, hvis der findes en række med `raekke_id` i `tabel`."""
    if isinstance(raekke_id, bool) or not isinstance(raekke_id, int):
        return False
    raekke = forbindelse.execute(
        f"SELECT 1 FROM {tabel} WHERE id = ?", (raekke_id,)
    ).fetchone()
    return raekke is not None


def registrer_maal(forbindelse, kamp_id, scorer_id, assist_id=None):
    """Registrér et mål i en kamp.

    Returnér True, hvis målet blev gemt. Returnér False uden at gemme noget,
    hvis kampen, målscoreren eller assistgiveren ikke findes. Assist er
    valgfri: `assist_id=None` betyder, at målet ikke havde en assist.
    """
    if not _findes(forbindelse, "kampe", kamp_id):
        return False
    if not _findes(forbindelse, "spillere", scorer_id):
        return False
    if assist_id is not None and not _findes(forbindelse, "spillere", assist_id):
        return False
    try:
        forbindelse.execute(
            "INSERT INTO maal (kamp_id, scorer_id, assist_id) VALUES (?, ?, ?)",
            (kamp_id, scorer_id, assist_id),
        )
        forbindelse.commit()
    except sqlite3.Error:
        forbindelse.rollback()
        return False
    return True
