"""Kommandolinje: læser argumenter og printer resultater."""

import argparse
import sys

from fodbold import db, deltagelse, kampe, spillere, traeninger

VERSION = "1.0"

KOMMANDOER = [
    ("spiller opret", "Opret en ny spiller"),
    ("spiller liste", "Vis alle spillere på holdet"),
    ("kamp registrer", "Registrér en kamp"),
    ("kamp liste", "Vis alle kampe"),
    ("kamp deltager", "Registrér at en spiller deltog i en kamp"),
    ("statistik spillere", "Vis kampe, mål og assists pr. spiller"),
    ("statistik topscorere", "Vis topscorerlisten"),
    ("traening opret", "Opret en træning"),
    ("traening fremmoede", "Registrér hvem der mødte op til en træning"),
    ("traening vis", "Vis fremmøde pr. spiller for en træning"),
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

    traening = omraader.add_parser("traening", help="Træninger og fremmøde")
    traening_handlinger = traening.add_subparsers(dest="handling", required=True)

    traening_opret = traening_handlinger.add_parser("opret", help="Opret en træning")
    traening_opret.add_argument(
        "--dato", required=True, help="Træningens dato i ISO-format (ÅÅÅÅ-MM-DD)"
    )

    fremmoede = traening_handlinger.add_parser(
        "fremmoede", help="Registrér hvem der mødte op til en træning"
    )
    fremmoede.add_argument("--traening", required=True, type=int, help="Træningens id")
    fremmoede.add_argument(
        "--spillere",
        required=True,
        type=int,
        nargs="+",
        help="Id'erne på de spillere, der mødte op",
    )

    vis = traening_handlinger.add_parser(
        "vis", help="Vis fremmøde pr. spiller for en træning"
    )
    vis.add_argument("--traening", required=True, type=int, help="Træningens id")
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


def formater_fremmoede(traening, liste):
    """Lav en tabel med alle spillere og ja/nej for fremmøde til træningen."""
    linjer = [f"Træning {traening['id']} ({traening['dato']})", ""]
    if not liste:
        linjer.append("Ingen spillere på holdet.")
        return "\n".join(linjer)
    linjer.append(f"{'Nr.':>4}  {'Navn':<25} Mødte op")
    for s in liste:
        linjer.append(f"{s['troejenummer']:>4}  {s['navn']:<25} {s['moedte_op']}")
    antal = sum(1 for s in liste if s["moedte_op"] == "ja")
    linjer.append("")
    linjer.append(f"Mødte op: {antal} af {len(liste)}")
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
    elif args.omraade == "traening":
        if args.handling == "opret":
            try:
                traening_id = traeninger.opret_traening(forbindelse, args.dato)
            except ValueError as fejl:
                print(f"Fejl: {fejl}")
                return 1
            print(f"Oprettede træning {traening_id} den {args.dato}")
        elif args.handling == "fremmoede":
            try:
                traeninger.registrer_fremmoede(
                    forbindelse, args.traening, args.spillere
                )
            except ValueError as fejl:
                print(f"Fejl: {fejl}")
                return 1
            print(
                f"Registrerede fremmøde for {len(set(args.spillere))} "
                f"spiller(e) til træning {args.traening}"
            )
        elif args.handling == "vis":
            traening = traeninger.hent_traening(forbindelse, args.traening)
            if traening is None:
                print(f"Fejl: Træning {args.traening} findes ikke.")
                return 1
            print(
                formater_fremmoede(
                    traening, traeninger.hent_fremmoede(forbindelse, args.traening)
                )
            )
    return 0
