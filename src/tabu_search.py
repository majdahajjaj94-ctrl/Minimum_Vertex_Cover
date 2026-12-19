import random
from collections import deque

from .greedy import greedy_vertex_cover


def tabu_search_vertex_cover(G, seed=None):
    """Recherche tabou. `seed` permet de varier/reproduire chaque exécution."""

    if seed is not None:
        random.seed(seed)

    nodes = list(G.nodes())

    node_to_index = {
        node: i for i, node in enumerate(nodes)
    }

    edges = [
        (node_to_index[u], node_to_index[v])
        for u, v in G.edges()
    ]

    number_of_vertices = len(nodes)

    degrees = [
        G.degree(node) for node in nodes
    ]

    # Repair an invalid solution
    def repair_solution(solution):

        repaired = solution.copy()

        for u, v in edges:

            if repaired[u] == 0 and repaired[v] == 0:

                if degrees[u] >= degrees[v]:
                    repaired[u] = 1
                else:
                    repaired[v] = 1

        return repaired

    # Initial solution using Greedy
    greedy_solution = greedy_vertex_cover(G)

    current_solution = [
        1 if node in greedy_solution else 0
        for node in nodes
    ]

    current_cost = sum(current_solution)

    best_solution = current_solution.copy()
    best_cost = current_cost

    # Tabu Search parameters
    max_iterations = 500
    tabu_tenure = 10
    neighborhood_size = 30

    tabu_list = deque(maxlen=tabu_tenure)

    # Tabu Search
    for iteration in range(max_iterations):

        neighbors = []

        selected_vertices = [
            i for i in range(number_of_vertices)
            if current_solution[i] == 1
        ]

        # Generate neighboring solutions
        for _ in range(neighborhood_size):

            if not selected_vertices:
                break

            candidate = current_solution.copy()

            vertex = random.choice(selected_vertices)

            candidate[vertex] = 0

            candidate = repair_solution(candidate)

            candidate_cost = sum(candidate)

            neighbors.append(
                (candidate, candidate_cost, vertex)
            )

        if not neighbors:
            break

        # Sort neighbors by solution cost
        neighbors.sort(key=lambda x: x[1])

        selected_neighbor = None

        # Choose the best non-tabu neighbor
        for candidate, cost, vertex in neighbors:

            if vertex not in tabu_list or cost < best_cost:

                selected_neighbor = (
                    candidate,
                    cost,
                    vertex
                )

                break

        if selected_neighbor is None:
            break

        current_solution, current_cost, selected_vertex = (
            selected_neighbor
        )

        # Update Tabu List
        tabu_list.append(selected_vertex)

        # Update best solution
        if current_cost < best_cost:

            best_solution = current_solution.copy()
            best_cost = current_cost

    # Convert solution into Vertex Cover
    vertex_cover = {
        nodes[i]
        for i in range(number_of_vertices)
        if best_solution[i] == 1
    }

    return vertex_cover