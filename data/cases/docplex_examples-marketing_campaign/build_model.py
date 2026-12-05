def build_model():
    custs = read_csv("data/customers.csv")
    prods = read_csv("data/products.csv")
    chans = read_csv("data/channels.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    O = [r["customer_id"] for r in custs]
    P = [r["product"] for r in prods]
    C = [r["channel"] for r in chans]
    val = {r["product"]: float(r["value"]) for r in prods}
    shr = {r["product"]: float(r["max_offer_share"]) for r in prods}
    cost = {r["channel"]: float(r["cost"]) for r in chans}
    fac = {r["channel"]: float(r["factor"]) for r in chans}
    conf = {}
    for r in custs:
        o = r["customer_id"]
        for p in P:
            conf[o, p] = (float(r["confidence_1"]) if p == r["product_1"] else 0.0) + (float(r["confidence_2"]) if p == r["product_2"] else 0.0)

    x = {(o, p, c): f"x[{o},{p},{c}]" for o in O for p in P for c in C}
    bp = {p: f"budget_prod[{p}]" for p in P}
    tot_n, spent = "total_offers", "budget_spent"

    variables = [{"name": x[o, p, c], "type": "binary", "lb": 0, "ub": 1} for o in O for p in P for c in C]
    variables.append({"name": tot_n, "type": "integer", "lb": 0, "ub": None})
    variables.append({"name": spent, "type": "continuous", "lb": 0, "ub": None})
    variables.extend([{"name": bp[p], "type": "continuous", "lb": 0, "ub": None} for p in P])

    obj = {x[o, p, c]: val[p] * fac[c] * conf[o, p] for o in O for p in P for c in C if conf[o, p] > 0}
    constraints = []
    for o in O:
        constraints.append({"name": f"one_offer[{o}]", "coefficients": {x[o, p, c]: 1.0 for p in P for c in C}, "sense": "<=", "rhs": 1.0})
    constraints.append({"name": "def_total_offers", "coefficients": {**{x[o, p, c]: -1.0 for o in O for p in P for c in C}, tot_n: 1.0}, "sense": "=", "rhs": 0.0})
    for p in P:
        constraints.append({"name": f"def_prod_budget[{p}]", "coefficients": {**{x[o, p, c]: -cost[c] for o in O for c in C}, bp[p]: 1.0}, "sense": "=", "rhs": 0.0})
    constraints.append({"name": "def_spent", "coefficients": {**{bp[p]: -1.0 for p in P}, spent: 1.0}, "sense": "=", "rhs": 0.0})
    for p in P:
        constraints.append({"name": f"share[{p}]", "coefficients": {**{x[o, p, c]: 1.0 for o in O for c in C}, tot_n: -shr[p]}, "sense": "<=", "rhs": 0.0})
    constraints.append({"name": "budget_cap", "coefficients": {spent: 1.0}, "sense": "<=", "rhs": par["available_budget"]})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
