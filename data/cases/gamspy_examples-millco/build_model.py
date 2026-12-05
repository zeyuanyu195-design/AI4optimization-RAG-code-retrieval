def build_model():
    sites = read_csv("data/sites.csv")
    mills = read_csv("data/mills.csv")
    dists = read_csv("data/distances.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    c = params["cost_per_haul"]

    S = [r["site"] for r in sites]
    M = [r["mill"] for r in mills]
    sup = {r["site"]: float(r["supply"]) for r in sites}
    dem = {r["mill"]: float(r["demand"]) for r in mills}
    dist = {(r["site"], r["mill"]): float(r["distance"]) for r in dists}

    x = {(i, j): f"ship[{i},{j}]" for i in S for j in M}
    variables = [{"name": x[i, j], "type": "continuous", "lb": 0, "ub": None} for i in S for j in M]
    objective = {
        "sense": "min",
        "coefficients": {x[i, j]: c * dist[i, j] for i in S for j in M},
        "constant": 0,
    }
    constraints = []
    for i in S:
        constraints.append({
            "name": f"defsupply[{i}]",
            "coefficients": {x[i, j]: 1.0 for j in M},
            "sense": "=",
            "rhs": sup[i],
        })
    for j in M:
        constraints.append({
            "name": f"defdemand[{j}]",
            "coefficients": {x[i, j]: 1.0 for i in S},
            "sense": "=",
            "rhs": dem[j],
        })
    return {"variables": variables, "objective": objective, "constraints": constraints}
