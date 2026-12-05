def build_model():
    node_rows = read_csv("data/nodes.csv")
    dist_rows = read_csv("data/channel_distances.csv")

    N = [int(r["node"]) for r in node_rows]
    req = {int(r["node"]): int(r["required_channels"]) for r in node_rows}
    d = {(int(r["node_i"]), int(r["node_j"])): int(r["min_distance"]) for r in dist_rows}

    K = sum(d[i, j] for i in N for j in N) + sum(req[i] for i in N)
    U = list(range(K))

    x = {(i, c): f"x[{i},{c}]" for i in N for c in U}
    variables = [{"name": x[i, c], "type": "binary", "lb": 0, "ub": 1} for i in N for c in U]
    variables.append({"name": "z", "type": "continuous", "lb": 0, "ub": None})

    rows = []
    for i in N:
        rows.append(({x[i, c]: 1 for c in U}, "=", req[i]))

    for i in N:
        for j in N:
            if i != j and d[i, j] > 0:
                dij = d[i, j]
                for c1 in U:
                    hi = c1 + dij if c1 + dij < K else K
                    for c2 in range(c1, hi):
                        rows.append(({x[i, c1]: 1, x[j, c2]: 1}, "<=", 1))

    for i in N:
        dii = d[i, i]
        if dii > 1:
            for c1 in U:
                hi = c1 + dii if c1 + dii < K else K
                for c2 in range(c1 + 1, hi):
                    rows.append(({x[i, c1]: 1, x[i, c2]: 1}, "<=", 1))

    for i in N:
        for c in U:
            rows.append(({"z": 1, x[i, c]: -(c + 1)}, ">=", 0))

    constraints = [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)]
    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {"z": 1.0}, "constant": 0.0},
        "constraints": constraints,
    }
