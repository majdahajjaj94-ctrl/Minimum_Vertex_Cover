import networkx as nx


def load_graph(file_path):

    G = nx.Graph()

    declared_vertices = None
    declared_edges = None
    edges = []

    with open(file_path, "r") as file:

        for line in file:
            line = line.strip()

            if not line or line.startswith("c"):
                continue

            parts = line.split()

            if parts[0] == "p":
                declared_vertices = int(parts[2])
                declared_edges = int(parts[3])

            elif parts[0] == "e":
                u = int(parts[1])
                v = int(parts[2])

                edges.append((u, v))

    if declared_vertices is None:
        raise ValueError("Graph header not found.")

    G.add_nodes_from(range(1, declared_vertices + 1))
    G.add_edges_from(edges)

    if len(edges) != declared_edges:
        print("Warning: Edge count mismatch.")

    if G.number_of_edges() != len(edges):
        print("Warning: Duplicate edges detected.")

    return G