"""Régénère les fichiers evaluation_summary*.csv à partir des fichiers
experiments_results*.csv existants (sans relancer les algorithmes).

Utile si un résumé est supprimé ou désynchronisé :  python restore_results.py
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATASETS
from src.evaluation import (
    evaluate_results,
    save_evaluation_results,
    display_evaluation_results,
)

for key, cfg in DATASETS.items():
    print()
    print("=====", cfg["label"], "=====")

    if not cfg["experiments"].exists():
        print("Fichier introuvable :", cfg["experiments"])
        continue

    summary = evaluate_results(cfg["experiments"], cfg["optimal"])
    save_evaluation_results(summary, cfg["summary"])
    display_evaluation_results(summary)
