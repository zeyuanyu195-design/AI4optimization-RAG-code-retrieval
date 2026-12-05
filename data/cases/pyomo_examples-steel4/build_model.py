def build_model():
    prods = read_csv("data/products.csv")
    stages = read_csv("data/stages.csv")
    rates = read_csv("data/rates.csv")

    P = [r["product"] for r in prods]
    S = [r["stage"] for r in stages]
    profit = {r["product"]: float(r["profit"]) for r in prods}
    commit = {r["product"]: float(r["commit"]) for r in prods}
    market = {r["product"]: float(r["market"]) for r in prods}
    avail = {r["stage"]: float(r["available_hours"]) for r in stages}
    rate = {(r["product"], r["stage"]): float(r["tons_per_hour"]) for r in rates}

    x = {p: f"Make[{p}]" for p in P}
    variables = [{"name": x[p], "type": "continuous", "lb": commit[p], "ub": market[p]} for p in P]
    objective = {"sense": "max", "coefficients": {x[p]: profit[p] for p in P}, "constant": 0}
    constraints = [
        {
            "name": f"Time[{s}]",
            "coefficients": {x[p]: 1.0 / rate[(p, s)] for p in P},
            "sense": "<=",
            "rhs": avail[s],
        }
        for s in S
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
