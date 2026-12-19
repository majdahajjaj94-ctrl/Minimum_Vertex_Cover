import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATASETS, FIGURES_DIR
from src.visualization import visualize_results, visualize_scalability

# Un jeu de graphiques par dataset (optimum et préfixe viennent de config.py)
for key, cfg in DATASETS.items():
    visualize_results(
        cfg["experiments"],
        cfg["summary"],
        FIGURES_DIR,
        optimal=cfg["optimal"],
        prefix=cfg["figures_prefix"],
        dataset_label=cfg["label"],
    )

# Comparaison entre les deux datasets
visualize_scalability(
    {
        "Dataset 1": (DATASETS["dataset1"]["summary"], 450),
        "Dataset 2": (DATASETS["dataset2"]["summary"], 47),
    },
    FIGURES_DIR,
)
