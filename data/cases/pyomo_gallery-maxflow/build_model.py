def build_model():
    node_rows = read_csv("data/nodes.csv")
    arc_rows = read_csv("data/arcs.csv")

    N = [r["node"] for r in node_rows]
    src = [r["node"] for r in node_rows if r["role"] == "source"][0]
    snk = [r["node"] for r in node_rows if r["role"] == "sink"][0]
    A = [(r["start_node"], r["end_node"]) for r in arc_rows]
    cap = {(r["start_node"], r["end_node"]): float(r["capacity"]) for r in arc_rows}
    f = {e: f"f[{e[0]},{e[1]}]" for e in A}

    variables = [{"name": f[e], "type": "continuous", "lb": 0, "ub": None} for e in A]
    objective = {"sense": "max", "coefficients": {f[(i, j)]: 1 for (i, j) in A if j == snk}, "constant": 0}

    constraints = []
    for (i, j) in A:
        constraints.append({"name": f"limit[{i},{j}]", "coefficients": {f[(i, j)]: 1}, "sense": "<=", "rhs": cap[(i, j)]})

    for k in N:
        if k != src and k != snk:
            coefs = {}
            for (i, j) in A:
                if j == k:
                    coefs[f[(i, j)]] = 1
                elif i == k:
                    coefs[f[(i, j)]] = -1
            constraints.append({"name": f"flow[{k}]", "coefficients": coefs, "sense": "=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
