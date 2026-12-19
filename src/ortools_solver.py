from ortools.sat.python import cp_model


def solve_vertex_cover_ortools(G, time_limit=60, num_workers=8):

    model = cp_model.CpModel()

    # Create one binary variable for each vertex
    x = {
        v: model.NewBoolVar(f"x_{v}")
        for v in G.nodes()
    }

    # Add constraints for every edge
    for u, v in G.edges():
        model.Add(x[u] + x[v] >= 1)

    # Minimize the number of selected vertices
    model.Minimize(sum(x.values()))

    # Create the solver
    solver = cp_model.CpSolver()

    # Set a time limit
    solver.parameters.max_time_in_seconds = float(time_limit)

    # Use multiple search workers
    solver.parameters.num_search_workers = int(num_workers)

    # Solve the model
    status = solver.Solve(model)

    status_name = solver.StatusName(status)

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):

        vertex_cover = {
            v for v in G.nodes()
            if solver.Value(x[v]) == 1
        }

        best_bound = solver.BestObjectiveBound()

    else:
        vertex_cover = None
        best_bound = solver.BestObjectiveBound()

    return vertex_cover, status_name, best_bound