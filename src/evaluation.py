import pandas as pd
from pathlib import Path


def evaluate_results(results_path, optimal_solution):

    # Load experimental results
    df = pd.read_csv(results_path)

    # Keep only valid solutions (robuste : booléen ou texte "True")
    valid_df = df[df["Is_Valid"].astype(str) == "True"].copy()

    # Calculate statistics for each algorithm
    summary = valid_df.groupby("Algorithm").agg(
        Number_of_Runs=("Run", "count"),
        Best_Solution=("Solution_Size", "min"),
        Average_Solution=("Solution_Size", "mean"),
        Worst_Solution=("Solution_Size", "max"),
        Std_Solution=("Solution_Size", "std"),
        Average_Execution_Time=("Execution_Time", "mean"),
        Best_Execution_Time=("Execution_Time", "min")
    ).reset_index()

    # Un seul run -> écart-type indéfini : on met 0
    summary["Std_Solution"] = summary["Std_Solution"].fillna(0)

    # Calculate the gap from the optimal solution
    summary["Gap"] = (
        summary["Best_Solution"] - optimal_solution
    )

    summary["Gap_Percentage"] = (
        summary["Gap"] / optimal_solution
    ) * 100

    # Sort by best solution size
    summary = summary.sort_values(
        by=["Best_Solution", "Average_Execution_Time"]
    )

    return summary


def save_evaluation_results(summary, output_path):

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    summary.to_csv(output_path, index=False)

    print("Evaluation results saved to:", output_path)


def display_evaluation_results(summary):

    print()
    print("EVALUATION AND COMPARISON")
    print("---------------------------------")

    print(summary.round(3).to_string(index=False))