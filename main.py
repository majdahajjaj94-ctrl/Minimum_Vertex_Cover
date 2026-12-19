from src.graph_loader import load_graph
from src.graph_analysis import analyze_graph, calculate_graph_statistics

# CHOIX DU DATASET
dataset_path = "data/raw/dataset2.dim"

# CHARGEMENT DU GRAPHE
G = load_graph(dataset_path)

print("GRAPH INFORMATION")
print("--------------------------")
print("Number of vertices:", G.number_of_nodes())
print("Number of edges:", G.number_of_edges())
print("Is directed:", G.is_directed())

print()

analysis_results = analyze_graph(G)
calculate_graph_statistics(G)




import time
from src.greedy import greedy_vertex_cover
print()
print("GREEDY ALGORITHM")
print("---------------------------------")
start_time = time.perf_counter()
greedy_solution = greedy_vertex_cover(G)
end_time = time.perf_counter()
execution_time = end_time - start_time
print("Vertex Cover size:", len(greedy_solution))
print("Execution time:", round(execution_time, 6), "seconds")
is_valid = all(
    u in greedy_solution or v in greedy_solution
    for u, v in G.edges()
)
print("Is valid Vertex Cover:", is_valid)

from src.approximation import approximation_vertex_cover
print()
print("2-APPROXIMATION ALGORITHM")
print("---------------------------------")
start_time = time.perf_counter()
approximation_solution = approximation_vertex_cover(G)
end_time = time.perf_counter()
execution_time = end_time - start_time
print("Vertex Cover size:", len(approximation_solution))
print("Execution time:", round(execution_time, 6), "seconds")
is_valid = all(
    u in approximation_solution or v in approximation_solution
    for u, v in G.edges()
)
print("Is valid Vertex Cover:", is_valid)






from src.pygad_solver import genetic_algorithm_pygad
print()
print("GENETIC ALGORITHM - PyGAD")
print("---------------------------------")

start_time = time.perf_counter()

pygad_solution, pygad_fitness, pygad_generations = (
    genetic_algorithm_pygad(G)
)

end_time = time.perf_counter()

execution_time = end_time - start_time

is_valid = all(
    u in pygad_solution or v in pygad_solution
    for u, v in G.edges()
)

print("Vertex Cover size:", len(pygad_solution))
print("Execution time:", round(execution_time, 6), "seconds")
print("Fitness value:", pygad_fitness)
print("Generations completed:", pygad_generations)
print("Is valid Vertex Cover:", is_valid)












from src.deap_solver import genetic_algorithm_deap
print()
print("GENETIC ALGORITHM - DEAP")
print("---------------------------------")

start_time = time.perf_counter()

deap_solution, deap_fitness, deap_generations = (
    genetic_algorithm_deap(G)
)

end_time = time.perf_counter()

execution_time = end_time - start_time

is_valid = all(
    u in deap_solution or v in deap_solution
    for u, v in G.edges()
)

print("Vertex Cover size:", len(deap_solution))
print("Execution time:", round(execution_time, 6), "seconds")
print("Fitness value:", deap_fitness)
print("Generations completed:", deap_generations)
print("Is valid Vertex Cover:", is_valid)











from src.simulated_annealing import simulated_annealing_vertex_cover
print()
print("SIMULATED ANNEALING")
print("---------------------------------")

start_time = time.perf_counter()

sa_solution = simulated_annealing_vertex_cover(G)

end_time = time.perf_counter()

execution_time = end_time - start_time

is_valid = all(
    u in sa_solution or v in sa_solution
    for u, v in G.edges()
)

print("Vertex Cover size:", len(sa_solution))
print("Execution time:", round(execution_time, 6), "seconds")
print("Is valid Vertex Cover:", is_valid)









from src.tabu_search import tabu_search_vertex_cover
print()
print("TABU SEARCH")
print("---------------------------------")

start_time = time.perf_counter()

tabu_solution = tabu_search_vertex_cover(G)

end_time = time.perf_counter()

execution_time = end_time - start_time

is_valid = all(
    u in tabu_solution or v in tabu_solution
    for u, v in G.edges()
)

print("Vertex Cover size:", len(tabu_solution))
print("Execution time:", round(execution_time, 6), "seconds")
print("Is valid Vertex Cover:", is_valid)









from src.pso_solver import particle_swarm_vertex_cover
print()
print("PARTICLE SWARM OPTIMIZATION (PSO)")
print("---------------------------------")

start_time = time.perf_counter()

pso_solution = particle_swarm_vertex_cover(G)

end_time = time.perf_counter()

execution_time = end_time - start_time

is_valid = all(
    u in pso_solution or v in pso_solution
    for u, v in G.edges()
)

print("Vertex Cover size:", len(pso_solution))
print("Execution time:", round(execution_time, 6), "seconds")
print("Is valid Vertex Cover:", is_valid)







from src.ortools_solver import solve_vertex_cover_ortools

print()
print("GOOGLE OR-TOOLS (CP-SAT)")
print("---------------------------------")

start_time = time.perf_counter()

ortools_solution, ortools_status, ortools_bound = (
    solve_vertex_cover_ortools(G, time_limit=60)
)

end_time = time.perf_counter()

execution_time = end_time - start_time

print("Solver status:", ortools_status)
print("Execution time:", round(execution_time, 6), "seconds")
print("Best objective bound:", ortools_bound)

if ortools_solution is not None:

    print("Vertex Cover size:", len(ortools_solution))

    is_valid = all(
        u in ortools_solution or v in ortools_solution
        for u, v in G.edges()
    )

    print("Is valid Vertex Cover:", is_valid)

else:
    print("No feasible solution found within the time limit.")









from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATASETS, FIGURES_DIR
from src.evaluation import (
    evaluate_results,
    save_evaluation_results,
    display_evaluation_results
)
from src.visualization import visualize_results

# PHASE 7 - EVALUATION + PHASE 8 - VISUALIZATION
# (pour les deux datasets, à partir des fichiers produits par
#  experiments/run_experiments.py ; l'optimum vient de src/config.py)

for key, cfg in DATASETS.items():

    if not cfg["experiments"].exists():
        print("Résultats introuvables pour", cfg["label"], "- lancez d'abord :")
        print("   python experiments/run_experiments.py --dataset", key)
        continue

    print()
    print("PHASE 7 - EVALUATION -", cfg["label"])
    print("---------------------------------")

    summary = evaluate_results(cfg["experiments"], cfg["optimal"])
    display_evaluation_results(summary)
    save_evaluation_results(summary, cfg["summary"])

    print()
    print("PHASE 8 - VISUALIZATION -", cfg["label"])
    print("---------------------------------")

    visualize_results(
        cfg["experiments"],
        cfg["summary"],
        FIGURES_DIR,
        optimal=cfg["optimal"],
        prefix=cfg["figures_prefix"],
        dataset_label=cfg["label"]
    )
