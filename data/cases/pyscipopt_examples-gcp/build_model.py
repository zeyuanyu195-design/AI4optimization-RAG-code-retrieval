def build_model():
    V = [r["node"] for r in read_csv("data/nodes.csv")]
    E = [(r["node_u"], r["node_v"]) for r in read_csv("data/edges.csv")]
    params = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    K = params["max_colors"]
    KS = list(range(K))

    y = {k: f"y[{k}]" for k in KS}
    x = {(i, k): f"x[{i},{k}]" for i in V for k in KS}

    variables = [{"name": y[k], "type": "binary", "lb": 0, "ub": 1} for k in KS]
    variables += [{"name": x[i, k], "type": "binary", "lb": 0, "ub": 1} for i in V for k in KS]

    objective = {"sense": "min", "coefficients": {y[k]: 1 for k in KS}, "constant": 0}

    constraints = []
    for i in V:
        constraints.append({"name": f"assign[{i}]", "coefficients": {x[i, k]: 1 for k in KS}, "sense": "=", "rhs": 1})
    for u, v in E:
        for k in KS:
            constraints.append({"name": f"edge[{u},{v},{k}]", "coefficients": {x[u, k]: 1, x[v, k]: 1, y[k]: -1}, "sense": "<=", "rhs": 0})
    for k in KS[:-1]:
        constraints.append({"name": f"low[{k}]", "coefficients": {y[k]: 1, y[k + 1]: -1}, "sense": ">=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
