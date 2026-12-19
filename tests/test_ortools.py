import networkx as nx

from src.ortools_solver import solve_vertex_cover_ortools


def test_ortools_finds_optimal_solution():
    G = nx.path_graph([1, 2, 3])

    cover, status, best_bound = solve_vertex_cover_ortools(
        G,
        time_limit=10,
        num_workers=1
    )

    assert status == "OPTIMAL"
    assert cover is not None
    assert len(cover) == 1

    for u, v in G.edges():
        assert u in cover or v in cover
