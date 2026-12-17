"""Kommandolinje: læser argumenter og printer resultater."""

import argparse
import sys

from fodbold import db, deltagelse, kampe, spillere

VERSION = "1.0"

KOMMANDOER = [
    ("spiller opret", "Opret en ny spiller"),
    ("spiller liste", "Vis alle spillere på holdet"),
    ("kamp registrer", "Registrér en kamp"),
    ("kamp liste", "Vis alle kampe"),
    ("kamp deltager", "Registrér at en spiller deltog i en kamp"),
    ("statistik spillere", "Vis kampe, mål og assists pr. spiller"),
    ("statistik topscorere", "Vis topscorerlisten"),
]

INGEN_SPILLERE = "Fejl: Der er ingen spillere i databasen."


def formater_startmenu():
    """Lav startmenuen med programnavn, version og tilgængelige kommandoer."""
    linjer = [f"Football Team Manager {VERSION}", "", "Kommandoer:"]
    for kommando, beskrivelse in KOMMANDOER:
        linjer.append(f"  {kommando:<20} {beskrivelse}")
    linjer.append("")
    linjer.append("Brug 'python -m fodbold <kommando> --help' for detaljer.")
    return "\n".join(linjer)


def byg_parser():
    parser = argparse.ArgumentParser(
        prog="fodbold", description="Football Team Manager"
    )
    omraader = parser.add_subparsers(dest="omraade", required=True)

    spiller = omraader.add_parser("spiller", help="Opret og vis spillere")
    handlinger = spiller.add_subparsers(dest="handling", required=True)

    opret = handlinger.add_parser("opret", help="Opret en ny spiller")
    opret.add_argument("--navn", required=True, help="Spillerens navn")
    opret.add_argument(
        "--nummer", required=True, type=int, help="Trøjenummer (heltal)"
    )
    opret.add_argument("--position", required=True, help="Spillerens position")

    handlinger.add_parser("liste", help="Vis alle spillere på holdet")

    kamp = omraader.add_parser("kamp", help="Registrér og vis kampe")
    kamp_handlinger = kamp.add_subparsers(dest="handling", required=True)

    registrer = kamp_handlinger.add_parser("registrer", help="Registrér en kamp")
    registrer.add_argument(
        "--dato", required=True, help="Kampens dato i ISO-format (ÅÅÅÅ-MM-DD)"
    )
    registrer.add_argument("--modstander", required=True, help="Modstanderens navn")
    registrer.add_argument(
        "--spillested",
        required=True,
        choices=kampe.SPILLESTEDER,
        help="Hjemme- eller udekamp",
    )
    registrer.add_argument(
        "--resultat", required=True, help="Resultat som vores mål-deres mål, fx 2-1"
    )

    kamp_handlinger.add_parser("liste", help="Vis alle kampe")

    deltager = kamp_handlinger.add_parser(
        "deltager", help="Registrér at en spiller deltog i en kamp"
    )
    deltager.add_argument("--kamp", required=True, type=int, help="Kampens id")
    deltager.add_argument("--spiller", required=True, type=int, help="Spillerens id")

    statistik = omraader.add_parser("statistik", help="Vis spillerstatistik")
    statistik_handlinger = statistik.add_subparsers(dest="handling", required=True)
    statistik_handlinger.add_parser(
        "spillere", help="Vis kampe, mål og assists pr. spiller"
    )
    statistik_handlinger.add_parser("topscorere", help="Vis topscorerlisten")
    return parser


def formater_spillere(liste):
    """Lav en tekstoversigt over spillerne."""
    if not liste:
        return "Ingen spillere på holdet."
    linjer = [f"{'Nr.':>4}  {'Navn':<25} Position"]
    for s in liste:
        linjer.append(f"{s['troejenummer']:>4}  {s['navn']:<25} {s['position']}")
    return "\n".join(linjer)


def formater_kampe(liste):
    """Lav en tekstoversigt over kampene."""
    if not liste:
        return "Ingen kampe registreret."
    linjer = [f"{'Dato':<10}  {'Modstander':<25} {'Sted':<6} Resultat"]
    for k in liste:
        linjer.append(
            f"{k['dato']:<10}  {k['modstander']:<25} {k['spillested']:<6} "
            f"{kampe.formater_resultat(k)}"
        )
    return "\n".join(linjer)


def formater_spillerstatistik(liste):
    """Lav en tabel med kampe, mål og assists pr. spiller."""
    linjer = [f"{'Nr.':>4}  {'Navn':<25} {'Kampe':>5} {'Mål':>5} {'Assists':>7}"]
    for s in liste:
        linjer.append(
            f"{s['troejenummer']:>4}  {s['navn']:<25} {s['kampe']:>5} "
            f"{s['maal']:>5} {s['assists']:>7}"
        )
    return "\n".join(linjer)


def formater_topscorere(liste):
    """Lav topscorerlisten med placering, navn og antal mål."""
    if not liste:
        return "Ingen mål registreret."
    linjer = [f"{'#':>3}  {'Nr.':>4}  {'Navn':<25} {'Mål':>5}"]
    for placering, s in enumerate(liste, start=1):
        linjer.append(
            f"{placering:>3}  {s['troejenummer']:>4}  {s['navn']:<25} {s['maal']:>5}"
        )
    return "\n".join(linjer)


def vis_kampe(forbindelse):
    """Udskriv en liste over alle kampe i terminalen."""
    print(formater_kampe(kampe.hent_kampe(forbindelse)))


def main(argv=None, forbindelse=None):
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        # Start uden argumenter: vis startmenuen i stedet for en fejl.
        print(formater_startmenu())
        return 0

    args = byg_parser().parse_args(argv)
    if forbindelse is None:
        forbindelse = db.forbind()

    if args.omraade == "spiller":
        if args.handling == "opret":
            spillere.opret_spiller(forbindelse, args.navn, args.nummer, args.position)
            print(f"Oprettede spiller nr. {args.nummer}: {args.navn} ({args.position})")
        elif args.handling == "liste":
            print(formater_spillere(spillere.hent_spillere(forbindelse)))
    elif args.omraade == "kamp":
        if args.handling == "registrer":
            try:
                kampe.registrer_kamp(
                    forbindelse,
                    args.dato,
                    args.modstander,
                    args.spillested,
                    args.resultat,
                )
            except ValueError as fejl:
                print(f"Fejl: {fejl}")
                return 1
            print(
                f"Registrerede kamp {args.dato}: {args.modstander} "
                f"({args.spillested}) {args.resultat}"
            )
        elif args.handling == "liste":
            vis_kampe(forbindelse)
        elif args.handling == "deltager":
            if not deltagelse.registrer_deltagelse(
                forbindelse, args.kamp, args.spiller
            ):
                print("Fejl: Kampen eller spilleren findes ikke.")
                return 1
            print(f"Registrerede at spiller {args.spiller} deltog i kamp {args.kamp}")
    elif args.omraade == "statistik":
        statistik = spillere.hent_spillerstatistik(forbindelse)
        if not statistik:
            print(INGEN_SPILLERE)
            return 1
        if args.handling == "spillere":
            print(formater_spillerstatistik(statistik))
        elif args.handling == "topscorere":
            print(formater_topscorere(spillere.hent_topscorere(forbindelse)))
    return 0
