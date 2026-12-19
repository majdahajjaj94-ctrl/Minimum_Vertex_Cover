import networkx as nx


def analyze_graph(G):

    # 1. Find isolated vertices
    isolated_vertices = list(nx.isolates(G))

    # 2. Find self-loops
    self_loops = list(nx.selfloop_edges(G))

    # 3. Find connected components
    components = list(nx.connected_components(G))

    # Display results
    print("GRAPH VERIFICATION")
    print("--------------------------")

    print("Number of isolated vertices:",
          len(isolated_vertices))

    print("Number of self-loops:",
          len(self_loops))

    print("Number of connected components:",
          len(components))

    print("Is graph connected:",
          nx.is_connected(G))

    return {
        "isolated_vertices": isolated_vertices,
        "self_loops": self_loops,
        "components": components
    }





def calculate_graph_statistics(G):

    number_of_vertices = G.number_of_nodes()
    number_of_edges = G.number_of_edges()

    degrees = dict(G.degree())

    average_degree = sum(degrees.values()) / number_of_vertices

    maximum_degree = max(degrees.values())

    density = nx.density(G)

    print("GRAPH STATISTICS")
    print("--------------------------")

    print("Number of vertices:", number_of_vertices)
    print("Number of edges:", number_of_edges)
    print("Average degree:", round(average_degree, 2))
    print("Maximum degree:", maximum_degree)
    print("Graph density:", round(density, 4))