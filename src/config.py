"""Configuration centrale du projet (datasets, optimums, noms des algorithmes)."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASETS = {
    "dataset1": {
        "file": PROJECT_ROOT / "data" / "raw" / "dataset1.mis",
        "label": "Dataset 1",
        "optimal": 420,
        "experiments": PROJECT_ROOT / "results" / "tables" / "experiments_results.csv",
        "summary": PROJECT_ROOT / "results" / "tables" / "evaluation_summary.csv",
        "figures_prefix": "",
    },
    "dataset2": {
        "file": PROJECT_ROOT / "data" / "raw" / "dataset2.dim",
        "label": "Dataset 2",
        "optimal": 24,
        "experiments": PROJECT_ROOT / "results" / "tables" / "dataset2_experiments_results.csv",
        "summary": PROJECT_ROOT / "results" / "tables" / "dataset2_evaluation_summary.csv",
        "figures_prefix": "dataset2_",
    },
}

FIGURES_DIR = PROJECT_ROOT / "results" / "figures"
TABLES_DIR = PROJECT_ROOT / "results" / "tables"

# Noms d'affichage (identiques dans les CSV, les graphiques et le dashboard)
NAME_GREEDY = "Algorithme glouton"
NAME_APPROX = "Approximation à facteur 2"
NAME_PYGAD = "Algorithme génétique (PyGAD)"
NAME_DEAP = "Algorithme génétique (DEAP)"
NAME_SA = "Recuit simulé"
NAME_TABU = "Recherche tabou"
NAME_PSO = "Optimisation par essaim particulaire"
NAME_ORTOOLS = "Solveur exact CP-SAT (OR-Tools)"

# Nombre d'exécutions par algorithme stochastique
STOCHASTIC_RUNS = 5
