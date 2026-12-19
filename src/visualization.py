import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path


def _annotate(ax, fmt="{:.0f}"):
    for container in ax.containers:
        try:
            ax.bar_label(container, fmt=fmt, padding=2, fontsize=8)
        except Exception:
            pass


def _zoom_limits(values, optimal, margin=0.35):
    """Bornes de l'axe Y : on zoome sur la zone utile (les points ne sont pas des barres,
    donc un axe qui ne commence pas à 0 n'est pas trompeur)."""
    low = min(min(values), optimal)
    high = max(values)
    span = max(high - low, 1)
    return low - span * margin, high + span * margin


def visualize_results(results_path, summary_path, output_dir,
                      optimal=420, prefix="", dataset_label=""):
    """Génère les 5 graphiques d'un dataset.

    optimal       : valeur optimale du dataset (plus de 420 codé en dur)
    prefix        : préfixe des fichiers ("" pour dataset 1, "dataset2_" pour dataset 2)
    dataset_label : texte ajouté aux titres
    """

    results_path = Path(results_path)
    summary_path = Path(summary_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results_df = pd.read_csv(results_path)
    summary_df = pd.read_csv(summary_path).copy()

    valid_results = results_df[results_df["Is_Valid"].astype(str) == "True"].copy()

    suffix = f" - {dataset_label}" if dataset_label else ""
    order = summary_df.sort_values(
        ["Best_Solution", "Average_Execution_Time"]
    )["Algorithm"].tolist()

    sns.set_theme(style="whitegrid")

    # 1. Meilleure solution (points + axe zoomé, optimum en pointillés)
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.pointplot(data=summary_df, x="Algorithm", y="Best_Solution", order=order,
                  linestyle="none", markers="o", color="#7C3AED", ax=ax)
    ax.axhline(optimal, linestyle="--", color="#F59E0B",
               label=f"Solution optimale ({optimal})")
    for i, algo in enumerate(order):
        value = summary_df.loc[summary_df.Algorithm == algo, "Best_Solution"].iloc[0]
        ax.annotate(f"{value:.0f}", (i, value), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=9)
    ax.set_ylim(*_zoom_limits(summary_df["Best_Solution"], optimal))
    ax.set_title("Meilleure solution trouvée" + suffix)
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Taille de la solution (axe zoomé)")
    plt.xticks(rotation=35, ha="right")
    ax.legend()
    plt.tight_layout()
    plt.savefig(output_dir / f"{prefix}best_solution.png", dpi=150)
    plt.close()

    # 2. Temps d'exécution moyen (échelle log : écarts de plusieurs ordres de grandeur)
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.barplot(data=summary_df, x="Algorithm", y="Average_Execution_Time",
                order=order, color="#7C3AED", ax=ax)
    ax.set_yscale("log")
    _annotate(ax, "{:.3g}")
    ax.set_title("Temps d'exécution moyen (échelle logarithmique)" + suffix)
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Temps (secondes, échelle log)")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / f"{prefix}average_execution_time.png", dpi=150)
    plt.close()

    # 3. Meilleure / moyenne / pire solution (points, axe zoomé)
    comparison_df = summary_df.melt(
        id_vars="Algorithm",
        value_vars=["Best_Solution", "Average_Solution", "Worst_Solution"],
        var_name="Metric", value_name="Solution_Size")
    comparison_df["Metric"] = comparison_df["Metric"].map({
        "Best_Solution": "Meilleure",
        "Average_Solution": "Moyenne",
        "Worst_Solution": "Pire",
    })

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.pointplot(data=comparison_df, x="Algorithm", y="Solution_Size", hue="Metric",
                  order=order, linestyle="none", dodge=0.4,
                  palette={"Meilleure": "#10B981", "Moyenne": "#7C3AED", "Pire": "#EC4899"},
                  ax=ax)
    ax.axhline(optimal, linestyle="--", color="#F59E0B", label="Optimum")
    ax.set_ylim(*_zoom_limits(comparison_df["Solution_Size"], optimal))
    ax.set_title("Meilleure, moyenne et pire solution" + suffix)
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Taille de la solution (axe zoomé)")
    plt.xticks(rotation=35, ha="right")
    ax.legend(title="")
    plt.tight_layout()
    plt.savefig(output_dir / f"{prefix}solution_comparison.png", dpi=150)
    plt.close()

    # 4. Écart à l'optimum (barres : l'axe commence bien à 0)
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.barplot(data=summary_df, x="Algorithm", y="Gap_Percentage",
                order=order, color="#EC4899", ax=ax)
    _annotate(ax, "{:.2f}%")
    ax.set_title("Écart à la solution optimale" + suffix)
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Écart (%)")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / f"{prefix}optimality_gap.png", dpi=150)
    plt.close()

    # 5. Stabilité : distribution de l'écart à l'optimum sur les exécutions
    valid_results["Gap_Percentage"] = (
        (valid_results["Solution_Size"] - optimal) / optimal * 100
    )
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.boxplot(data=valid_results, x="Algorithm", y="Gap_Percentage",
                order=order, color="#C4B5FD", ax=ax)
    sns.stripplot(data=valid_results, x="Algorithm", y="Gap_Percentage",
                  order=order, color="#4C1D95", size=4, ax=ax)
    ax.set_title("Stabilité : écart à l'optimum selon les exécutions" + suffix)
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Écart à l'optimum (%)")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / f"{prefix}stability.png", dpi=150)
    plt.close()

    print("Graphiques générés pour", dataset_label or "le dataset", "->", output_dir)


def visualize_scalability(summary_paths, output_dir):
    """Comparaison inter-datasets (Dataset 1 vs Dataset 2).

    summary_paths : dict {"Dataset 1": (chemin_summary, n_sommets), ...}
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    frames = []
    for label, (path, vertices) in summary_paths.items():
        df = pd.read_csv(path)
        df["Dataset"] = f"{label} ({vertices} sommets)"
        frames.append(df)
    all_df = pd.concat(frames, ignore_index=True)

    sns.set_theme(style="whitegrid")
    palette = ["#7C3AED", "#EC4899"]

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.barplot(data=all_df, x="Algorithm", y="Average_Execution_Time",
                hue="Dataset", palette=palette, ax=ax)
    ax.set_yscale("log")
    ax.set_title("Temps moyen selon la taille du graphe (échelle logarithmique)")
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Temps (secondes, échelle log)")
    plt.xticks(rotation=35, ha="right")
    ax.legend(title="", loc="upper left", bbox_to_anchor=(1.01, 1))
    plt.tight_layout()
    plt.savefig(output_dir / "scalability_time_by_dataset.png", dpi=150)
    plt.close()

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.barplot(data=all_df, x="Algorithm", y="Gap_Percentage",
                hue="Dataset", palette=palette, ax=ax)
    ax.set_title("Écart à l'optimum selon la taille du graphe")
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Écart (%)")
    plt.xticks(rotation=35, ha="right")
    ax.legend(title="", loc="upper left", bbox_to_anchor=(1.01, 1))
    plt.tight_layout()
    plt.savefig(output_dir / "scalability_gap_by_dataset.png", dpi=150)
    plt.close()

    print("Graphiques de passage à l'échelle générés ->", output_dir)



def visualize_scalability(summary_paths, output_dir):
    """Compare les performances sur les deux datasets originaux."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    frames = []

    for label, (path, vertices) in summary_paths.items():
        df = pd.read_csv(path)
        df["Dataset"] = f"{label} ({vertices} sommets)"
        frames.append(df)

    all_df = pd.concat(frames, ignore_index=True)

    sns.set_theme(style="whitegrid")

    # 1. Comparaison du temps moyen
    fig, ax = plt.subplots(figsize=(12, 6))

    sns.barplot(
        data=all_df,
        x="Algorithm",
        y="Average_Execution_Time",
        hue="Dataset",
        ax=ax
    )

    ax.set_yscale("log")
    ax.set_title("Temps moyen selon le dataset")
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Temps (secondes, échelle logarithmique)")

    plt.xticks(rotation=35, ha="right")
    ax.legend(title="Dataset")
    plt.tight_layout()

    plt.savefig(
        output_dir / "scalability_time_by_dataset.png",
        dpi=150
    )
    plt.close()

    # 2. Comparaison de l'écart à l'optimum
    fig, ax = plt.subplots(figsize=(12, 6))

    sns.barplot(
        data=all_df,
        x="Algorithm",
        y="Gap_Percentage",
        hue="Dataset",
        ax=ax
    )

    ax.set_title("Écart à la solution optimale selon le dataset")
    ax.set_xlabel("Algorithme")
    ax.set_ylabel("Écart à l'optimum (%)")

    plt.xticks(rotation=35, ha="right")
    ax.legend(title="Dataset")
    plt.tight_layout()

    plt.savefig(
        output_dir / "scalability_gap_by_dataset.png",
        dpi=150
    )
    plt.close()

    print("Graphiques comparatifs générés ->", output_dir)