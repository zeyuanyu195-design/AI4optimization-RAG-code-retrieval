def build_model():
    cap_rows = read_csv("data/capacities.csv")
    params = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    s = params["source_node"]
    t = params["sink_node"]

    V = sorted(set([int(r["from_node"]) for r in cap_rows] + [int(r["to_node"]) for r in cap_rows]))
    cap = {(int(r["from_node"]), int(r["to_node"])): float(r["capacity"]) for r in cap_rows}
    f = {(i, j): f"f[{i},{j}]" for i in V for j in V}

    variables = [{"name": f[i, j], "type": "continuous", "lb": 0, "ub": None} for i in V for j in V]
    objective = {"sense": "max", "coefficients": {f[s, j]: 1 for j in V}, "constant": 0}
    constraints = []
    for i in V:
        for j in V:
            constraints.append({"name": f"cap[{i},{j}]", "coefficients": {f[i, j]: 1}, "sense": "<=", "rhs": cap[(i, j)]})
    for i in V:
        if i != s and i != t:
            coef = {}
            for j in V:
                if j != i:
                    coef[f[i, j]] = 1
                    coef[f[j, i]] = -1
            constraints.append({"name": f"balance[{i}]", "coefficients": coef, "sense": "=", "rhs": 0})
    return {"variables": variables, "objective": objective, "constraints": constraints}
