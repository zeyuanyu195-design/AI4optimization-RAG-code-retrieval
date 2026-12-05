def build_model():
    desk_rows = read_csv("data/desks.csv")
    shop_rows = read_csv("data/shops.csv")
    labor_rows = read_csv("data/labor.csv")

    D = [r["desk"] for r in desk_rows]
    S = [r["shop"] for r in shop_rows]
    price = {r["desk"]: float(r["price"]) for r in desk_rows}
    cap = {r["shop"]: float(r["capacity"]) for r in shop_rows}
    labor = {(r["shop"], r["desk"]): float(r["hours"]) for r in labor_rows}

    mix = {d: f"mix[{d}]" for d in D}
    variables = [{"name": mix[d], "type": "continuous", "lb": 0.0, "ub": None} for d in D]
    objective = {"sense": "max", "coefficients": {mix[d]: price[d] for d in D}, "constant": 0.0}
    constraints = [
        {"name": f"cap[{s}]", "coefficients": {mix[d]: labor[s, d] for d in D}, "sense": "<=", "rhs": cap[s]}
        for s in S
    ]

    return {"variables": variables, "objective": objective, "constraints": constraints}
