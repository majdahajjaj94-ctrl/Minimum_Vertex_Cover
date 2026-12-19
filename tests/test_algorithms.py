import networkx as nx

from src.graph_analysis import analyze_graph
from src.greedy import greedy_vertex_cover
from src.approximation import approximation_vertex_cover


def is_valid_vertex_cover(G, cover):
    return all(
        u in cover or v in cover
        for u, v in G.edges()
    )


def test_analyze_graph():
    G = nx.Graph()
    G.add_edges_from([(1, 2), (2, 3)])
    G.add_node(4)

    result = analyze_graph(G)

    assert result["isolated_vertices"] == [4]
    assert result["self_loops"] == []
    assert len(result["components"]) == 2


def test_greedy_vertex_cover():
    G = nx.path_graph([1, 2, 3])

    cover = greedy_vertex_cover(G)

    assert is_valid_vertex_cover(G, cover)


def test_approximation_vertex_cover():
    G = nx.path_graph([1, 2, 3])

    cover = approximation_vertex_cover(G)

    assert is_valid_vertex_cover(G, cover)
