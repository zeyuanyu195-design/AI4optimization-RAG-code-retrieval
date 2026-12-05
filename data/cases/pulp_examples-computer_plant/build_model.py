def build_model():
    pl = read_csv("data/plants.csv")
    st = read_csv("data/stores.csv")
    sc = read_csv("data/shipping_costs.csv")
    P = [r["plant"] for r in pl]
    S = [r["store"] for r in st]
    cap = {r["plant"]: float(r["capacity"]) for r in pl}
    fc = {r["plant"]: float(r["fixed_cost"]) for r in pl}
    dem = {r["store"]: float(r["demand"]) for r in st}
    cost = {(r["plant"], r["store"]): float(r["unit_cost"]) for r in sc}
    x = {(p, s): f"x[{p},{s}]" for p in P for s in S}
    y = {p: f"y[{p}]" for p in P}

    variables = [{"name": x[p, s], "type": "integer", "lb": 0, "ub": None} for p in P for s in S]
    variables += [{"name": y[p], "type": "binary", "lb": 0, "ub": 1} for p in P]
    obj = {x[p, s]: cost[p, s] for p in P for s in S}
    obj.update({y[p]: fc[p] for p in P})
    constraints = []
    for p in P:
        co = {x[p, s]: 1 for s in S}
        co[y[p]] = -cap[p]
        constraints.append({"name": f"cap[{p}]", "coefficients": co, "sense": "<=", "rhs": 0})
    for s in S:
        constraints.append({"name": f"dem[{s}]", "coefficients": {x[p, s]: 1 for p in P}, "sense": ">=", "rhs": dem[s]})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
