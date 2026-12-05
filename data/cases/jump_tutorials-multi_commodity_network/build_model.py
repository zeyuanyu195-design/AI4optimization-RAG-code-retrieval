def build_model():
    products = read_csv("data/products.csv")
    shipping = read_csv("data/shipping.csv")
    supply = read_csv("data/supply.csv")
    demand = read_csv("data/demand.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    cap = params["arc_capacity"]
    cpk = {r["product"]: float(r["cost_per_km"]) for r in products}
    E = [(r["origin"], r["destination"], r["product"]) for r in shipping]
    dist = {(r["origin"], r["destination"], r["product"]): float(r["distance_km"]) for r in shipping}
    Ssup = [(r["origin"], r["product"]) for r in supply]
    scap = {(r["origin"], r["product"]): float(r["capacity"]) for r in supply}
    scost = {(r["origin"], r["product"]): float(r["cost"]) for r in supply}
    dem = {(r["destination"], r["product"]): float(r["demand"]) for r in demand}
    x = {e: f"x[{e[0]},{e[1]},{e[2]}]" for e in E}
    s = {k: f"s[{k[0]},{k[1]}]" for k in Ssup}

    variables = [{"name": x[e], "type": "continuous", "lb": 0, "ub": None} for e in E]
    variables += [{"name": s[k], "type": "continuous", "lb": 0, "ub": scap[k]} for k in Ssup]
    coef = {x[e]: cpk[e[2]] * dist[e] for e in E}
    for k in Ssup:
        coef[s[k]] = scost[k]
    objective = {"sense": "min", "coefficients": coef, "constant": 0}
    constraints = []
    arcs = sorted(set((e[0], e[1]) for e in E))
    for (i, j) in arcs:
        constraints.append({"name": f"arc_cap[{i},{j}]", "coefficients": {x[e]: 1 for e in E if e[0] == i and e[1] == j}, "sense": "<=", "rhs": cap})
    pairs = sorted(set([(e[1], e[2]) for e in E] + [(e[0], e[2]) for e in E]))
    for (n, p) in pairs:
        c = {}
        if (n, p) in s:
            c[s[(n, p)]] = 1
        for e in E:
            if e[2] == p and e[1] == n:
                c[x[e]] = 1
            if e[2] == p and e[0] == n:
                c[x[e]] = -1
        constraints.append({"name": f"balance[{n},{p}]", "coefficients": c, "sense": "=", "rhs": dem.get((n, p), 0.0)})
    return {"variables": variables, "objective": objective, "constraints": constraints}
