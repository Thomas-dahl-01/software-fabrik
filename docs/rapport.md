# Softwarefabrik: fra idé til testet kode og pull request

> Markdown-udgave af projektrapporten. Den afleverede version er Word-filen (5 sider). Indholdet er det samme.

## 1. Arkitektur og valg af coding agent

*Softwarefabrikken automatiserer vejen fra en idé til en pull request, mens udvikleren beholder beslutningsretten.*

**Formål og produkt.** Jeg har bygget en softwarefabrik, der udvikler Football Team Manager – en Python-terminalapplikation til at administrere spillere, kampe, mål og assists, spillerstatistik samt træninger og fremmøde. Projektets mål er ikke at bygge en ny kodeagent, men at bygge arbejdsgangen omkring en eksisterende agent.

### Arkitektur og dataflow

```
Udvikler            →  GitHub              →  n8n                →  Runner             →  Claude Code
Opretter Issue         Issues = opgaver       4 workflows           Python HTTP API       Læser repo
Godkender              Labels = status        Poller GitHub         Starter agent         Koder + tester
Reviewer               PR = resultat          Styrer flow           Timeout/log           Branch issue-N
```

Se også diagrammerne i [arkitektur.md](arkitektur.md).

Ollama/Qwen3 4B bruges af n8n til at forfine idéen til en struktureret specifikation. n8n sender derefter en godkendt opgave til Runneren via HTTP. Runneren starter Claude Code i en separat arbejdskopi på branchen issue-N. Resultatet hentes af n8n, som opretter/registrerer en pull request, så jeg kan gennemgå ændringerne.

### Hvorfor disse komponenter?

- **GitHub** er én fælles kilde til sandheden: Issue beskriver opgaven, labels viser tilstanden, kommentarer indeholder afklaringer, og PR'en er leverancen. Det giver sporbarhed uden en separat database.
- **n8n** er valgt som visuel orkestrator. Fire workflows forfiner opgaven, starter den, henter Runner-resultater og følger pull requests. Polling hvert minut gør, at systemet også fungerer, når GitHub ikke kan kalde en lokal n8n-instans.
- **Ollama med Qwen3 4B** kører lokalt og uden betaling pr. kald. Modellen er tilstrækkelig til tekstforfining og JSON, men kan overse kontekst eller lave modstridende antagelser. Derfor godkender den aldrig selv opgaven.
- **Claude Code CLI med Claude Opus 5.5** er coding agent, fordi den kan undersøge et eksisterende repository, redigere flere filer, køre tests og arbejde headless via Runneren. Jeg valgte en stærk model til kodeændringer, hvor fejl er dyre, og en lille gratis model til forfiningen, hvor et menneske alligevel læser resultatet.

**Pris og begrænsninger.** Claude Code rapporterer et estimat af API-prisen pr. kørsel: ca. $0,36, $0,54, $0,34, $0,68 og $0,63 for de fem produktopgaver. Alle kørsler var dækket af mit abonnement, så beløbene viser, hvad det ville koste via API, ikke en faktisk betaling. Qwen3/Ollama har ingen direkte API-pris, men bruger lokale ressourcer. Claude Code afhænger af abonnement/adgang og har begrænsninger i kontekst, værktøjer og køretid. Runneren stopper efter 30 minutter og højst 80 ture.

Arkitekturens vigtigste valg er adskillelsen mellem orkestrering, eksekvering og godkendelse: AI kan foreslå og kode, men mennesket beslutter, hvad der bygges og merges.

## 2. Specifikationstemplate og AI-step

*En grov idé bliver omsat til en afgrænset, testbar opgave – uden at AI'en får lov til at godkende den.*

### Specifikationstemplate

| Felt | Indhold |
|---|---|
| Titel | Kort, handlingsorienteret titel |
| Mål og hvorfor | Hvad der skal bygges, og hvilket brugerproblem det løser |
| Omfang / uden for omfang | Hvad agenten skal og ikke skal ændre |
| Begrænsninger | Eksisterende teknologi, mapper, afhængigheder og filer |
| Acceptkriterier og tests | Konkrete, kontrollerbare krav og automatiske tests |
| Område i repoet | Forventede filer og mapper |
| Antagelser og spørgsmål | Synliggør små valg og uafklarede beslutninger |
| Vurdering | Størrelse (S/M/L), risiko og anbefaling |

### Designvalg

Felterne er valgt for at mindske gætteri og gøre resultatet efterprøveligt. Omfang og begrænsninger afgrænser ændringerne; acceptkriterier og tests gør det muligt at kontrollere leverancen; antagelser og spørgsmål gør usikkerhed synlig. Størrelse og risiko hjælper mig med at vurdere, om opgaven er passende. Output er JSON, så n8n kan behandle felterne ensartet og formatere dem som en GitHub-kommentar.

Modellen får titel, beskrivelse, hele kommentarhistorikken og repo-kontekst. Den centrale sikkerhedsregel er: “Du rådgiver. Du godkender aldrig. Udvikleren beslutter selv, om opgaven er klar.” Modellen returnerer kun ét JSON-objekt med de præcise felter i skabelonen. n8n viser derefter specifikationen i GitHub, hvor jeg kan rette den og selv sætte status til Godkendt.

### Prompt til AI-step (ordret kerneinstruks)

Den fulde prompt står i [n8n/prompts/forfining.md](../n8n/prompts/forfining.md).

> Du er opgave-forfiner i en lille softwarefabrik. Din opgave er at omskrive en grov idé fra udvikleren til en klar, afgrænset opgave, som en kodeagent kan bygge uden at gætte.
>
> Du rådgiver. Du godkender aldrig. Udvikleren beslutter selv, om opgaven er klar.
>
> Repo-kontekst: {{REPO_KONTEKST}}
>
> 1. Læs titlen, den grove beskrivelse og hele samtalen. Nyeste kommentarer fra udvikleren vejer tungest.
> 2. Udfyld skabelonen på dansk, kort og konkret.
> 3. Gæt ikke på ting, der ændrer resultatet. Skriv dem som spørgsmål. Små, sikre valg skriver du som antagelser.
> 4. Hold opgaven lille: den skal kunne bygges af en kodeagent på under 30 minutter. Foreslå opdeling, hvis den er for stor.
> 5. Acceptkriterier skal kunne tjekkes af en test eller udvikleren på under ét minut. Brug Givet/Når/Så, når det giver mening.
> 6. Opfind ikke nye teknologier eller afhængigheder. Brug det, repoet allerede bruger, medmindre udvikleren beder om andet.
>
> Svar KUN med ét JSON-objekt med felterne: titel, maal, hvorfor, omfang, uden_for_omfang, begraensninger, acceptkriterier, tests, omraade, antagelser, spoergsmaal og vurdering (stoerrelse, risiko, anbefaling). Ingen tekst før eller efter.

### Eksempel på output – Issue #9

Idé: “Registrér hvem der scorede og hvem der lavede assist i en kamp.” Den første forfining antog, at kamptabellen havde kolonner til målscorer og assist. Claude Code undersøgte repoet og opdagede, at antagelsen var forkert. Agenten spurgte i stedet og foreslog en separat maal-tabel med kamp_id, scorer_id og valgfri assist_id. Jeg godkendte datamodellen og reglerne, hvorefter agenten implementerede løsningen. PR #12 blev merged med 59 rapporterede produkttests bestået. Eksemplet viser, at specifikationen er et beslutningsgrundlag – ikke en garanti for, at alle antagelser er korrekte.

Hele forløbet står i [specifikationsskabelon.md](specifikationsskabelon.md), [Issue #9](https://github.com/Thomas-dahl-01/software-fabrik/issues/9) og [PR #12](https://github.com/Thomas-dahl-01/software-fabrik/pull/12).

## 3. Implementering

*Fabrikken er implementeret som fire n8n-workflows, en Python Runner og et GitHub-baseret statusflow.*

### De fire workflows

1. **Forfin opgave** – Idé → Klar til godkendelse via Ollama; mine kommentarer udløser en ny forfining.
2. **Start opgave** – Godkendt → Bygges; kun mine egne opgaver og én ad gangen.
3. **Hent resultater** – opretter PR (Din QA), poster spørgsmål (Venter på dig) eller fejl (Sidder fast).
4. **Følg pull requests** – sætter Færdig, når jeg har merget eller lukket.

### Runner og agent

Runneren er et lille Python-program med et HTTP-API. n8n kalder `POST /opgaver` med Issue, titel og specifikation; Runneren svarer hurtigt med 202 og arbejder videre i baggrunden. `GET /status` bruges til at hente resultatet, og et kvitterings-endpoint rydder resultatet, når n8n har håndteret det. Runneren kloner repository til en separat arbejdskopi, opretter branchen issue-N, starter Claude Code CLI med specifikationen og registrerer status, tests, ændrede filer, varighed, prisestimat og antal ture.

Agentens afslutning er én af tre: færdig, spørgsmål eller sidder fast. Runneren har 30 minutters timeout og højst 80 ture. Den pusher kun issue-N-branchen; den pusher ikke til main. Runnerens HTTP-endpoints er beskyttet med `X-Fabrik-Token`. Tilstand og kørselslog gemmes lokalt, så resultater kan hentes efter agentens kørsel.

### GitHub som kontrol- og sporbarhedslag

De ni labels er tilstandene, og branchen issue-N plus “Closes #N” i PR'en forbinder kodeændringen med opgaven.

### Tilladelser og sikkerhed i implementeringen

- AI-forfineren må skrive forslag og spørgsmål, men må ikke godkende.
- n8n må læse Issues, flytte status, kommentere og oprette PR; den merger ikke.
- Runneren har tokenet og pusher kun branchen issue-N, aldrig main. Den nægter at pushe filer, der ligner hemmeligheder.
- Claude Code må læse/redigere projektfiler og køre Python/tests, men har begrænsede værktøjer; netværks- og farlige git-/slettekommandoer er ikke tilladt i agentens værktøjsliste.
- Jeg står for godkendelse, review, merge og manuel import af ændrede n8n-workflows.

Implementeringen gør dermed arbejdsgangen gentagelig: Issue → AI-forfining → menneskelig godkendelse → Runner/agent → test og resultat → PR → menneskelig review.

### Hvor langt nåede jeg, og hvordan blev fabrikken afprøvet

**Basic A og B.** Begge er gennemført: Runneren starter agenten, fabrikken opretter PR, og spørgsmål og timeout håndteres automatisk. Advanced-delen (fx hukommelse i Neo4j) er ikke implementeret.

**Issue #1 – testkørsel.** Før skiftet til Football Team Manager kørte jeg en testopgave. Første kørsel endte i Sidder fast efter 5 sekunder, fordi Claude Code ikke var logget ind. Fabrikken flyttede opgaven korrekt og postede loggen, men fejlbeskeden var uklar, så Runneren blev rettet til at vise agentens egen fejl. Anden kørsel gav PR #2 på 74 sekunder.

**Opsætning.** Ollamas cloudmodel krævede betaling (fejl 402), så jeg skiftede til lokal Qwen3 4B. Den skrev af og til kinesiske tegn i stedet for æøå; agenten opdagede det i Issue #5, og AI-trinnet retter nu de kendte tegn og advarer om resten.

**Issue #7 – review blev til ny opgave.** I reviewet af PR #6 fandt jeg, at kampresultatet blev gemt som fri tekst, så fx "abc" blev accepteret. Mit første forsøg på at sende den tilbage mislykkedes, fordi jeg satte kommentar og label på PR'en, som fabrikken ikke læser. Reviewet blev i stedet et nyt Issue, og fabrikken byggede rettelsen (to heltal, afvisning af ugyldige resultater og dubletter) i PR #8. Sammen med Issue #10 (versionsnummer, PR #11) har fabrikken behandlet otte opgaver.

## 4. Evaluering af softwarefabrikken

*Fabrikken blev afprøvet på fem reelle produktopgaver i Football Team Manager. Alle fem opgaver endte i merged pull requests.*

### Resultater fra de fem opgaver

| Issue | Funktion | PR | Tests* | Ture | Agenttid | Est. pris |
|---|---|---|---:|---:|---:|---:|
| [#3](https://github.com/Thomas-dahl-01/software-fabrik/issues/3) | Opret spillere | [#4](https://github.com/Thomas-dahl-01/software-fabrik/pull/4) | 9 | 17 | 1 min. | $0,36 |
| [#5](https://github.com/Thomas-dahl-01/software-fabrik/issues/5) | Registrér kampe | [#6](https://github.com/Thomas-dahl-01/software-fabrik/pull/6) | 23 | 20 | 2 min. | $0,54 |
| [#9](https://github.com/Thomas-dahl-01/software-fabrik/issues/9) | Mål og assists | [#12](https://github.com/Thomas-dahl-01/software-fabrik/pull/12) | 59 | 10 | 1 min. | ca. $0,34 |
| [#13](https://github.com/Thomas-dahl-01/software-fabrik/issues/13) | Spillerstatistik | [#14](https://github.com/Thomas-dahl-01/software-fabrik/pull/14) | 72 | 21 | 2 min. | ca. $0,68 |
| [#15](https://github.com/Thomas-dahl-01/software-fabrik/issues/15) | Træninger og fremmøde | [#16](https://github.com/Thomas-dahl-01/software-fabrik/pull/16) | 87 | 18 | 2 min. | ca. $0,63 |

\* Produkttesttal er kumulative rapporter fra de enkelte PR'er og skal ikke lægges sammen. Varighed er agentens køretid, ikke samlet tid fra idé til merge. Pris er Claude Codes estimat af API-prisen; alle kørsler var dækket af abonnement.

Runnerens egne tests består 9/9 lokalt. I agentens kørsler for #5 og #7 fejlede én af dem, fordi testen pusher til et lokalt testrepo, og agenten ikke må pushe. Det er ikke en kodefejl, men viser, at agentens begrænsninger virker, også når de rammer en test.

### Hvad fungerede?

- Hele kæden fra Issue til pull request fungerede i praksis, og alle fem PR'er blev gennemgået og merged.
- GitHub-labels gjorde status tydelig, mens kommentarer gav et sted til afklaringer. n8n kunne poll'e, forfine, starte agenten og hente resultater.
- Claude Code kunne undersøge den eksisterende kode, implementere funktioner på en separat branch og køre tests. De senere opgaver byggede videre på tidligere funktioner.

### Hvor stoppede fabrikken, og hvor måtte jeg gribe ind?

**Issue #3 – spillere.** Den første specifikation forbød nye databasetabeller, selvom produktet endnu ikke havde en spillertabel. AI'en spurgte om trøjenummerets datatype; jeg svarede, at det skulle være et tal. Agenten kunne derefter oprette den nødvendige tabel.

**Issue #5 – kampe.** Specifikationen var selvmodsigende om hjemme/ude-feltet og forbød samtidig en ny tabel. Agenten stoppede og foreslog en konkret datamodel. Jeg godkendte oprettelsen af tabellen kampe, hvorefter den fortsatte.

**Issue #9 – mål og assists.** AI'en antog kolonner, der ikke fandtes; agenten spurgte og foreslog en maal-tabel (se eksemplet i afsnit 2).

## 5. Evaluering, refleksion og fremtidigt arbejde

**Issue #13 – spillerstatistik.** Specifikationen krævede antal kampe pr. spiller, men produktet registrerede ikke kampdeltagelse. Agenten spurgte, hvordan kampantal skulle beregnes, og pegede på modstrid mellem omfang og acceptkriterier. Jeg besluttede at indføre en deltagelsestabel og fastholde de tre statistikker. Agenten implementerede løsningen.

**Issue #15 – træninger.** Specifikationen bad om fremmøde, men forbød nye tabeller og moduler og henviste til en struktur, der ikke fandtes. Agenten foreslog to tabeller og et særskilt modul. Jeg godkendte løsningen og præciserede, at visningen skulle vise både fremmødt og fraværende. Agenten implementerede og testede funktionaliteten.

### Samlet evaluering

Fabrikken opfyldte det centrale mål: fem opgaver blev kørt gennem en gentagelig proces og afleveret som pull requests, der blev merged. Den største styrke var kombinationen af automatisering og menneskelig kontrol. Agenten kunne undersøge kodebasen og stoppe ved uklarheder, mens jeg tog beslutninger om datamodel og omfang. Det var særligt vigtigt, fordi flere AI-forfininger indeholdt modstridende krav eller antog tabeller/kolonner, som ikke fandtes.

Fabrikken er dog ikke fuldt selvkorrigerende. Afklaringerne endte nogle gange kun i kommentartråden og PR'en, ikke i den oprindelige specifikation. AI-forfiningen kan stadig misforstå repository-kontekst, og agentens rapporterede tests/resultater skal kontrolleres.

### Refleksion, sikkerhed og fremtidigt arbejde

Jeg har bevidst beholdt mennesket som sidste kontrolpunkt. AI-trinnet må foreslå, men ikke godkende; n8n må oprette PR'er, men ikke merge; kodeagenten arbejder på en separat branch med begrænsede værktøjer og tidsgrænse; Runner-tokenet holdes adskilt fra agenten. Review før merge reducerer risikoen for fejl, men fjerner den ikke. En vigtig begrænsning er, at agenten stadig kan lave uhensigtsmæssige kodeændringer, og at sikkerheden afhænger af korrekt konfiguration af token, værktøjsliste og repository-rettigheder. Main bør være beskyttet med branch protection, så merge kræver review.

De vigtigste forbedringer vil være: (1) opdatere specifikationen automatisk efter menneskets svar, (2) kontrollere AI'ens datamodelpåstande mod repository før godkendelse, (3) samle ensartede målinger af ventetid, samlet varighed og omkostninger direkte fra Runner-loggen, (4) gøre test- og PR-review mere systematisk og (5) lade fabrikken bygge sine egne forbedringer som Issues; rettelserne af fabrikken blev i dette projekt lavet direkte. Samlet viser projektet, at en softwarefabrik kan automatisere meget af arbejdet, men at kvaliteten stadig afhænger af små opgaver, testbare krav, begrænsede rettigheder og menneskelig review.

### Repository og dokumentation

Offentligt repository: https://github.com/Thomas-dahl-01/software-fabrik
