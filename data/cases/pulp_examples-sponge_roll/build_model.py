def build_model():
    dm = read_csv("data/demands.csv")
    pt = read_csv("data/patterns.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    L = [r["roll_length"] for r in dm]
    dem = {r["roll_length"]: float(r["demand"]) for r in dm}
    P = []
    for r in pt:
        if r["pattern"] not in P:
            P.append(r["pattern"])
    yld = {(r["roll_length"], r["pattern"]): float(r["yield_count"]) for r in pt}
    c = par["stock_roll_cost"]
    x = {p: f"x[{p}]" for p in P}

    variables = [{"name": x[p], "type": "integer", "lb": 0, "ub": None} for p in P]
    objective = {"sense": "min", "coefficients": {x[p]: c for p in P}, "constant": 0}
    constraints = [{"name": f"dem[{l}]", "coefficients": {x[p]: yld[l, p] for p in P}, "sense": ">=", "rhs": dem[l]} for l in L]
    return {"variables": variables, "objective": objective, "constraints": constraints}
