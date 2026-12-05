def build_model():
    ig = read_csv("data/ingredients.csv")
    nu = read_csv("data/nutrients.csv")
    cm = read_csv("data/composition.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    I = [r["ingredient"] for r in ig]
    cost = {r["ingredient"]: float(r["unit_cost"]) for r in ig}
    a = {(r["ingredient"], r["nutrient"]): float(r["content_per_gram"]) for r in cm}
    x = {i: f"x[{i}]" for i in I}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    objective = {"sense": "min", "coefficients": {x[i]: cost[i] for i in I}, "constant": 0}
    constraints = [{"name": "can_weight", "coefficients": {x[i]: 1 for i in I}, "sense": "=", "rhs": par["can_weight"]}]
    for r in nu:
        n, lo, hi = r["nutrient"], r["min_amount"].strip(), r["max_amount"].strip()
        co = {x[i]: a[i, n] for i in I}
        if lo:
            constraints.append({"name": f"min[{n}]", "coefficients": co, "sense": ">=", "rhs": float(lo)})
        if hi:
            constraints.append({"name": f"max[{n}]", "coefficients": co, "sense": "<=", "rhs": float(hi)})
    return {"variables": variables, "objective": objective, "constraints": constraints}
