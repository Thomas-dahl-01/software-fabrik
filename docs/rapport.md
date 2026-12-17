# Rapport – Softwarefabrik

## 1. Formål og produkt

Formålet var at bygge en lille softwarefabrik, der modtager en opgave, forfiner den med AI, venter på menneskelig godkendelse, lader en kodeagent implementere den og afleverer ændringerne som en pull request. Projektet demonstrerer en kontrolleret udviklingsproces, ikke blot kodegenerering.

Fabrikkens produkt er Football Team Manager, en Python-terminalapplikation til at administrere spillere, kampe, mål og assists, spillerstatistik og træninger.

## 2. Arkitektur og teknologivalg

- **GitHub Issues og labels:** Opgaver og deres status gennem processen.
- **n8n:** Orkestrerer fire workflows: forfin opgave, start opgave, hent resultater og følg pull requests.
- **Ollama med Qwen3 4B:** Lokal AI-model, der omsætter en grov idé og kommentarhistorik til en struktureret specifikation.
- **Python Runner:** Modtager godkendte opgaver, starter kodeagenten, følger resultatet og håndterer status og timeout.
- **Claude Code CLI:** Læser repository, implementerer på en separat `issue-N`-branch, kører tests og afleverer ændringer.
- **Pull Requests:** Gør det muligt for mennesket at gennemgå kode før merge.

Arkitekturen er beskrevet i [`arkitektur.md`](arkitektur.md). Runneren kræver token ved beskyttede endpoints. Agenten arbejder på en separat branch med en timeout på 30 minutter. AI'en kan ikke selv godkende en opgave til bygning.

## 3. Specifikation og AI-forfining

En kort GitHub-idé forfines af Ollama til felterne titel, mål, hvorfor, omfang, uden for omfang, begrænsninger, acceptkriterier, tests, repo-område, antagelser, spørgsmål og vurdering. Output struktureres som JSON og formateres af n8n til en Issue-kommentar. Den fulde prompt og skabelon findes i [`../n8n/prompts/forfining.md`](../n8n/prompts/forfining.md) og [`specifikationsskabelon.md`](specifikationsskabelon.md).

Formatet gør opgaverne mere ensartede. Acceptkriterier og tests gør dem efterprøvelige, mens spørgsmål og antagelser synliggør usikkerhed. Mennesket træffer de væsentlige beslutninger.

## 4. Implementering og afprøvning

Fabrikken blev brugt til fem produktopgaver. Alle fem pull requests blev merged:

| Issue | Funktion | PR | Produkttests rapporteret |
|---|---|---:|---:|
| #3 | Opret spillere | #4 | 9 bestået |
| #5 | Registrér kampe | #6 | 23 bestået |
| #9 | Mål og assists | #12 | 59 bestået |
| #13 | Spillerstatistik | #14 | 72 bestået |
| #15 | Træninger og fremmøde | #16 | 87 bestået |

Testtallene er kumulative rapporter fra de enkelte PR'er og skal ikke lægges sammen. Runnerens egne tests blev desuden kørt lokalt med 9/9 bestået. Den første testkørsel af kampopgaven havde 1 fejl i runner-testene; en senere samlet kørsel bestod.

## 5. Evaluering og menneskelig kontrol

Fabrikken gennemførte hele kæden fra Issue til merged PR. De vigtigste menneskelige indgreb opstod, når specifikationerne var i konflikt med den eksisterende datamodel:

- Ved Issue #5 godkendte mennesket en ny kamptabel, fordi specifikationen både krævede kampregistrering og forbød tabellen.
- Ved Issue #9 opdagede agenten, at den foreslåede lagring af mål i kamptabellen ikke passede til den eksisterende struktur. Mennesket godkendte en særskilt måltabel med valgfri assist.
- Ved Issue #13 blev det besluttet at indføre en deltagelsestabel, så antal kampe pr. spiller kunne beregnes reelt.
- Ved Issue #15 blev to træningstabeller og et særskilt modul godkendt, og visningen blev præciseret til både fremmødt og fraværende.

AI-forfiningen kunne give modstridende krav eller antage databasemodeller, der ikke fandtes. Kodeagentens inspektion af repository og dens spørgsmål var derfor vigtige sikkerhedsnet. En begrænsning var, at agenten ikke kunne opdatere Issue-specifikationen efter menneskets afklaringer; beslutningerne står i kommentartråden og PR'en.

## 6. Sikkerhed, begrænsninger og videre arbejde

Fabrikken bruger et tokenbeskyttet Runner-API, en separat branch pr. opgave og en tidsgrænse på 30 minutter. Kodeændringer afleveres som PR'er, så de kan gennemgås før merge. Hemmeligheder ligger i lokal miljøkonfiguration og skal ikke committes.

Mulige forbedringer er automatisk opdatering af specifikationen efter afklaringer, kontrol af AI-specifikationens påstande mod den aktuelle datamodel, mere ensartet logning af samlet varighed og omkostninger samt bedre håndtering af tegnkodningsfejl.

## 7. Konklusion

Projektet demonstrerer en softwarefabrik, der har produceret fem sammenhængende funktioner til Football Team Manager gennem en gentagelig Issue-til-PR-proces. Den vigtigste læring er, at AI kan automatisere en stor del af forfining og implementering, men tydelige acceptkriterier, tests, adgangsbegrænsninger og menneskelig godkendelse er nødvendige for at holde processen pålidelig.