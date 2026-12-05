def build_model():
    pr = read_csv("data/products.csv")
    sc = read_csv("data/scenarios.csv")
    se = read_csv("data/scenario_earnings.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    P = [r["product"] for r in pr]
    S = [r["scenario"] for r in sc]
    st = {r["product"]: float(r["steel_per_unit"]) for r in pr}
    md = {r["product"]: float(r["molding_per_unit"]) for r in pr}
    am = {r["product"]: float(r["assembly_per_unit"]) for r in pr}
    ub = {r["product"]: float(r["max_demand"]) for r in pr}
    pb = {r["scenario"]: float(r["probability"]) for r in sc}
    ca = {r["scenario"]: float(r["assembly_capacity"]) for r in sc}
    rv = {(r["scenario"], r["product"]): float(r["unit_earnings"]) for r in se}
    x = {(s, i): f"x[{s},{i}]" for s in S for i in P}

    variables = [{"name": x[s, i], "type": "continuous", "lb": 0, "ub": None} for s in S for i in P]
    variables.append({"name": "y", "type": "continuous", "lb": 0, "ub": None})
    obj = {x[s, i]: pb[s] * rv[s, i] for s in S for i in P}
    obj["y"] = -par["steel_unit_cost"]
    constraints = []
    for s in S:
        co = {x[s, i]: st[i] for i in P}
        co["y"] = -1
        constraints.append({"name": f"steel[{s}]", "coefficients": co, "sense": "<=", "rhs": 0})
        constraints.append({"name": f"mold[{s}]", "coefficients": {x[s, i]: md[i] for i in P}, "sense": "<=", "rhs": par["molding_capacity"]})
        constraints.append({"name": f"asm[{s}]", "coefficients": {x[s, i]: am[i] for i in P}, "sense": "<=", "rhs": ca[s]})
        for i in P:
            constraints.append({"name": f"dem[{s},{i}]", "coefficients": {x[s, i]: 1}, "sense": "<=", "rhs": ub[i]})
    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": constraints}
