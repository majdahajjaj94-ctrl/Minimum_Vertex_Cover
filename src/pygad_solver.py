import numpy as np
import pygad

from .greedy import greedy_vertex_cover


def genetic_algorithm_pygad(G, seed=None):
    """Algorithme génétique (PyGAD). `seed` permet de varier/reproduire chaque exécution."""

    nodes = list(G.nodes())

    node_to_index = {
        node: i for i, node in enumerate(nodes)
    }

    # Convert graph edges to numerical indices
    edges = np.array([
        (node_to_index[u], node_to_index[v])
        for u, v in G.edges()
    ])

    edge_u = edges[:, 0]
    edge_v = edges[:, 1]

    number_of_vertices = len(nodes)

    # Calculate vertex degrees
    degrees = np.array([
        G.degree(node) for node in nodes
    ])

    # Repair an invalid solution
    def repair_solution(solution):

        repaired = solution.astype(bool).copy()

        uncovered = (
            ~repaired[edge_u] &
            ~repaired[edge_v]
        )

        if np.any(uncovered):

            u = edge_u[uncovered]
            v = edge_v[uncovered]

            choose_u = degrees[u] >= degrees[v]

            repaired[u[choose_u]] = True
            repaired[v[~choose_u]] = True

        return repaired.astype(int)

    # Create initial population
    greedy_solution = greedy_vertex_cover(G)

    greedy_chromosome = np.array([
        1 if node in greedy_solution else 0
        for node in nodes
    ])

    population_size = 50

    initial_population = np.zeros(
        (population_size, number_of_vertices),
        dtype=int
    )

    # First individual: Greedy solution
    initial_population[0] = greedy_chromosome

    # Generate diverse initial solutions
    rng = np.random.default_rng(seed)

    selected_indices = np.flatnonzero(
        greedy_chromosome
    )

    for i in range(1, population_size):

        candidate = greedy_chromosome.copy()

        removal_rate = rng.uniform(0.03, 0.20)

        number_to_remove = int(
            len(selected_indices) * removal_rate
        )

        if number_to_remove > 0:

            indices_to_remove = rng.choice(
                selected_indices,
                size=number_to_remove,
                replace=False
            )

            candidate[indices_to_remove] = 0

        initial_population[i] = repair_solution(candidate)

    # Fitness function
    def fitness_func(ga_instance, solution, solution_idx):

        repaired = repair_solution(solution)

        solution_size = np.count_nonzero(repaired)

        return 1 / (1 + solution_size)

    # Configure Genetic Algorithm
    ga_instance = pygad.GA(

        num_generations=200,

        num_parents_mating=10,

        fitness_func=fitness_func,

        sol_per_pop=population_size,

        num_genes=number_of_vertices,

        gene_space=[0, 1],

        gene_type=int,

        initial_population=initial_population,

        parent_selection_type="tournament",

        K_tournament=3,

        crossover_type="single_point",

        mutation_type="random",

        mutation_percent_genes=2,

        keep_elitism=2,

        random_seed=seed
    )

    # Run Genetic Algorithm
    ga_instance.run()

    # Get the best solution
    best_solution, best_fitness, solution_idx = (
        ga_instance.best_solution()
    )

    # Repair the best chromosome
    best_solution = repair_solution(best_solution)

    # Convert chromosome into Vertex Cover
    vertex_cover = {
        nodes[i]
        for i in range(number_of_vertices)
        if best_solution[i] == 1
    }

    return (
        vertex_cover,
        best_fitness,
        ga_instance.generations_completed
    )