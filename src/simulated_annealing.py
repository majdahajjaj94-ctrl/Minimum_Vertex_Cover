import random
import math


def simulated_annealing_vertex_cover(G, seed=None):
    """Recuit simulé. `seed` permet de varier/reproduire chaque exécution."""

    if seed is not None:
        random.seed(seed)

    nodes = list(G.nodes())
    number_of_vertices = len(nodes)

    node_to_index = {
        node: i for i, node in enumerate(nodes)
    }

    edges = [
        (node_to_index[u], node_to_index[v])
        for u, v in G.edges()
    ]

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

    # Initial solution: all vertices selected
    current_solution = [1] * number_of_vertices

    # Improve initial solution using random removals
    current_solution = repair_solution(current_solution)

    current_cost = sum(current_solution)

    best_solution = current_solution.copy()
    best_cost = current_cost

    # Temperature parameters
    initial_temperature = 100
    final_temperature = 0.1
    cooling_rate = 0.95

    temperature = initial_temperature

    iterations_per_temperature = 100

    # Simulated Annealing
    while temperature > final_temperature:

        for _ in range(iterations_per_temperature):

            neighbor = current_solution.copy()

            # Randomly remove one selected vertex
            selected_vertices = [
                i for i in range(number_of_vertices)
                if neighbor[i] == 1
            ]

            if not selected_vertices:
                break

            selected_vertex = random.choice(
                selected_vertices
            )

            neighbor[selected_vertex] = 0

            neighbor = repair_solution(neighbor)

            neighbor_cost = sum(neighbor)

            delta = neighbor_cost - current_cost

            # Acceptance criterion
            if delta < 0:

                current_solution = neighbor
                current_cost = neighbor_cost

            else:

                probability = math.exp(
                    -delta / temperature
                )

                if random.random() < probability:

                    current_solution = neighbor
                    current_cost = neighbor_cost

            # Update best solution
            if current_cost < best_cost:

                best_solution = current_solution.copy()
                best_cost = current_cost

        # Reduce temperature
        temperature *= cooling_rate

    # Convert solution into Vertex Cover
    vertex_cover = {
        nodes[i]
        for i in range(number_of_vertices)
        if best_solution[i] == 1
    }

    return vertex_cover