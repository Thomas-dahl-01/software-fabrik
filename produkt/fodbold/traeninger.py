"""Træninger: planlægning og fremmøde."""

from datetime import date


def opret_tabel(forbindelse):
    """Opret tabellerne `traeninger` og `traening_deltagelse`, hvis de ikke findes.

    En række i `traening_deltagelse` betyder, at en spiller mødte op til en
    træning (`moedte_op` = 'ja'). En spiller kan kun registreres én gang pr.
    træning. Spillere uden en række regnes som fraværende.
    """
    forbindelse.execute(
        """
        CREATE TABLE IF NOT EXISTS traeninger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dato TEXT NOT NULL
        )
        """
    )
    forbindelse.execute(
        """
        CREATE TABLE IF NOT EXISTS traening_deltagelse (
            traening_id INTEGER NOT NULL REFERENCES traeninger(id),
            spiller_id INTEGER NOT NULL REFERENCES spillere(id),
            moedte_op TEXT NOT NULL CHECK (moedte_op IN ('ja', 'nej')),
            PRIMARY KEY (traening_id, spiller_id)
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


def opret_traening(forbindelse, dato):
    """Opret en træning på datoen (ISO-format, fx "2026-11-23") og returnér dens id.

    Rejser ValueError, hvis datoen ikke er i formatet ÅÅÅÅ-MM-DD.
    """
    try:
        date.fromisoformat(dato)
    except (TypeError, ValueError):
        raise ValueError("Datoen skal være i formatet ÅÅÅÅ-MM-DD.") from None
    markoer = forbindelse.execute(
        "INSERT INTO traeninger (dato) VALUES (?)", (dato,)
    )
    forbindelse.commit()
    return markoer.lastrowid


def hent_traening(forbindelse, traening_id):
    """Returnér træningen som en dict med id og dato, eller None hvis den ikke findes."""
    if not _findes(forbindelse, "traeninger", traening_id):
        return None
    raekke = forbindelse.execute(
        "SELECT id, dato FROM traeninger WHERE id = ?", (traening_id,)
    ).fetchone()
    return {"id": raekke[0], "dato": raekke[1]}


def registrer_fremmoede(forbindelse, traening_id, spiller_ider):
    """Registrér, at spillerne med de givne id'er mødte op til træningen.

    Hver spiller gemmes med `moedte_op` = 'ja' og kun én gang pr. træning
    (er spilleren registreret i forvejen, sker der ikke noget nyt).
    Rejser ValueError uden at gemme noget, hvis træningen eller en af
    spillerne ikke findes.
    """
    if not _findes(forbindelse, "traeninger", traening_id):
        raise ValueError(f"Træning {traening_id} findes ikke.")
    ukendte = [s for s in spiller_ider if not _findes(forbindelse, "spillere", s)]
    if ukendte:
        tekst = ", ".join(str(s) for s in ukendte)
        raise ValueError(f"Spiller(e) findes ikke: {tekst}.")
    forbindelse.executemany(
        "INSERT OR IGNORE INTO traening_deltagelse "
        "(traening_id, spiller_id, moedte_op) VALUES (?, ?, 'ja')",
        [(traening_id, s) for s in spiller_ider],
    )
    forbindelse.commit()


def hent_fremmoedte(forbindelse, traening_id):
    """Returnér id'erne på de spillere, der mødte op til træningen, sorteret."""
    return [
        raekke[0]
        for raekke in forbindelse.execute(
            "SELECT spiller_id FROM traening_deltagelse "
            "WHERE traening_id = ? AND moedte_op = 'ja' ORDER BY spiller_id",
            (traening_id,),
        )
    ]


def hent_fremmoede(forbindelse, traening_id):
    """Returnér fremmødet for alle spillere på holdet ved træningen.

    Hver spiller er en dict med id, navn, troejenummer og moedte_op ('ja'
    eller 'nej'), sorteret efter trøjenummer. Spillere uden registrering
    står med 'nej'.
    """
    raekker = forbindelse.execute(
        """
        SELECT s.id, s.navn, s.troejenummer,
               CASE WHEN t.moedte_op = 'ja' THEN 'ja' ELSE 'nej' END
        FROM spillere AS s
        LEFT JOIN traening_deltagelse AS t
            ON t.spiller_id = s.id AND t.traening_id = ?
        ORDER BY s.troejenummer, s.id
        """,
        (traening_id,),
    ).fetchall()
    return [
        {
            "id": raekke[0],
            "navn": raekke[1],
            "troejenummer": raekke[2],
            "moedte_op": raekke[3],
        }
        for raekke in raekker
    ]
