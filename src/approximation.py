def approximation_vertex_cover(G):
    """
    2-Approximation algorithm for Minimum Vertex Cover.
    """

    # Store uncovered edges
    uncovered_edges = set(G.edges())

    # Store selected vertices
    vertex_cover = set()

    while uncovered_edges:

        # Select one uncovered edge
        u, v = next(iter(uncovered_edges))

        # Add both endpoints to the Vertex Cover
        vertex_cover.add(u)
        vertex_cover.add(v)

        # Remove all edges covered by u or v
        uncovered_edges = {
            (a, b) for a, b in uncovered_edges
            if a != u and a != v and b != u and b != v
        }

    return vertex_cover