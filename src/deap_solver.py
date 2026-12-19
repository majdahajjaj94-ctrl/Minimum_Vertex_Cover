import copy
import random
import numpy as np

from deap import base, creator, tools

from .greedy import greedy_vertex_cover


def genetic_algorithm_deap(G, seed=None):
    """Algorithme génétique (DEAP). `seed` permet de varier/reproduire chaque exécution."""

    if seed is not None:
        random.seed(seed)
    rng = np.random.default_rng(seed)

    nodes = list(G.nodes())

    node_to_index = {
        node: i for i, node in enumerate(nodes)
    }

    edges = np.array([
        (node_to_index[u], node_to_index[v])
        for u, v in G.edges()
    ])

    edge_u = edges[:, 0]
    edge_v = edges[:, 1]

    number_of_vertices = len(nodes)

    degrees = np.array([
        G.degree(node) for node in nodes
    ])

    # Repair an invalid solution
    def repair_solution(solution):

        repaired = np.array(solution, dtype=int).astype(bool)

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

    # Fitness function
    def evaluate(individual):

        repaired = repair_solution(individual)

        solution_size = np.count_nonzero(repaired)

        return (1 / (1 + solution_size),)

    # Create DEAP classes
    if not hasattr(creator, "FitnessMaxMVC"):
        creator.create(
            "FitnessMaxMVC",
            base.Fitness,
            weights=(1.0,)
        )

    if not hasattr(creator, "IndividualMVC"):
        creator.create(
            "IndividualMVC",
            list,
            fitness=creator.FitnessMaxMVC
        )

    # Create initial population
    greedy_solution = greedy_vertex_cover(G)

    greedy_chromosome = np.array([
        1 if node in greedy_solution else 0
        for node in nodes
    ])

    population_size = 50

    population = [
        creator.IndividualMVC(greedy_chromosome.tolist())
    ]

    selected_indices = np.flatnonzero(greedy_chromosome)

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

        candidate = repair_solution(candidate)

        population.append(
            creator.IndividualMVC(candidate.tolist())
        )

    # Configure DEAP
    toolbox = base.Toolbox()

    toolbox.register("evaluate", evaluate)

    toolbox.register(
        "mate",
        tools.cxOnePoint
    )

    toolbox.register(
        "mutate",
        tools.mutFlipBit,
        indpb=0.02
    )

    toolbox.register(
        "select",
        tools.selTournament,
        tournsize=3
    )

    toolbox.register("clone", copy.deepcopy)

    # Evaluate initial population
    for individual in population:
        individual.fitness.values = toolbox.evaluate(individual)

    hall_of_fame = tools.HallOfFame(1)
    hall_of_fame.update(population)

    # Run Genetic Algorithm
    number_of_generations = 200

    for generation in range(number_of_generations):

        offspring = toolbox.select(
            population,
            len(population)
        )

        offspring = list(map(toolbox.clone, offspring))

        # Crossover
        for child1, child2 in zip(offspring[::2], offspring[1::2]):

            if random.random() < 0.8:

                toolbox.mate(child1, child2)

                del child1.fitness.values
                del child2.fitness.values

        # Mutation
        for individual in offspring:

            if random.random() < 0.2:

                toolbox.mutate(individual)

                del individual.fitness.values

        # Evaluate modified individuals
        invalid_individuals = [
            individual for individual in offspring
            if not individual.fitness.valid
        ]

        for individual in invalid_individuals:
            individual.fitness.values = toolbox.evaluate(individual)

        population = offspring

        hall_of_fame.update(population)

    # Get the best solution
    best_individual = hall_of_fame[0]

    best_solution = repair_solution(best_individual)

    vertex_cover = {
        nodes[i]
        for i in range(number_of_vertices)
        if best_solution[i] == 1
    }

    best_fitness = 1 / (1 + len(vertex_cover))

    return (
        vertex_cover,
        best_fitness,
        number_of_generations
    )