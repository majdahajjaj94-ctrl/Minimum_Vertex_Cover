def greedy_vertex_cover(G):
    """
    Greedy algorithm for Minimum Vertex Cover.
    """

    # Store all uncovered edges
    uncovered_edges = set(G.edges())

    # Store selected vertices
    vertex_cover = set()

    while uncovered_edges:

        # Calculate the degree of each vertex
        degrees = {}

        for u, v in uncovered_edges:
            degrees[u] = degrees.get(u, 0) + 1
            degrees[v] = degrees.get(v, 0) + 1

        # Select the vertex with the highest degree
        selected_vertex = max(degrees, key=degrees.get)

        # Add the selected vertex to the Vertex Cover
        vertex_cover.add(selected_vertex)

        # Remove all edges covered by this vertex
        uncovered_edges = {
            (u, v) for u, v in uncovered_edges
            if u != selected_vertex and v != selected_vertex
        }

    return vertex_cover