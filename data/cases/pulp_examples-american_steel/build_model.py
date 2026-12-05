def build_model():
    nd = read_csv("data/nodes.csv")
    ar = read_csv("data/arcs.csv")
    N = [r["node"] for r in nd]
    sup = {r["node"]: float(r["supply"]) for r in nd}
    dem = {r["node"]: float(r["demand"]) for r in nd}
    A = [(r["origin"], r["destination"]) for r in ar]
    cost = {(r["origin"], r["destination"]): float(r["unit_cost"]) for r in ar}
    lo = {(r["origin"], r["destination"]): float(r["min_flow"]) for r in ar}
    hi = {(r["origin"], r["destination"]): float(r["max_flow"]) for r in ar}
    x = {a: f"x[{a[0]},{a[1]}]" for a in A}

    variables = [{"name": x[a], "type": "integer", "lb": lo[a], "ub": hi[a]} for a in A]
    objective = {"sense": "min", "coefficients": {x[a]: cost[a] for a in A}, "constant": 0}
    constraints = []
    for n in N:
        co = {x[i, j]: 1 for (i, j) in A if j == n}
        co.update({x[i, j]: -1 for (i, j) in A if i == n})
        constraints.append({"name": f"flow[{n}]", "coefficients": co, "sense": ">=", "rhs": dem[n] - sup[n]})
    return {"variables": variables, "objective": objective, "constraints": constraints}
