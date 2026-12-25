# TEX-KNOW — Testable Experiments & Knowledge

[English](README.md) · **Français** · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Sampling disagreements to audit changes in textile specification recovery**  
Kim Duc Tran et [Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) (auteur correspondant)

Manuscrit © 2026 Kim Duc Tran & Kim Phuc Tran · [Référence](CITATION.cff) · [Ressources de recherche `e865a63`](https://github.com/kimphuctran/TEX-KNOW/tree/e865a6336c6fdd3ba6022fd51e1f57bad38ad3b0)

[Laboratoire de tricotage](https://kimphuctran.github.io/TEX-KNOW/?lang=fr) · [Suivre une décision](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=fr#policy) · [Évaluer les stratégies de juillet sur les données d’août](https://kimphuctran.github.io/TEX-KNOW/?lang=fr#transfer) · [Code et résultats](https://github.com/kimphuctran/TEX-KNOW)

Quels dossiers consulter pour retrouver la classe de grammage inscrite dans une archive de tricotage ? TEX-KNOW masque le grammage (GSM) pour la prédiction. L’ontologie précise les champs, les responsabilités et les conditions d’accès.

Sur les données d’août, imposer la consultation du dossier de structure avant celui du fil laisse inchangées les **403 erreurs** de l’équipe après correction. La stratégie gloutonne de référence modifie en revanche ses prédictions sur **1 146 observations**. Le nombre de cas où cette stratégie prédit juste et où l’équipe se trompe passe de **40 à 209**. Des prédictions identiques peuvent donc conduire à des décisions différentes lors de l’examen.

## Que change une restriction d’accès ?

Dans la [comparaison initiale](https://github.com/kimphuctran/TEX-KNOW/tree/f7ff012c18c04f6ebce3d1621970e2a08299906a), les deux méthodes consultent la structure puis le fil pour 0,50 crédit par dossier. Le classifieur entraîné en juin sur les champs bruts commet 376 erreurs en août. La combinaison des deux classes prédites selon les fréquences de juillet en donne 494. Les données d’entrée et la méthode d’apprentissage changent toutes deux. Le [code de simulation](study/access_cost.py) produit les [résultats appariés](study/results/access_pair.csv).

Pour la [comparaison à conditions égales](study/controls/results/fitted.csv), tous les décodeurs Extra Trees (ET) utilisent les mêmes étiquettes de juillet et les mêmes réglages. X regroupe les champs sources encodés. P conserve les scores de chaque modèle de juin et la classe prédite. X+P réunit les deux. De Q16 à Q2, les scores sont répartis en intervalles de plus en plus larges et les classes prédites sont conservées. D ne garde que ces classes.

| Entrée | X | X+P | P | Q16 | Q8 | Q4 | Q2 | D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Erreurs en août | 366 | 273 | 269 | 333 | 471 | 419 | 474 | 494 |

P commet moins d’erreurs que le classifieur historique sur l’ensemble des 4 300 dossiers d’août, mais davantage sur les 1 168 dossiers portant de nouveaux codes de lot (146 contre 125). Avec D, même la [meilleure règle déterministe choisie a posteriori](study/controls/results/floors.csv) perd au moins 160 réponses auparavant correctes, au-delà de la limite de 86.

Dans les fichiers CSV, H désigne D. À décodeur de juillet identique, l’ajout des scores de juin à X explique 93 des 97 erreurs évitées. Sur les nouveaux codes, P garde l’avantage sur X ajusté en juillet (146 contre 183). L’inversion concerne le classifieur initial de juin. Cette analyse exploratoire réutilise les données d’août. Une confirmation indépendante exige un échantillon ultérieur.

La [comparaison des stratégies adaptatives](study/controls/results/adaptive_control.csv) utilise les classes prédites. À deux consultations par dossier, la paire fixe donne 494 erreurs et le choix adaptatif 531. L’arbre complet arrêté après trois consultations au plus donne 377 erreurs. Avec quatre consultations possibles, il en donne 403.

L’acteur unique, la mise à jour coordonnée et la programmation dynamique suivent les mêmes chemins dans la comparaison principale. Un [changement de responsable](study/results/access_cost.csv) se compte entre deux consultations consécutives. [Le surcoût étudié](study/results/access_switch.csv) est hypothétique.

Pour le même candidat, [l’analyse par semaine et par code de lot](study/results/reference_strata.csv) montre que conserver les anciennes prédictions ou recalculer la référence conduit à des verdicts opposés sur les données entièrement étiquetées de chacune des quatre semaines et de six des huit sous-groupes. Les 1 168 lignes de nouveaux codes représentent 89 des 169 pertes supplémentaires de prédictions correctes.

[Seules 13 des 81 quantités de rebut positives enregistrées](study/results/outcome_check.csv) figurent parmi les 1 074 désaccords avec la référence recalculée. La quantité est absente dans 1 797 lignes. Cette reprise ne mesure pas la détection de défauts physiques. Vérifiez les comparaisons agrégées avec `python study/check_extensions.py`.

## Échantillonnage pour évaluer une mise à jour

La commande `python reproduce.py` vérifie les calculs à partir des effectifs agrégés. Chaque plan fixe examine 10 %, 25 % ou 50 % des désaccords. Le plan à étapes répartit le risque de 5 % entre ces trois examens successifs, puis vérifie la totalité des cas si nécessaire. Dès la 87e décision correcte perdue, un arrêt immédiat conserve le verdict pour tout ordre de tirage. Face à la référence recalculée, l’effectif moyen passe de 1 074 à 445,36. Il reste inchangé pour les deux autres références. Ces résultats portent sur le fichier de tricotage étudié.

[operating.py](study/operating.py) → [operating.csv](study/results/operating.csv) · [curtailment.py](study/curtailment.py) → [curtailment.csv](study/results/curtailment.csv)

## La découverte de connaissances scientifiques avec HCLM

Je cherche à déterminer quelle observation pourrait réfuter une hypothèse et à quel moment les preuves justifient un changement de pratique. Avec Human-Centered Learning Mechanics (HCLM), les personnes responsables définissent les progrès attendus, les acquis à préserver et les conditions d’arrêt.

**Les questions que laisse ouvertes une prédiction**

Un modèle boîte noire peut classer les résultats possibles. Une analyse de la contribution des variables peut éclairer ce classement. Ces éléments seuls ne disent pas si une mesure supplémentaire vaut son coût, quelles décisions correctes seraient perdues ni qui peut autoriser le changement.

**Comment je mets une proposition à l’épreuve**

Avant d’examiner les résultats, préciser les hypothèses concurrentes, les essais possibles et la limite de risque. Comparer le prochain essai à l’arrêt. Consigner ce qui ferait changer la décision, puis laisser la personne responsable accepter, différer ou refuser la modification. La règle de décision reste vérifiable même si le prédicteur est opaque.

**Ce que montre cette étude**

Sur les données de tricotage, les mêmes 403 erreurs de prédiction conduisent à deux conclusions d’audit opposées. Tout dépend de la manière dont la procédure antérieure est appliquée après modification des droits d’accès à la fiche du fil. L’expérience évalue la règle de révision sur un historique fixe. Elle ne permet pas d’établir la cause physique d’un défaut.

**Prochaines pistes à évaluer**

Dans le recyclage textile, identifier les fibres peut consommer de précieux échantillons. Pour un fil mélangé, on pourrait comparer l’apport d’une analyse de composition et celui d’un examen de la structure avant de découper une nouvelle éprouvette. En teinture, on pourrait tester si les paramètres du bain ou la composition des fibres expliquent mieux un écart de nuance, puis répéter l’essai sur des lots indépendants.

[Article sur HCLM](https://arxiv.org/abs/2605.22940) · [Interprétabilité et boîtes noires](https://arxiv.org/abs/1811.10154) · [Programme de recherche](https://sites.google.com/view/kim-phuc-tran)

[L’analyse de sensibilité](study/results/sensitivity.csv) couvre 176 apprentissages à deux agents et 44 à un seul agent. Avec accès ordonné et budget complet, la mise à jour coordonnée a augmenté la perte incluant les coûts en août dans 15 des 44 essais à deux agents. Un gain sur le modèle ajusté peut disparaître sur les données ultérieures. Vérifiez les agrégats avec `python study/sensitivity.py --verify`.

## Essayer le laboratoire

1. [Rejouez les décisions de l’équipe entraînée](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=fr#policy). Choisissez la prédiction d’un dossier pour voir la demande suivante, le coût des autres options et le budget restant.
2. [Essayez la correction en une étape](https://kimphuctran.github.io/TEX-KNOW/team.html?policy=repair&lang=fr#policy). Le dossier du fil s’ouvre en premier. [Imposez la consultation préalable de la structure](https://kimphuctran.github.io/TEX-KNOW/team.html?policy=repair&access=ordered&lang=fr#policy) et observez le changement de première décision.
3. [Explorez l’ontologie](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=fr#ontology), [comparez trois procédures de référence](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=fr#references) ou [modifiez le budget disponible](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=fr#frontier).
4. [Examinez une modification proposée](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=fr#review). L’approbation simulée reste dans le navigateur.

Les deux pages fonctionnent aussi hors ligne. Décompressez le dépôt, conservez les fichiers JavaScript, CSS et SVG dans le même répertoire que les fichiers HTML et ouvrez `index.html`.

## Données et modèle de décision

L’étude utilise [Knitting-dataset, version 1](https://doi.org/10.17632/vs2vjzkw5h.1) de Toufique Ahmed, publié sur Mendeley Data en 2025 sous licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [L’article associé](https://doi.org/10.1016/j.dib.2025.111873) décrit les relevés de production. Les dates du classeur d’origine indiquent 2022, tandis que la description du dépôt mentionne 2023. Nous suivons l’ordre des jours et des mois du classeur.

| Échantillon | Observations | Utilisation |
|---|---:|---|
| Juin | 4 401 | Ajuster les encodeurs et les classifieurs propres à chaque dossier |
| Juillet | 3 868 | Estimer la distribution conjointe et choisir les stratégies |
| Août | 4 300 | Évaluer les stratégies retenues sans les réajuster |
| Nouveaux lots d’août | 1 168 | Évaluer le transfert sur les observations dont le code de lot est renseigné et dont aucun identifiant séparé par une virgule n’apparaît en juin ou en juillet |

Ces trois mois regroupent 12 569 observations. La dernière ligne est un sous-ensemble des données d’août. La cible est le grammage consigné, en grammes par mètre carré (GSM), réparti en trois classes, jusqu’à 140 inclus, au-delà de 140 jusqu’à 200 inclus et au-delà de 200. L’évaluation mesure la capacité à retrouver cette spécification. Les règles d’accès, les prix et le budget sont des hypothèses expérimentales. L’étude ne mesure ni les économies de matière ni les gains de performance des opérateurs.

| Responsable | Dossier | Champs utilisés |
|---|---|---|
| Agent A | Machine | Marque, diamètre et jauge |
| Agent A | Structure | Structure du tricot |
| Agent B | Fil | Titre et composition du fil |
| Agent B | Maille | Réglage de maille |

[L’ontologie JSON-LD](study/ontology.jsonld) relie les dossiers aux champs et aux autorisations. Dans la procédure à ordre imposé, il faut consulter la structure avant le fil. Chaque dossier peut être ouvert une seule fois au prix de 0,25 crédit. Chaque parcours de décision doit respecter le plafond budgétaire. La comparaison principale fixe ce plafond à 1 et utilise **J = taux d’erreur de classification + 0,10 × dépense moyenne**.

Chaque dossier fournit la classe de grammage prédite par son classifieur. Les quatre prédictions à trois valeurs donnent 81 combinaisons possibles. La distribution de planification associe 99 % de la distribution empirique de juillet et 1 % d’une loi uniforme sur les 243 combinaisons de prédictions et de classes réelles. [L’algorithme d’apprentissage de l’équipe](study/team.py) effectue 64 passages, la priorité alternant entre les deux agents. Une mise à jour coordonnée compare toutes les consultations autorisées et l’arrêt en supposant que l’équipe appliquera ensuite la stratégie apprise.

## Interpréter les résultats

### Que change la restriction d’accès ?

| Évaluation sur les observations d’août | Ordre libre | Structure avant fil |
|---|---:|---:|
| Première demande de l’équipe après correction | Fil | Structure |
| Erreurs de l’équipe après correction | 403 | 403 |
| Dépense moyenne | 0,44959 | 0,54087 |
| Erreurs de la stratégie gloutonne | 532 | 1 029 |
| Décisions correctes perdues par rapport à la stratégie gloutonne | 40 | 209 |
| Borne supérieure du nombre de pertes après audit d’un quart des désaccords | 50 | 256 |

[Comparaison des procédures](study/results/ontology_comparison.csv) · [Décompte croisé des décisions correctes](study/results/overlap.csv) · [Les 12 règles d’accès avec deux budgets](study/results/ontology_edges.csv)

Les deux stratégies corrigées donnent les mêmes prédictions pour les 81 combinaisons. Celle qui respecte l’ordre imposé ouvre un dossier supplémentaire pour 1 570 observations d’août. Parmi ses 403 erreurs, les deux stratégies gloutonnes prédisent juste dans 28 cas, seule la stratégie initiale dans 12 cas et seule la stratégie recalculée dans 181 cas. Toutes deux se trompent dans les 182 autres cas. La différence de 206 entre les bornes supérieures se décompose en 169 décisions correctes perdues supplémentaires et une augmentation de 37 de l’écart entre le nombre observé et la borne de l’audit.

Sans consultation préalable obligatoire, l’équipe initiale commet 430 erreurs. La mise à jour coordonnée atteint en août la même valeur de l’objectif que l’agent unique et la programmation dynamique. Un [classifieur fixe](study/results/knit_fixed.csv) exploitant simultanément les champs bruts de structure et de fil commet 376 erreurs pour une dépense de 0,50. Cette comparaison modifie à la fois la représentation des données et la règle d’acquisition.

### Comment les stratégies se transfèrent-elles ?

Pour chaque référence, une nouvelle erreur correspond à un cas où la référence prédit juste et où la stratégie candidate se trompe. On divise le nombre de ces cas par le nombre total d’observations. **H** désigne le plus élevé des trois taux. Les trois procédures de référence consultent la structure avant le fil.

- **G1** recalcule les choix gloutons en respectant l’ordre imposé.
- **L0** paie la consultation préalable et conserve les décisions de la procédure initiale.
- **P0** achète les mêmes dossiers que L0 et utilise tous les résultats acquis pour prédire.

| Stratégie ajustée en juillet | H en août | J en août | H des nouveaux lots | J des nouveaux lots |
|---|---:|---:|---:|---:|
| Perte estimée minimale | 4,860 % | 0,14781 | 8,219 % | 0,17038 |
| Distribution conjointe estimée | 3,306 % | 0,18041 | 6,358 % | 0,20653 |
| TV conjointe de rayon 0,05 | 3,903 % | 0,18398 | 6,028 % | 0,20285 |
| Probabilités exactes par dossier | 5,543 % | 0,18854 | 6,315 % | 0,20247 |
| Six distributions par paire exactes | 3,193 % | 0,16252 | 3,986 % | 0,15681 |
| Six paires et TV a priori de rayon 0,05 | 2,899 % | 0,15557 | 4,885 % | 0,16795 |

[Résultats d’optimisation](study/results/dro_training.csv) · [Toutes les stratégies figées](study/results/dro_replay.csv) · [Courbes de sensibilité](study/results/dro_frontier.csv) · [Changements de distribution](study/results/dro_coverage.csv)

La première règle minimise J sur le modèle ajusté. Les cinq autres minimisent d’abord le pire taux de nouvelles erreurs sur les distributions spécifiées, puis minimisent J sur le modèle ajusté sous cette contrainte. Les taux tiennent compte de la probabilité de chaque choix aléatoire de la stratégie. Les probabilités individuelles ou par paire sont conditionnelles à la classe de grammage réelle. TV désigne la distance de variation totale. La TV conjointe fait varier toute la distribution. La TV a priori fait varier les fréquences des classes de grammage.

Le minimum de H sur le modèle de juillet vaut 2,3865 % si l’on connaît la distribution conjointe, 6,0620 % avec les probabilités individuelles exactes et 3,0512 % avec les probabilités par paire exactes. Ces valeurs décrivent les limites à la conception. Le tableau présente les performances après transfert. Aucune des deux distributions d’évaluation d’août n’appartient à l’un des 21 ensembles d’incertitude testés. Ces analyses de sensibilité n’offrent aucune garantie pour la production future.

### Comment fonctionne l’examen ?

L’interface utilise des bornes hypergéométriques sur un échantillon de taille fixée parmi les désaccords. L’exemple exige que la borne supérieure de la différence de perte incluant le coût soit strictement négative et que le taux de nouvelles erreurs ne dépasse pas 2 %, soit au plus 86 cas en août. L’admissibilité à l’examen et l’approbation par l’utilisateur sont deux décisions distinctes.

Un [second audit](study/audit_joint.py) calcule les probabilités de queue exactes en population finie pour le nombre de décisions correctes perdues et pour la différence signée entre pertes et erreurs corrigées. Les [plans à taille fixe](study/results/audit_joint_fixed.csv) utilisent un seuil de 0,05. Le [plan séquentiel](study/results/audit_joint_schedule.csv) ordonne les désaccords au hasard une seule fois et autorise une conclusion favorable à 10 %, 25 % et 50 % de l’effectif, au seuil de 1/60 à chaque étape. Si le résultat reste indéterminé, tous les désaccords sont examinés. Le calendrier doit être fixé à l’avance. Les conclusions portent sur un journal fixe et ne justifient pas de tirer de nouveaux échantillons jusqu’à obtenir un résultat favorable.

## Reproduire l’étude

Exécutez les commandes suivantes à la racine d’une copie décompressée du dépôt avec accès en écriture. Les essais ont été réalisés avec Python 3.12 et Node.js 24. Utilisez Python en mode normal pour conserver les contrôles `assert`.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-team.js
node test-ontology.js
node test-reference.js
node test-transfer.js
```

La commande Python par défaut vérifie les arbres de décision enregistrés, l’ontologie, les contraintes budgétaires, quatre certificats en arithmétique rationnelle et les résultats des simulations sur les données historiques. Elle recalcule aussi les tableaux d’audit sur le journal fini. Les scripts Node contrôlent les données et les commandes de l’interface. Ces vérifications fonctionnent avec les résultats agrégés publiés. Deux contrôles ne nécessitent que la bibliothèque standard de Python, `python study/check_frontier.py` et `python study/check_transfer.py`.

| Commande | Calculs effectués |
|---|---|
| `python reproduce.py --transfer` | Résoudre à nouveau les problèmes de transfert à partir des [effectifs agrégés des combinaisons](study/results/frontier_inputs.json), rejouer 130 règles sur quatre tableaux, redessiner la figure et régénérer les données de l’interface. |
| `python reproduce.py --workbook /path/to/production.xlsx` | Vérifier le classeur brut, créer l’extrait local, réentraîner les classifieurs et les stratégies, relancer l’optimisation et les audits, régénérer toutes les figures et les données de l’interface. |
| `python reproduce.py --refit` | Refaire le calcul complet à partir de l’extrait local créé avec `--workbook`. |
| `python reproduce.py --controls` | Recalculer les comparaisons à conditions égales et les vérifier à partir de l’extrait local déjà préparé. |
| `python build-transfer.py` | Actualiser uniquement les six stratégies affichées à partir du fichier CSV des résultats. |

Pour un réentraînement complet, téléchargez le **classeur Excel d’origine à 21 colonnes** sur [Mendeley Data](https://doi.org/10.17632/vs2vjzkw5h.1). Le fichier CSV traité a une structure différente. [Le convertisseur](study/knit_source.py) vérifie l’empreinte SHA-256, normalise le texte et identifie les nouveaux lots avant de supprimer les codes de lot complets. L’extrait produit et les traces individuelles restent sur la machine locale. Le dépôt public fournit les résultats agrégés, les règles de décision et des parcours simulés dans les stratégies ajustées.

Définissez `WORKERS=1` avant un réentraînement complet pour limiter l’entraînement parallèle des classifieurs. En cas d’égalité, les solveurs numériques peuvent retenir des stratégies différentes. Les [règles enregistrées](study/results/dro_rules.json) précisent les décisions rapportées. L’[analyse des solutions presque équivalentes](study/results/dro_ties.csv) évalue les autres stratégies proches de l’optimum sur les deux échantillons d’août. Les figures générées restent dans le répertoire local `paper/`.

---

Kim Duc Tran & Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille · International Chair in Data Science and Explainable Artificial Intelligence, Dong A University · [TEX-KNOW sur GitHub](https://github.com/kimphuctran/TEX-KNOW)
