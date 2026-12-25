# TEX-KNOW — Testable Experiments & Knowledge

[English](README.md) · [Français](README.fr.md) · **Nederlands** · [Tiếng Việt](README.vi.md)

**Sampling disagreements to audit changes in textile specification recovery**  
Kim Duc Tran en [Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) (corresponderend auteur)

Manuscript © 2026 Kim Duc Tran & Kim Phuc Tran · [Bronvermelding](CITATION.cff) · [Onderzoeksmateriaal `e865a63`](https://github.com/kimphuctran/TEX-KNOW/tree/e865a6336c6fdd3ba6022fd51e1f57bad38ad3b0)

[Breilab](https://kimphuctran.github.io/TEX-KNOW/?lang=nl) · [Volg een beslissing](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl#policy) · [Vergelijk de strategieën van juli op de gegevens van augustus](https://kimphuctran.github.io/TEX-KNOW/?lang=nl#transfer) · [Broncode en resultaten](https://github.com/kimphuctran/TEX-KNOW)

Welke gegevens heeft een productieteam nodig om de geregistreerde gewichtsklasse van breiwerk te reconstrueren? TEX-KNOW schermt de oppervlaktemassa (GSM) af tijdens de voorspelling. De ontologie legt vast welke velden beschikbaar zijn, wie ze beheert en onder welke voorwaarden ze toegankelijk zijn.

Als het team eerst de breistructuur moet raadplegen voordat het de garengegevens mag bekijken, maakt het verbeterde team op de gegevens van augustus nog steeds precies dezelfde **403 fouten**. De greedy referentieprocedure verandert haar voorspelling voor **1.146 waarnemingen**. Het aantal gevallen waarin de referentieprocedure juist voorspelt en het team een fout maakt, stijgt van **40 naar 209**. Identieke voorspellingen van het team kunnen zo tot verschillende beoordelingsbesluiten leiden.

## Wat verandert er bij beperkte toegang?

In de [oorspronkelijke vergelijking](https://github.com/kimphuctran/TEX-KNOW/tree/f7ff012c18c04f6ebce3d1621970e2a08299906a) raadplegen beide methoden eerst de breistructuur en daarna de garengegevens voor 0,50 krediet per dossier. De classificator die in juni op de ruwe velden is getraind, maakt in augustus 376 fouten. De combinatie van de twee voorspelde klassen op basis van de frequenties van juli geeft 494 fouten. Zowel de invoer als de leermethode veranderde. De [simulatiecode](study/access_cost.py) levert de [gepaarde uitkomsten](study/results/access_pair.csv).

In de [gecontroleerde vergelijking](study/controls/results/fitted.csv) gebruiken alle Extra Trees-decoders (ET) dezelfde labels uit juli en dezelfde instellingen. X bevat de gecodeerde bronvelden. P bevat de klassenscores en de voorspelde klasse van elk model uit juni. X+P combineert beide. Van Q16 tot Q2 worden de scores in steeds bredere intervallen ingedeeld, met behoud van de voorspelde klassen. D bevat alleen die klassen.

| Invoer | X | X+P | P | Q16 | Q8 | Q4 | Q2 | D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fouten in augustus | 366 | 273 | 269 | 333 | 471 | 419 | 474 | 494 |

P maakt over alle 4.300 dossiers van augustus minder fouten dan de oorspronkelijke classificator, maar meer op de 1.168 dossiers met nieuwe partijcodes (146 tegenover 125). Met D gaan zelfs bij de [achteraf best mogelijke deterministische regel](study/controls/results/floors.csv) minstens 160 eerder juiste antwoorden verloren. De grens ligt op 86.

In de CSV-bestanden staat H voor D. Met dezelfde decoder uit juli levert het toevoegen van de juniscores aan X al 93 van de 97 vermeden fouten op. Bij nieuwe lotcodes geeft P nog steeds minder fouten dan X uit juli (146 tegenover 183). De omkering geldt voor de oorspronkelijke classificator uit juni. Deze verkennende analyse gebruikt opnieuw de gegevens van augustus. Voor onafhankelijke bevestiging is een latere steekproef nodig.

De [vergelijking van adaptieve strategieën](study/controls/results/adaptive_control.csv) gebruikt de voorspelde klassen. Bij twee aanvragen per dossier maakt het vaste paar 494 fouten en de adaptieve keuze 531. Als de volledige beslisboom na maximaal drie aanvragen stopt, zijn er 377 fouten. Bij maximaal vier aanvragen zijn het er 403.

In de hoofdvergelijking volgen de enkele actor, de gecoördineerde update en dynamische programmering dezelfde paden. Een [wisseling van beheerder](study/results/access_cost.csv) vindt plaats tussen opeenvolgende aanvragen. De [toeslag per wissel](study/results/access_switch.csv) is hypothetisch.

Voor dezelfde kandidaat leiden behoud van de oude voorspellingen en herberekening van de referentie tot tegengestelde oordelen bij volledige labels in elk van de vier weken en in zes van de acht [groepen per week en partijcode](study/results/reference_strata.csv). De 1.168 rijen met nieuwe codes verklaren 89 van de 169 extra verloren correcte voorspellingen.

[Slechts 13 van de 81 geregistreerde positieve afkeurhoeveelheden](study/results/outcome_check.csv) vallen binnen de 1.074 afwijkingen van de herberekende referentie. Bij 1.797 rijen ontbreekt de afkeurhoeveelheid. Deze analyse meet geen fysieke defectdetectie. Controleer de geaggregeerde resultaten met `python study/check_extensions.py`.

## Steekproeven voor de beoordeling van een wijziging

Met `python reproduce.py` controleert u de berekeningen op basis van de geaggregeerde aantallen. Bij een vaste steekproef wordt 10%, 25% of 50% van de afwijkende voorspellingen beoordeeld. Bij stapsgewijze toetsing wordt het risico van 5% over deze drie momenten verdeeld. Zo nodig volgt een volledige controle. Zodra de 87e eerder juiste beslissing verloren gaat, kan de controle bij elke trekvolgorde met hetzelfde oordeel stoppen. Bij de opnieuw berekende referentie daalt het gemiddelde aantal controles van 1.074 naar 445,36. Bij de twee andere referenties blijft het gelijk. Deze uitkomsten gelden voor het onderzochte bestand met breigegevens.

[operating.py](study/operating.py) → [operating.csv](study/results/operating.csv) · [curtailment.py](study/curtailment.py) → [curtailment.csv](study/results/curtailment.csv)

## Wetenschappelijke kennis ontdekken met HCLM

Ik wil wetenschappers helpen bepalen welke waarneming een werkhypothese kan weerleggen en wanneer er genoeg bewijs is om de werkwijze aan te passen. Met Human-Centered Learning Mechanics (HCLM) leggen mensen vast wat ze als vooruitgang beschouwen, wat ze willen beschermen en wanneer ze stoppen.

**Welke vragen blijven open na een voorspelling?**

Een blackboxmodel kan uitkomsten rangschikken naar waarschijnlijkheid. De bijdrage van elk kenmerk kan die rangschikking helpen verklaren. Daarmee weten we nog niet of een extra meting de kosten waard is, welke eerdere beslissingen door de wijziging zouden veranderen of wie de wijziging mag goedkeuren.

**Hoe ik een wijzigingsvoorstel toets**

Leg vóór de analyse vast welke verklaringen met elkaar concurreren, welke tests uitvoerbaar zijn en welk risico aanvaardbaar is. Vergelijk doorgaan met de volgende test met nu stoppen. Noteer welk bewijs de beslissing zou doen kantelen. Laat een beoordelaar vervolgens de wijziging goedkeuren, uitstellen of afwijzen. Ook als het voorspelmodel moeilijk te doorgronden is, kan de beslisregel controleerbaar zijn.

**Wat dit lab laat zien**

In de breigegevens leiden dezelfde 403 voorspellingsfouten tot tegengestelde auditbesluiten. Het verschil zit in de manier waarop de eerdere werkwijze wordt uitgevoerd nadat de toegang tot de garengegevens is gewijzigd. Het lab toetst de beoordelingsregel op een vast gegevensbestand. Daaruit valt geen fysieke oorzaak van gebreken af te leiden.

**Waar ik de aanpak verder wil toetsen**

Bij textielrecycling kan de aanpak nuttig zijn als bij de identificatie van vezels schaars monstermateriaal wordt verbruikt. Vergelijk bij gemengde garens een samenstellingsanalyse met een controle van de breistructuur voordat u een nieuw proefstuk uitsnijdt. Onderzoek in een ververij of de omstandigheden in het verfbad of de vezelsamenstelling een kleurafwijking beter verklaren. Herhaal de proef daarna op onafhankelijke partijen.

[Artikel over HCLM](https://arxiv.org/abs/2605.22940) · [Interpreteerbare modellen en black boxes](https://arxiv.org/abs/1811.10154) · [Onderzoeksprogramma](https://sites.google.com/view/kim-phuc-tran)

De [gevoeligheidsanalyse van het team](study/results/sensitivity.csv) omvat 176 trainingen met twee agenten en 44 met één agent. Bij een vaste toegangsvolgorde en het volledige testbudget steeg door een gecoördineerde aanpassing het verlies inclusief kosten in augustus bij 15 van de 44 getrainde teams. Een verbetering volgens het geschatte model kan dus uitblijven bij toepassing op latere gegevens. Controleer de gepubliceerde totalen met `python study/sensitivity.py --verify`.

## Probeer het lab uit

1. [Volg het getrainde team](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl#policy). Kies de voorspelling van een paneel en bekijk de volgende aanvraag, de kosten van alternatieven en het resterende budget.
2. [Probeer de correctie in één stap](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl&policy=repair#policy). Deze strategie opent eerst het garenpaneel. [Stel de breistructuur verplicht vóór het garen](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl&policy=repair&access=ordered#policy) en bekijk hoe de eerste beslissing verandert.
3. [Bekijk de ontologie](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl#ontology), [vergelijk drie referentieprocedures](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl#references) of [pas het beschikbare budget aan](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl#frontier).
4. [Beoordeel een wijzigingsvoorstel](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=nl#review). Het goedkeuringsbesluit in dit voorbeeld blijft in de browser.

Beide pagina’s werken ook offline. Pak de repository uit, laat de JavaScript-, CSS- en SVG-bestanden naast de HTML-bestanden staan en open `index.html`.

## Gegevens en beslismodel

De gegevens komen uit [Knitting-dataset, versie 1](https://doi.org/10.17632/vs2vjzkw5h.1) van Toufique Ahmed, Mendeley Data (2025), beschikbaar onder [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Het [bijbehorende artikel](https://doi.org/10.1016/j.dib.2025.111873) beschrijft de productiegegevens. De datums in de originele werkmap vallen in 2022, terwijl de beschrijving in de databank 2023 vermeldt. We volgen de volgorde van de maanden en dagen in de werkmap.

| Deelverzameling | Waarnemingen | Gebruik |
|---|---:|---|
| Juni | 4.401 | De encoders en de classificatiemodellen per paneel trainen |
| Juli | 3.868 | De gezamenlijke verdeling schatten en strategieën kiezen |
| Augustus | 4.300 | De vastgelegde strategieën evalueren |
| Nieuwe partijen in augustus | 1.168 | De overdraagbaarheid toetsen op waarnemingen met een ingevulde partijcode waarvan geen enkel door komma’s gescheiden onderdeel in juni of juli voorkwam |

De drie maanden bevatten samen 12.569 waarnemingen. De laatste rij is een deelverzameling van augustus. De te voorspellen specificatie is de geregistreerde oppervlaktemassa in gram per vierkante meter (GSM). We onderscheiden drie klassen, namelijk ≤140, >140 tot en met 200 en >200. We meten hoe goed de strategieën de geregistreerde klasse reconstrueren. De toegangsregel, de prijzen en het budget zijn experimentele aannames. Er is geen materiaalbesparing of verbetering van menselijke prestaties gemeten.

| Beheerder | Paneel | Invoervelden |
|---|---|---|
| Agent A | Machine | Merk, diameter en machinefijnheid |
| Agent A | Breistructuur | Structuur van het breiwerk |
| Agent B | Garen | Garennummer en samenstelling |
| Agent B | Steek | Steekinstelling |

De [JSON-LD-ontologie](study/ontology.jsonld) koppelt deze panelen aan gegevensvelden en toegangsrechten. Bij een vaste toegangsvolgorde moet de breistructuur worden geraadpleegd voordat de garengegevens toegankelijk zijn. Elk paneel mag één keer worden geopend en kost 0,25 kredieteenheid. De uitgaven moeten op elk beslispad binnen het testbudget blijven. Voor de hoofdvergelijking gebruiken we een budget van 1 en berekenen we het verlies inclusief kosten als **J = fractie foutieve classificaties + 0,10 × gemiddelde uitgaven**.

Elk paneel geeft de GSM-klasse terug die het eigen classificatiemodel voorspelt. Vier berichten met elk drie mogelijke waarden leveren 81 mogelijke combinaties op. De planningsverdeling bestaat voor 99% uit de empirische verdeling van juli en voor 1% uit een uniforme verdeling over de 243 combinaties van berichten en werkelijke klassen. Het [leeralgoritme van het team](study/team.py) doorloopt de toestanden 64 keer met wisselende voorrang. Eén gecoördineerde aanpassing vergelijkt alle toegestane aanvragen met de optie om te stoppen, uitgaande van de geleerde vervolgstrategie.

## Interpretatie van de resultaten

### Wat verandert er bij beperkte toegang?

| Evaluatie in augustus | Vrije volgorde | Breistructuur vóór garen |
|---|---:|---:|
| Eerste aanvraag van het verbeterde team | Garen | Breistructuur |
| Fouten van het verbeterde team | 403 | 403 |
| Gemiddelde uitgaven | 0,44959 | 0,54087 |
| Fouten van de greedy procedure | 532 | 1.029 |
| Juiste beslissingen van de greedy procedure die verloren gaan | 40 | 209 |
| Bovengrens voor dat aantal bij controle van een vast kwart van de verschillen | 50 | 256 |

[Vergelijking van werkwijzen](study/results/ontology_comparison.csv) · [Aantallen per combinatie van juiste en foute voorspellingen](study/results/overlap.csv) · [Alle 12 toegangsregels bij twee budgetten](study/results/ontology_edges.csv)

De verbeterde strategieën voorspellen bij alle 81 combinaties dezelfde klasse. De strategie met een vaste toegangsvolgorde opent voor 1.570 waarnemingen in augustus één extra paneel. Van de 403 gevallen waarin het team een fout maakt, voorspellen beide greedy procedures er 28 juist. Alleen de oorspronkelijke procedure heeft er 12 juist en alleen de procedure met aangepaste volgorde 181. In de overige 182 gevallen hebben beide het fout. Het verschil van 206 tussen de bovengrenzen bestaat uit een toename van 169 verloren juiste beslissingen en een toename van 37 in de afstand tussen de waargenomen telling en de bijbehorende auditgrens.

Bij vrije toegang maakt het oorspronkelijke team 430 fouten. Na de gecoördineerde aanpassing behaalt het team in augustus dezelfde waarde van de doelfunctie als de afzonderlijke agent en de oplossing via dynamische programmering. Een apart [vast classificatiemodel](study/results/knit_fixed.csv) dat de ruwe velden voor breistructuur en garen samen gebruikt, maakt 376 fouten bij uitgaven van 0,50 per waarneming. In die vergelijking veranderen zowel de representatie van de gegevens als de regel voor het opvragen ervan.

### Hoe goed werken de strategieën op andere gegevens?

Voor elke referentieprocedure tellen we als nieuwe fout een geval waarin de referentieprocedure juist voorspelt en de kandidaatstrategie een fout maakt. Deel het aantal nieuwe fouten door het totale aantal waarnemingen. **H** is hieronder het hoogste van de drie aandelen nieuwe fouten. Alle drie de referentieprocedures voldoen aan de eis om de breistructuur vóór het garen te raadplegen.

- **G1** berekent bij elke stap de greedy keuze opnieuw onder de verplichte volgorde.
- **L0** betaalt voor het verplichte paneel en behoudt de beslissingen van de eerdere procedure.
- **P0** vraagt dezelfde panelen op als L0 en gebruikt alle verkregen resultaten voor de voorspelling.

| Strategie bepaald op de gegevens van juli | Augustus H | Augustus J | Nieuwe partijen H | Nieuwe partijen J |
|---|---:|---:|---:|---:|
| Minimaal geschat verlies | 4,860% | 0,14781 | 8,219% | 0,17038 |
| Geschatte gezamenlijke verdeling | 3,306% | 0,18041 | 6,358% | 0,20653 |
| TV-straal van 0,05 voor de gezamenlijke verdeling | 3,903% | 0,18398 | 6,028% | 0,20285 |
| Exacte kansen per afzonderlijk paneel | 5,543% | 0,18854 | 6,315% | 0,20247 |
| Exacte kansen voor alle zes paneelparen | 3,193% | 0,16252 | 3,986% | 0,15681 |
| Alle paren en een TV-straal van 0,05 voor de a-prioriverdeling | 2,899% | 0,15557 | 4,885% | 0,16795 |

[Optimalisatieresultaten](study/results/dro_training.csv) · [Alle evaluaties van vastgelegde strategieën](study/results/dro_replay.csv) · [Gevoeligheidscurven](study/results/dro_frontier.csv) · [Verschuivingen in de verdeling](study/results/dro_coverage.csv)

De eerste regel minimaliseert de geschatte J. De andere vijf minimaliseren eerst het hoogste aandeel nieuwe fouten over de opgegeven verdelingen en minimaliseren vervolgens de geschatte J binnen die grens. De percentages zijn gemiddelden over de gerandomiseerde keuzes van de strategie. De kansen voor afzonderlijke panelen en paneelparen zijn voorwaardelijk op de werkelijke GSM-klasse. TV staat voor totale variatie. Bij TV op de gezamenlijke verdeling mag de hele verdeling variëren. Bij TV op de a-prioriverdeling mogen de frequenties van de GSM-klassen variëren.

De minimale H in het geschatte model bedraagt 2,3865% bij de gezamenlijke verdeling van juli, 6,0620% bij exacte kansen per paneel en 3,0512% bij exacte kansen per paar. Dat zijn grenzen voor het ontwerp. De tabel toont de prestaties op andere gegevens. Beide evaluatieverdelingen van augustus vallen buiten alle 21 geteste verzamelingen van mogelijke verdelingen. Deze gevoeligheidsexperimenten geven geen garantie voor toekomstige productie.

### Hoe verloopt de beoordeling?

De browser gebruikt hypergeometrische grenzen voor een steekproef van vaste omvang uit de gevallen waarin de beslissingen verschillen. In het voorbeeld moet de bovengrens voor het verschil in verlies inclusief kosten strikt negatief zijn en mag het aandeel nieuwe fouten hoogstens 2% bedragen. In augustus komt dat neer op maximaal 86 gevallen. De toets bepaalt of het voorstel voor beoordeling in aanmerking komt. De gebruiker neemt vervolgens zelf een besluit.

Een [tweede audit](study/audit_joint.py) berekent exacte staartkansen voor een eindige populatie, zowel voor het aantal nieuwe fouten als voor het aantal nieuwe fouten min het aantal herstelde fouten. De [vaste steekproefplannen](study/results/audit_joint_fixed.csv) gebruiken een significantieniveau van 0,05. Bij de [analyse met vooraf geplande toetsmomenten](study/results/audit_joint_schedule.csv) worden de gevallen waarin de beslissingen verschillen eenmaal in willekeurige volgorde gezet. De toets kan al slagen na controle van 10%, 25% of 50% van die gevallen, telkens op niveau 1/60. Blijft de uitkomst onzeker, dan worden alle gevallen gecontroleerd. De toetsmomenten moeten vooraf vastliggen. De resultaten gelden voor een vast gegevensbestand en rechtvaardigen geen herhaalde steekproeven totdat de toets slaagt.

## Het onderzoek reproduceren

Voer de volgende opdrachten uit in de hoofdmap van een uitgepakte, beschrijfbare kopie van de repository. De code is getest met Python 3.12 en Node.js 24. Gebruik Python met ingeschakelde asserties.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-team.js
node test-ontology.js
node test-reference.js
node test-transfer.js
```

De standaardopdracht voor Python controleert de opgeslagen beslisbomen, de ontologie, de budgetbeperkingen, vier certificaten met rationale getallen en de evaluatieresultaten. Ook worden de audittabellen voor het eindige gegevensbestand opnieuw berekend. De Node-scripts controleren de browsergegevens en de bediening van het lab. Deze opdrachten werken met de gepubliceerde geaggregeerde gegevens. Voor twee controles die alleen de standaardbibliotheek van Python gebruiken, voert u `python study/check_frontier.py` en `python study/check_transfer.py` uit.

| Opdracht | Berekeningen |
|---|---|
| `python reproduce.py --transfer` | Herhaalt de optimalisatie voor de overdraagbaarheidsexperimenten op basis van [geaggregeerde aantallen per combinatie](study/results/frontier_inputs.json), past 130 regels toe op vier tabellen en maakt de grafiek en de gegevens voor de browser opnieuw aan. |
| `python reproduce.py --workbook /path/to/production.xlsx` | Controleert de oorspronkelijke werkmap, maakt het lokale gegevensbestand aan, traint de classificatiemodellen en strategieën opnieuw, herhaalt de optimalisatie en audits en genereert alle figuren en browsergegevens opnieuw. |
| `python reproduce.py --refit` | Herhaalt de volledige berekening met het lokale gegevensbestand dat met de voorgaande opdracht is gemaakt. |
| `python reproduce.py --controls` | De vergelijkingen onder gelijke voorwaarden opnieuw berekenen en controleren met het eerder aangemaakte lokale gegevensbestand. |
| `python build-transfer.py` | Werkt alleen de zes getoonde strategieën bij op basis van het CSV-bestand met de evaluatieresultaten. |

Download voor een volledige herberekening de **oorspronkelijke Excel-werkmap met 21 kolommen** van [Mendeley Data](https://doi.org/10.17632/vs2vjzkw5h.1). Het verwerkte CSV-bestand heeft een andere structuur. Het [conversiescript](study/knit_source.py) controleert de SHA-256-controlesom, normaliseert de tekst en markeert nieuwe partijen voordat de volledige partijcodes worden verwijderd. Het afgeleide gegevensbestand en de beslispaden per waarneming blijven lokaal. De openbare versie bevat geaggregeerde resultaten, beslisregels en synthetische paden door de geschatte strategieën.

Stel vóór een volledige herberekening `WORKERS=1` in om parallelle training van classificatiemodellen te beperken. Numerieke optimalisatieprogramma’s kunnen bij gelijke waarden verschillende strategieën kiezen. De [opgeslagen regels](study/results/dro_rules.json) leggen de gerapporteerde beslissingen vast. De [analyse van nagenoeg gelijkwaardige oplossingen](study/results/dro_ties.csv) evalueert bijna-optimale alternatieven op de twee steekproeven van augustus. De gegenereerde figuren blijven in de lokale map `paper/`.

---

Kim Duc Tran & Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille · International Chair in Data Science and Explainable Artificial Intelligence, Dong A University · [TEX-KNOW op GitHub](https://github.com/kimphuctran/TEX-KNOW)
