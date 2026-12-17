"""Deltagelse: hvilke spillere der var med i en kamp."""

import sqlite3


def opret_tabel(forbindelse):
    """Opret tabellen `deltagelser`, hvis den ikke findes.

    Hver række betyder, at en spiller deltog i en kamp. En spiller kan kun
    være registreret én gang pr. kamp.
    """
    forbindelse.execute(
        """
        CREATE TABLE IF NOT EXISTS deltagelser (
            kamp_id INTEGER NOT NULL REFERENCES kampe(id),
            spiller_id INTEGER NOT NULL REFERENCES spillere(id),
            PRIMARY KEY (kamp_id, spiller_id)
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


def registrer_deltagelse(forbindelse, kamp_id, spiller_id):
    """Registrér, at en spiller deltog i en kamp.

    Returnér True, hvis deltagelsen er registreret (også hvis den var
    registreret i forvejen; den gemmes kun én gang). Returnér False uden at
    gemme noget, hvis kampen eller spilleren ikke findes.
    """
    if not _findes(forbindelse, "kampe", kamp_id):
        return False
    if not _findes(forbindelse, "spillere", spiller_id):
        return False
    try:
        forbindelse.execute(
            "INSERT OR IGNORE INTO deltagelser (kamp_id, spiller_id) VALUES (?, ?)",
            (kamp_id, spiller_id),
        )
        forbindelse.commit()
    except sqlite3.Error:
        forbindelse.rollback()
        return False
    return True


def hent_deltagere(forbindelse, kamp_id):
    """Returnér id'erne på de spillere, der deltog i kampen, sorteret."""
    return [
        raekke[0]
        for raekke in forbindelse.execute(
            "SELECT spiller_id FROM deltagelser WHERE kamp_id = ? "
            "ORDER BY spiller_id",
            (kamp_id,),
        )
    ]
