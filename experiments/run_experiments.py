import sys
import time
import argparse
from pathlib import Path

import pandas as pd

# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    DATASETS, STOCHASTIC_RUNS,
    NAME_GREEDY, NAME_APPROX, NAME_PYGAD, NAME_DEAP,
    NAME_SA, NAME_TABU, NAME_PSO, NAME_ORTOOLS,
)
from src.graph_loader import load_graph
from src.evaluation import evaluate_results, save_evaluation_results

from src.greedy import greedy_vertex_cover
from src.approximation import approximation_vertex_cover
from src.pygad_solver import genetic_algorithm_pygad
from src.deap_solver import genetic_algorithm_deap
from src.simulated_annealing import simulated_annealing_vertex_cover
from src.tabu_search import tabu_search_vertex_cover
from src.pso_solver import particle_swarm_vertex_cover
from src.ortools_solver import solve_vertex_cover_ortools


parser = argparse.ArgumentParser()
parser.add_argument("--dataset", choices=list(DATASETS), required=True)
args = parser.parse_args()

config = DATASETS[args.dataset]
G = load_graph(config["file"])

print("Dataset loaded successfully.")
print("Dataset:", args.dataset)
print("Number of vertices:", G.number_of_nodes())
print("Number of edges:", G.number_of_edges())

# (nom, fonction, nombre d'exécutions, stochastique ?)
algorithms = [
    (NAME_GREEDY, greedy_vertex_cover, 1, False),
    (NAME_APPROX, approximation_vertex_cover, 1, False),
    (NAME_PYGAD, genetic_algorithm_pygad, STOCHASTIC_RUNS, True),
    (NAME_DEAP, genetic_algorithm_deap, STOCHASTIC_RUNS, True),
    (NAME_SA, simulated_annealing_vertex_cover, STOCHASTIC_RUNS, True),
    (NAME_TABU, tabu_search_vertex_cover, STOCHASTIC_RUNS, True),
    (NAME_PSO, particle_swarm_vertex_cover, STOCHASTIC_RUNS, True),
]

results = []

for name, function, runs, stochastic in algorithms:
    print()
    print("Running:", name)

    for run in range(1, runs + 1):
        start = time.perf_counter()
        # Une graine différente par exécution -> 5 exécutions réellement indépendantes,
        # mais reproductibles (graine = numéro de l'exécution).
        output = function(G, seed=run) if stochastic else function(G)
        elapsed = time.perf_counter() - start

        solution = output[0] if isinstance(output, tuple) else output
        is_valid = all(u in solution or v in solution for u, v in G.edges())

        results.append({
            "Algorithm": name,
            "Run": run,
            "Solution_Size": len(solution),
            "Execution_Time": elapsed,
            "Is_Valid": is_valid,
            "Status": "Completed",
            "Best_Objective_Bound": None,
        })
        print(f"Run {run}: Size = {len(solution)}, "
              f"Time = {elapsed:.4f}s, Valid = {is_valid}")

# OR-Tools (solveur exact)
print()
print("Running:", NAME_ORTOOLS)

start = time.perf_counter()
sol, status, bound = solve_vertex_cover_ortools(G, time_limit=60)
elapsed = time.perf_counter() - start

if sol is not None:
    is_valid = all(u in sol or v in sol for u, v in G.edges())
    size = len(sol)
else:
    is_valid, size = False, None

results.append({
    "Algorithm": NAME_ORTOOLS,
    "Run": 1,
    "Solution_Size": size,
    "Execution_Time": elapsed,
    "Is_Valid": is_valid,
    "Status": status,
    "Best_Objective_Bound": bound,
})

results_df = pd.DataFrame(results)
config["experiments"].parent.mkdir(parents=True, exist_ok=True)
results_df.to_csv(config["experiments"], index=False)

# Le résumé d'évaluation est régénéré automatiquement (plus de désynchronisation CSV)
summary = evaluate_results(config["experiments"], config["optimal"])
save_evaluation_results(summary, config["summary"])

print()
print("EXPERIMENTS SUMMARY")
print("---------------------------------")
print(results_df.to_string(index=False))
print()
print("Results saved to:", config["experiments"])
