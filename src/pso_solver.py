import numpy as np

from .greedy import greedy_vertex_cover


def particle_swarm_vertex_cover(G, seed=None):
    """PSO binaire. `seed` permet de varier/reproduire chaque exécution."""

    rng = np.random.default_rng(seed)

    nodes = list(G.nodes())
    number_of_vertices = len(nodes)

    node_to_index = {
        node: i for i, node in enumerate(nodes)
    }

    edges = np.array([
        (node_to_index[u], node_to_index[v])
        for u, v in G.edges()
    ])

    edge_u = edges[:, 0]
    edge_v = edges[:, 1]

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

    # Fitness evaluation
    def evaluate(solution):

        repaired = repair_solution(solution)

        return np.count_nonzero(repaired), repaired

    # PSO parameters
    number_of_particles = 30
    number_of_iterations = 200

    inertia_weight = 0.7
    cognitive_coefficient = 1.5
    social_coefficient = 1.5

    # Initialize particles
    greedy_solution = greedy_vertex_cover(G)

    greedy_position = np.array([
        1 if node in greedy_solution else 0
        for node in nodes
    ])

    positions = np.zeros(
        (number_of_particles, number_of_vertices),
        dtype=int
    )

    positions[0] = greedy_position

    selected_indices = np.flatnonzero(greedy_position)

    for i in range(1, number_of_particles):

        candidate = greedy_position.copy()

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

        positions[i] = repair_solution(candidate)

    # Initialize velocities
    velocities = rng.uniform(
        -1, 1,
        size=(number_of_particles, number_of_vertices)
    )

    # Initialize personal best
    personal_best_positions = positions.copy()

    personal_best_scores = np.zeros(
        number_of_particles,
        dtype=int
    )

    for i in range(number_of_particles):

        personal_best_scores[i], personal_best_positions[i] = (
            evaluate(positions[i])
        )

    # Initialize global best
    best_particle = np.argmin(personal_best_scores)

    global_best_position = (
        personal_best_positions[best_particle].copy()
    )

    global_best_score = personal_best_scores[best_particle]

    # Binary PSO
    for iteration in range(number_of_iterations):

        r1 = rng.random(
            (number_of_particles, number_of_vertices)
        )

        r2 = rng.random(
            (number_of_particles, number_of_vertices)
        )

        velocities = (
            inertia_weight * velocities
            + cognitive_coefficient * r1
            * (personal_best_positions - positions)
            + social_coefficient * r2
            * (global_best_position - positions)
        )

        # Convert velocities into probabilities
        probabilities = 1 / (1 + np.exp(-velocities))

        random_values = rng.random(
            (number_of_particles, number_of_vertices)
        )

        positions = (
            random_values < probabilities
        ).astype(int)

        # Repair and evaluate particles
        for i in range(number_of_particles):

            current_score, repaired_position = evaluate(
                positions[i]
            )

            positions[i] = repaired_position

            # Update personal best
            if current_score < personal_best_scores[i]:

                personal_best_scores[i] = current_score

                personal_best_positions[i] = (
                    repaired_position.copy()
                )

                # Update global best
                if current_score < global_best_score:

                    global_best_score = current_score

                    global_best_position = (
                        repaired_position.copy()
                    )

    # Convert best solution into Vertex Cover
    vertex_cover = {
        nodes[i]
        for i in range(number_of_vertices)
        if global_best_position[i] == 1
    }

    return vertex_cover