def build_model():
    wh = read_csv("data/warehouses.csv")
    br = read_csv("data/bars.csv")
    sc = read_csv("data/shipping_costs.csv")
    W = [r["warehouse"] for r in wh]
    B = [r["bar"] for r in br]
    sup = {r["warehouse"]: float(r["supply"]) for r in wh}
    dem = {r["bar"]: float(r["demand"]) for r in br}
    cost = {(r["warehouse"], r["bar"]): float(r["unit_cost"]) for r in sc}
    x = {(w, b): f"x[{w},{b}]" for w in W for b in B}

    variables = [{"name": x[w, b], "type": "integer", "lb": 0, "ub": None} for w in W for b in B]
    objective = {"sense": "min", "coefficients": {x[w, b]: cost[w, b] for w in W for b in B}, "constant": 0}
    constraints = []
    for w in W:
        constraints.append({"name": f"supply[{w}]", "coefficients": {x[w, b]: 1 for b in B}, "sense": "<=", "rhs": sup[w]})
    for b in B:
        constraints.append({"name": f"demand[{b}]", "coefficients": {x[w, b]: 1 for w in W}, "sense": ">=", "rhs": dem[b]})
    return {"variables": variables, "objective": objective, "constraints": constraints}
