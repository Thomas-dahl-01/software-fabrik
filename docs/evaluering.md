# Evaluering af softwarefabrikken

## Gennemførte produktopgaver

Alle fem planlagte produktopgaver er gennemført via fabrikkens Issue → forfining → menneskelig godkendelse → Runner/Claude Code → Pull Request-proces. Alle fem PR'er er merged.

| Issue | Funktion | PR | Testresultat i produktet | Agentens ture | Rapporteret varighed | Rapporteret pris |
|---|---|---:|---:|---:|---:|---:|
| #3 | Opret spillere | [#4](https://github.com/Thomas-dahl-01/software-fabrik/pull/4) | 9 bestået | 17 | 1 min. | $0,36 |
| #5 | Registrér kampe | [#6](https://github.com/Thomas-dahl-01/software-fabrik/pull/6) | 23 bestået | 20 | 2 min. | $0,54 |
| #9 | Mål og assists | [#12](https://github.com/Thomas-dahl-01/software-fabrik/pull/12) | 59 bestået | 10 | 1 min. | ca. $0,34 |
| #13 | Spillerstatistik | [#14](https://github.com/Thomas-dahl-01/software-fabrik/pull/14) | 72 bestået | 21 | 2 min. | ca. $0,68 |
| #15 | Træninger og fremmøde | [#16](https://github.com/Thomas-dahl-01/software-fabrik/pull/16) | 87 bestået | 18 | 2 min. | ca. $0,63 |

Testtallene er de kumulative testresultater, som agenten rapporterede for produktmappen ved hver PR – de skal derfor ikke lægges sammen. Priserne er rapporterede model-/API-estimater; de sidste tre PR'er angiver, at forbruget var dækket af abonnement. Tiderne er agentens rapporterede køretid og ikke hele tiden fra idé til merge.

Derudover blev fabrikkens egen runner testet lokalt: 9 af 9 tests bestod. Ved en tidligere kørsel af kampopgaven bestod produkttestene (23), mens runnerens tests havde 8 beståede og 1 fejlet. Fejlen handlede om, at en branch ikke blev fundet på remote efter push. Runneren blev efterfølgende testet igen, og alle 9 runner-tests bestod.

## Hvad fungerede

- GitHub Issues og labels gav en synlig opgavestatus gennem hele processen.
- n8n kunne sende grove idéer til Ollama, publicere en forfinet specifikation og håndtere svar fra mennesket.
- Den menneskelige godkendelse var et tydeligt kontrolpunkt: agenten begyndte først implementeringen efter labelen `Godkendt`.
- Runneren kunne starte Claude Code, håndtere status/resultat og oprette en branch og PR.
- Claude Code arbejdede på separate branches. Ændringerne kunne gennemgås og merges via almindelige pull requests.
- Produktet blev udvidet trinvis. Senere opgaver kunne bygge videre på de tabeller og moduler, som tidligere opgaver havde indført.

## Problemer og menneskelige indgreb

**Issue #3 – spillere:** Den første specifikation forbød nye databasetabeller, selvom produktet endnu ikke havde en spillertabel. AI'en spurgte om trøjenummerets datatype; mennesket svarede, at det skulle være et tal. Agenten oprettede derefter den nødvendige tabel. Det viste, at AI-forfiningen ikke altid får alle arkitekturafhængigheder med.

**Issue #5 – kampe:** Specifikationen var selvmodsigende om hjemme/ude-feltet og forbød samtidig en ny tabel. Agenten stoppede og foreslog en konkret datamodel og implementeringsplan. Mennesket godkendte oprettelsen af tabellen `kampe`, hvorefter agenten fortsatte. En runner-test fejlede i denne tidlige kørsel, men de efterfølgende lokale runner-tests bestod 9/9.

**Issue #9 – mål og assists:** AI-specifikationen antog fejlagtigt, at tabellen `kampe` havde kolonner til målscorer og assist. Agenten læste den eksisterende kode, opdagede at antagelsen var forkert og stoppede. Den foreslog en separat `maal`-tabel med relationer til kamp og spillere samt valgfri assist. Mennesket godkendte datamodellen og testene, og agenten implementerede løsningen. Det er et konkret eksempel på, at agenten spurgte i stedet for at gætte.

**Issue #13 – spillerstatistik:** Specifikationen forlangte kampantal pr. spiller, men produktet registrerede ikke kampdeltagelse. Agenten spurgte, hvordan kampantal skulle beregnes, og gjorde opmærksom på modstrid mellem omfang og acceptkriterier. Mennesket besluttede at tilføje en deltagelsestabel og fastholde alle tre statistikker. Agenten implementerede dette. Den endelige specifikation blev dog ikke skrevet tilbage til Issue, fordi agenten ikke havde netværksadgang.

**Issue #15 – træninger:** Specifikationen bad om fremmøde, men forbød nye tabeller og moduler og henviste til en træningsstruktur, der ikke fandtes. Agenten foreslog to tabeller, et særskilt modul og spiller-ID'er. Mennesket godkendte løsningen og præciserede, at visningen skulle vise både ja og nej. Agenten implementerede og testede funktionaliteten. Også her blev Issue-specifikationen ikke opdateret automatisk efter afklaringen.

## Samlet vurdering

Fabrikken gennemførte alle fem produktopgaver og afleverede dem som PR'er, der blev gennemgået og merged. Den største styrke var kombinationen af automatisering og menneskelig kontrol: AI'en kunne forfine og kode, men stoppede ved væsentlige uklarheder, og mennesket traf beslutninger om datamodel og omfang.

De tydeligste svagheder var kvaliteten af de første AI-specifikationer, især når de beskrev en datamodel, som ikke svarede til den eksisterende kode. Nogle specifikationer indeholdt indbyrdes modstridende krav, og agenten kunne ikke opdatere Issue-teksten efter implementering. Det betyder, at den endelige beslutning nogle gange kun fremgår af kommentartråden og PR'en.

En forbedring vil være at lade fabrikken opdatere specifikationen efter menneskets svar og efter implementeringen, samt tilføje et automatisk konsistenstjek mod den eksisterende datamodel, før opgaven godkendes. Der bør også indsamles ensartede målinger af ventetid, samlet varighed og omkostning direkte fra runnerens log frem for kun at bruge PR-opsummeringer.