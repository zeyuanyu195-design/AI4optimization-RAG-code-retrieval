def build_model():
    plants = read_csv("data/plants.csv")
    markets = read_csv("data/markets.csv")
    dist_rows = read_csv("data/distances.csv")
    P = [r["plant"] for r in plants]
    M = [r["market"] for r in markets]
    cap = {r["plant"]: float(r["capacity"]) for r in plants}
    dem = {r["market"]: float(r["demand"]) for r in markets}
    cost = {(r["plant"], r["market"]): float(r["shipping_cost"]) for r in dist_rows}
    x = {(p, m): f"x[{p},{m}]" for p in P for m in M}

    variables = [{"name": x[p, m], "type": "continuous", "lb": 0, "ub": None} for p in P for m in M]
    objective = {"sense": "min", "coefficients": {x[p, m]: cost[(p, m)] for p in P for m in M}, "constant": 0}
    constraints = []
    for p in P:
        constraints.append({"name": f"capacity[{p}]", "coefficients": {x[p, m]: 1 for m in M}, "sense": "<=", "rhs": cap[p]})
    for m in M:
        constraints.append({"name": f"demand[{m}]", "coefficients": {x[p, m]: 1 for p in P}, "sense": ">=", "rhs": dem[m]})
    return {"variables": variables, "objective": objective, "constraints": constraints}
