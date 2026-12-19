# Minimum Vertex Cover — comparaison d'algorithmes

Projet de comparaison de plusieurs méthodes pour le problème du **Minimum Vertex Cover (MVC)** :
algorithme glouton, approximation à facteur 2, deux algorithmes génétiques (PyGAD et DEAP),
recuit simulé, recherche tabou, optimisation par essaim particulaire (PSO) et solveur exact
CP-SAT (Google OR-Tools), avec un dashboard Shiny (R) pour visualiser les résultats.

## Datasets

| Dataset | Fichier | Sommets | Arêtes | Densité | Optimum |
|---|---|---|---|---|---|
| Dataset 1 | `data/raw/dataset1.mis` | 450 | 17 827 | 17,65 % | 420 |
| Dataset 2 | `data/raw/dataset2.dim` (myciel5) | 47 | 236 | 21,83 % | 24 |

Les optimums sont définis dans `src/config.py` (un seul endroit à modifier).

## Structure

```
app.R                       dashboard Shiny
main.py                     exécution complète sur un dataset + évaluation + graphiques
experiments/run_experiments.py   lance tous les algorithmes (--dataset dataset1|dataset2)
experiments/run_scalability.py   passage à l'échelle sur graphes de tailles croissantes
generate_visualizations.py  régénère tous les graphiques à partir des CSV
restore_results.py          régénère les evaluation_summary*.csv à partir des experiments_results*.csv
src/                        algorithmes, chargement du graphe, évaluation, visualisation, config
results/tables, results/figures, results/archive
```

## Installation

```
pip install -r requirements.txt
```

Pour le dashboard (R) : packages `shiny`, `ggplot2`, `DT`, `dplyr`, `plotly`, `reticulate`
(reticulate doit utiliser le Python où `networkx` est installé).

## Utilisation

```
python experiments/run_experiments.py --dataset dataset1
python experiments/run_experiments.py --dataset dataset2
python experiments/run_scalability.py          # courbes temps = f(taille)
python generate_visualizations.py              # graphiques
Rscript -e "shiny::runApp()"                   # dashboard (depuis la racine du projet)
```

## Choix méthodologiques

- **Reproductibilité et variabilité** : chaque exécution d'un algorithme stochastique utilise
  une graine différente (graine = numéro de l'exécution, 1 à 5). Les 5 exécutions sont donc
  indépendantes, mais le résultat global est reproductible.
- **Écart à l'optimum** : `(meilleure solution − optimum) / optimum × 100`.
- **OR-Tools (CP-SAT)** utilise 8 workers en parallèle (`num_workers` dans
  `src/ortools_solver.py`), alors que les autres algorithmes tournent sur un seul thread :
  à mentionner dans l'interprétation des temps.
- **Graphiques** : les tailles de solution sont affichées en points avec axe zoomé (ou
  relativement à l'optimum quand on compare deux datasets), car des barres commençant à 0
  rendent les écarts invisibles (420 vs 444) et empêchent de comparer 420 et 24 sur un même axe.
  Les temps sont en échelle logarithmique.
- **PSO** : sur le dataset 1 il ne dépasse pas la solution gloutonne qui sert à l'initialiser
  (431) ; le mécanisme binaire (sigmoïde de la vitesse + réparation) perturbe beaucoup les
  particules.
