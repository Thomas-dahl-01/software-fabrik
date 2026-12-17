# Specifikationsskabelon

Den grove idé i GitHub Issue skal være kort. Workflow 1 i n8n sender idéen og den relevante samtale til Ollama (Qwen3 4B), som omsætter den til en struktureret specifikation. Skabelonen er defineret i [`n8n/prompts/forfining.md`](../n8n/prompts/forfining.md).

| Felt | Indhold | Formål |
|---|---|---|
| Titel | Kort, handlingsorienteret titel | Gør opgaven let at identificere. |
| Mål | Hvad der skal bygges | Beskriver det ønskede resultat. |
| Hvorfor | Brugerens problem eller behov | Giver kontekst for implementeringsvalg. |
| Omfang | Funktioner, der skal med | Afgrænser leverancen. |
| Uden for omfang | Funktioner, der ikke skal med | Modvirker unødvendige udvidelser. |
| Begrænsninger | Teknologi, mapper, afhængigheder og regler | Beskytter projektets struktur. |
| Acceptkriterier | Konkrete, testbare krav | Gør resultatet efterprøveligt. |
| Tests | Tests, der skal skrives og køres | Kontrollerer implementeringen. |
| Område i repoet | Forventede filer og mapper | Afgrænser agentens ændringer. |
| Antagelser | Valg modellen har udledt | Gør usikkerhed synlig. |
| Spørgsmål til dig | Uafklarede væsentlige beslutninger | Forhindrer agenten i at gætte. |
| Vurdering | Størrelse, risiko og anbefaling | Giver mennesket et beslutningsgrundlag; AI'en godkender ikke. |

## Begrundelse for formatet

- **Struktureret JSON-output:** Ollama returnerer JSON, hvorefter n8n formaterer det som en GitHub-kommentar. Det giver mere ensartede felter end fri tekst.
- **Acceptkriterier og tests:** De gør opgaven konkret og giver agenten et grundlag for at kontrollere implementeringen.
- **Uden for omfang og begrænsninger:** De skal holde ændringerne små og beskytte eksisterende funktionalitet.
- **Spørgsmål og antagelser:** Modellen skal synliggøre manglende information i stedet for at træffe væsentlige beslutninger selv.
- **Menneskelig godkendelse:** Modellen må anbefale, at opgaven er klar, men kun mennesket må sætte status til `Godkendt`.

## Faktisk eksempel – Issue #9: Mål og assists

**Grov idé:**
> Registrér hvem der scorede og hvem der lavede assist i en kamp.

**Første AI-forfining:** Modellen foreslog at gemme målscorer og assist i tabellen `kampe` og antog, at tabellen havde relevante kolonner. Det var forkert i forhold til den eksisterende database.

**Agentens kontrol:** Claude Code læste den eksisterende kode og opdagede, at `kampe` havde én række pr. kamp og ingen kolonner til målscorer eller assist. Agenten stoppede og foreslog en separat `maal`-tabel med `kamp_id`, `scorer_id` og valgfri `assist_id`.

**Menneskets afklaring:** Du godkendte den nye tabel, relationerne til `kampe` og `spillere`, at assist måtte være NULL, og at ugyldige ID'er skulle afvises uden at gemme. Først derefter fortsatte agenten.

**Resultat:** Agenten oprettede `maal.py`, ændrede databaseinitialiseringen og skrev tests. PR #12 blev merged, og agenten rapporterede 59 beståede produkttests.

Se [Issue #9](https://github.com/Thomas-dahl-01/software-fabrik/issues/9) og [PR #12](https://github.com/Thomas-dahl-01/software-fabrik/pull/12) for den fulde dialog og implementering.