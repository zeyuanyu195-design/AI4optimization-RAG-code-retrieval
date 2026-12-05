def build_model():
    frows = read_csv("data/foods.csv")
    nrows = read_csv("data/nutrients.csv")
    fnrows = read_csv("data/food_nutrients.csv")
    F = [r["food"] for r in frows]
    N = [r["nutrient"] for r in nrows]
    cost = {r["food"]: float(r["unit_cost"]) for r in frows}
    flb = {r["food"]: float(r["qmin"]) for r in frows}
    fub = {r["food"]: float(r["qmax"]) for r in frows}
    nlb = {r["nutrient"]: float(r["qmin"]) for r in nrows}
    nub = {r["nutrient"]: float(r["qmax"]) for r in nrows}
    amt = {(r["food"], r["nutrient"]): float(r["amount"]) for r in fnrows}

    q = {f: f"q[{f}]" for f in F}
    V = [{"name": q[f], "type": "integer", "lb": flb[f], "ub": fub[f]} for f in F]
    obj = {q[f]: cost[f] for f in F}
    C = []
    for n in N:
        co = {q[f]: amt[f, n] for f in F if amt.get((f, n), 0.0) != 0.0}
        C.append({"name": f"nut_min[{n}]", "coefficients": co, "sense": ">=", "rhs": nlb[n]})
        C.append({"name": f"nut_max[{n}]", "coefficients": co.copy(), "sense": "<=", "rhs": nub[n]})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
