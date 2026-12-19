"""Analyse comparative du passage à l'échelle
à partir des deux datasets originaux.

Ce script ne relance aucun algorithme.
Il exploite les résultats déjà enregistrés dans les fichiers CSV.

Dataset 1 : 450 sommets, 17827 arêtes, optimum = 420
Dataset 2 : 47 sommets, 236 arêtes, optimum = 24

Sorties :
- results/tables/scalability_results.csv
- results/tables/scalability_summary.csv
- results/figures/scalability_time_by_dataset.png
- results/figures/scalability_gap_by_dataset.png
"""

from pathlib import Path
import sys

import pandas as pd

# ============================================================
# 1. Configuration du projet
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import TABLES_DIR, FIGURES_DIR
from src.visualization import visualize_scalability


# ============================================================
# 2. Informations des deux datasets originaux
# ============================================================

DATASETS = {
    "Dataset 1": {
        "file": TABLES_DIR / "experiments_results.csv",
        "summary_file": TABLES_DIR / "evaluation_summary.csv",
        "vertices": 450,
        "edges": 17827,
        "optimal": 420,
    },

    "Dataset 2": {
        "file": TABLES_DIR / "dataset2_experiments_results.csv",
        "summary_file": TABLES_DIR / "dataset2_evaluation_summary.csv",
        "vertices": 47,
        "edges": 236,
        "optimal": 24,
    },
}


# ============================================================
# 3. Lecture et vérification des résultats
# ============================================================

print("=" * 60)
print("ANALYSE DU PASSAGE À L'ÉCHELLE")
print("=" * 60)

all_results = []

for dataset_name, config in DATASETS.items():

    print(f"\nChargement : {dataset_name}")

    file_path = config["file"]

    if not file_path.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {file_path}"
        )

    df = pd.read_csv(file_path)

    required_columns = [
        "Algorithm",
        "Run",
        "Solution_Size",
        "Execution_Time",
        "Is_Valid",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Colonnes manquantes dans {file_path.name} : "
            f"{missing_columns}"
        )

    # Conversion de la validité en booléen
    df["Is_Valid"] = (
        df["Is_Valid"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1"])
    )

    # Garder uniquement les solutions valides
    df = df[df["Is_Valid"]].copy()

    if df.empty:
        raise ValueError(
            f"Aucun résultat valide pour {dataset_name}"
        )

    # Informations du dataset
    df["Dataset"] = dataset_name
    df["Vertices"] = config["vertices"]
    df["Edges"] = config["edges"]

    # Référence optimale confirmée par OR-Tools
    df["Optimal_Reference"] = config["optimal"]

    # Calcul de l'écart à l'optimum
    df["Gap"] = (
        df["Solution_Size"] - df["Optimal_Reference"]
    )

    df["Gap_Percentage"] = (
        df["Gap"] / df["Optimal_Reference"] * 100
    )

    all_results.append(df)

    print("Nombre de sommets :", config["vertices"])
    print("Nombre d'arêtes :", config["edges"])
    print("Solution optimale :", config["optimal"])
    print("Nombre de résultats valides :", len(df))


# ============================================================
# 4. Regroupement des résultats
# ============================================================

results = pd.concat(
    all_results,
    ignore_index=True
)

summary = results.groupby(
    ["Dataset", "Vertices", "Algorithm"],
    as_index=False
).agg(
    Edges=("Edges", "first"),
    Number_of_Runs=("Solution_Size", "count"),
    Best_Solution=("Solution_Size", "min"),
    Average_Solution=("Solution_Size", "mean"),
    Worst_Solution=("Solution_Size", "max"),
    Std_Solution=("Solution_Size", "std"),
    Average_Execution_Time=("Execution_Time", "mean"),
    Best_Execution_Time=("Execution_Time", "min"),
    Optimal_Reference=("Optimal_Reference", "first"),
)

# Écart calculé à partir de la meilleure solution
summary["Gap"] = (
    summary["Best_Solution"] - summary["Optimal_Reference"]
)

summary["Gap_Percentage"] = (
    summary["Gap"] / summary["Optimal_Reference"] * 100
)

# Remplacer les écarts-types manquants par zéro
summary["Std_Solution"] = (
    summary["Std_Solution"].fillna(0)
)


# ============================================================
# 5. Enregistrement des fichiers CSV
# ============================================================

TABLES_DIR.mkdir(
    parents=True,
    exist_ok=True
)

FIGURES_DIR.mkdir(
    parents=True,
    exist_ok=True
)

results.to_csv(
    TABLES_DIR / "scalability_results.csv",
    index=False,
    encoding="utf-8-sig"
)

summary.to_csv(
    TABLES_DIR / "scalability_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichiers CSV enregistrés avec succès.")


# ============================================================
# 6. Génération des graphiques comparatifs
# ============================================================

summary_paths = {
    dataset_name: (
        config["summary_file"],
        config["vertices"]
    )
    for dataset_name, config in DATASETS.items()
}

for dataset_name, config in DATASETS.items():

    if not config["summary_file"].exists():
        raise FileNotFoundError(
            f"Fichier de synthèse introuvable : "
            f"{config['summary_file']}"
        )

visualize_scalability(
    summary_paths,
    FIGURES_DIR
)


# ============================================================
# 7. Affichage du résumé final
# ============================================================

print("\n" + "=" * 60)
print("RÉSUMÉ DE L'ANALYSE")
print("=" * 60)

print(
    summary[
        [
            "Dataset",
            "Algorithm",
            "Best_Solution",
            "Average_Execution_Time",
            "Gap_Percentage",
        ]
    ].to_string(index=False)
)

print("\n" + "=" * 60)
print("ANALYSE TERMINÉE AVEC SUCCÈS")
print("=" * 60)

print("\nFichiers générés :")
print(TABLES_DIR / "scalability_results.csv")
print(TABLES_DIR / "scalability_summary.csv")
print(FIGURES_DIR / "scalability_time_by_dataset.png")
print(FIGURES_DIR / "scalability_gap_by_dataset.png")