"""Spillere på holdet: oprettelse og oversigt."""


def opret_tabel(forbindelse):
    """Opret tabellen `spillere`, hvis den ikke findes."""
    forbindelse.execute(
        """
        CREATE TABLE IF NOT EXISTS spillere (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            navn TEXT NOT NULL,
            troejenummer INTEGER NOT NULL,
            position TEXT NOT NULL
        )
        """
    )
    forbindelse.commit()


def opret_spiller(forbindelse, navn, troejenummer, position):
    """Opret en spiller og returnér den nye spillers id.

    Trøjenummeret skal være et heltal og gemmes som tal i databasen.
    """
    if isinstance(troejenummer, bool) or not isinstance(troejenummer, int):
        raise TypeError("Trøjenummeret skal være et heltal.")
    markoer = forbindelse.execute(
        "INSERT INTO spillere (navn, troejenummer, position) VALUES (?, ?, ?)",
        (navn, troejenummer, position),
    )
    forbindelse.commit()
    return markoer.lastrowid


def hent_spillere(forbindelse):
    """Returnér alle spillere som en liste af dicts, sorteret efter trøjenummer."""
    raekker = forbindelse.execute(
        "SELECT id, navn, troejenummer, position FROM spillere "
        "ORDER BY troejenummer, id"
    ).fetchall()
    return [
        {
            "id": raekke[0],
            "navn": raekke[1],
            "troejenummer": raekke[2],
            "position": raekke[3],
        }
        for raekke in raekker
    ]


def hent_spillerstatistik(forbindelse):
    """Returnér statistik for alle spillere, sorteret efter trøjenummer.

    Hver spiller er en dict med id, navn, troejenummer, kampe, maal og
    assists. `kampe` er antallet af forskellige kampe, spilleren har deltaget
    i: kampe registreret i tabellen `deltagelser` plus kampe, hvor spilleren
    har scoret eller lavet assist (dem har spilleren jo også spillet).
    """
    raekker = forbindelse.execute(
        """
        SELECT
            s.id,
            s.navn,
            s.troejenummer,
            (SELECT COUNT(*) FROM (
                SELECT kamp_id FROM deltagelser WHERE spiller_id = s.id
                UNION
                SELECT kamp_id FROM maal
                WHERE scorer_id = s.id OR assist_id = s.id
            )) AS kampe,
            (SELECT COUNT(*) FROM maal WHERE scorer_id = s.id) AS maal,
            (SELECT COUNT(*) FROM maal WHERE assist_id = s.id) AS assists
        FROM spillere AS s
        ORDER BY s.troejenummer, s.id
        """
    ).fetchall()
    return [
        {
            "id": raekke[0],
            "navn": raekke[1],
            "troejenummer": raekke[2],
            "kampe": raekke[3],
            "maal": raekke[4],
            "assists": raekke[5],
        }
        for raekke in raekker
    ]


def hent_topscorere(forbindelse):
    """Returnér spillere med mindst ét mål, sorteret efter flest mål.

    Ved samme antal mål sorteres efter trøjenummer.
    """
    statistik = [s for s in hent_spillerstatistik(forbindelse) if s["maal"] > 0]
    return sorted(statistik, key=lambda s: (-s["maal"], s["troejenummer"], s["id"]))
