import pytest
from src.graph_loader import load_graph


def test_load_graph_success(tmp_path):
    graph_file = tmp_path / "test_graph.txt"

    graph_file.write_text(
        "c Sample graph\n"
        "p edge 3 2\n"
        "e 1 2\n"
        "e 2 3\n"
    )

    G = load_graph(graph_file)

    assert G.number_of_nodes() == 3
    assert G.number_of_edges() == 2
    assert (1, 2) in G.edges()
    assert (2, 3) in G.edges()


def test_load_graph_without_header(tmp_path):
    graph_file = tmp_path / "invalid_graph.txt"

    graph_file.write_text(
        "c Graph without header\n"
        "e 1 2\n"
    )

    with pytest.raises(ValueError, match="Graph header not found"):
        load_graph(graph_file)
