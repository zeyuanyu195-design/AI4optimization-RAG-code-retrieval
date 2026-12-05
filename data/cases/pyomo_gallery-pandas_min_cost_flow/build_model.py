def build_model():
    arcs = read_csv("data/arcs.csv")
    nodes = read_csv("data/nodes.csv")
    N = [r["node"] for r in nodes]
    imb = {r["node"]: float(r["imbalance"]) for r in nodes}
    A = [(r["start"], r["end"]) for r in arcs]
    cost = {(r["start"], r["end"]): float(r["cost"]) for r in arcs}
    ub = {(r["start"], r["end"]): float(r["upper_bound"]) for r in arcs}
    lb = {(r["start"], r["end"]): float(r["lower_bound"]) for r in arcs}
    y = {a: f"y[{a[0]},{a[1]}]" for a in A}

    variables = [{"name": y[a], "type": "continuous", "lb": 0, "ub": None} for a in A]
    objective = {"sense": "min", "coefficients": {y[a]: cost[a] for a in A}, "constant": 0}
    constraints = []
    for n in N:
        coefs = {}
        for (i, j) in A:
            if j == n:
                coefs[y[(i, j)]] = coefs.get(y[(i, j)], 0) + 1
            if i == n:
                coefs[y[(i, j)]] = coefs.get(y[(i, j)], 0) - 1
        constraints.append({"name": f"flow_balance[{n}]", "coefficients": coefs, "sense": "=", "rhs": imb[n]})
    for a in A:
        if ub[a] >= 0:
            constraints.append({"name": f"upper[{a[0]},{a[1]}]", "coefficients": {y[a]: 1}, "sense": "<=", "rhs": ub[a]})
        if lb[a] >= 0:
            constraints.append({"name": f"lower[{a[0]},{a[1]}]", "coefficients": {y[a]: 1}, "sense": ">=", "rhs": lb[a]})
    return {"variables": variables, "objective": objective, "constraints": constraints}
