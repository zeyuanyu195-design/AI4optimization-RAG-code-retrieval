def build_model():
    foods = read_csv("data/foods.csv")
    nutrients = read_csv("data/nutrients.csv")
    fn_rows = read_csv("data/food_nutrients.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    vmax = params["max_volume"]

    F = [r["food"] for r in foods]
    cost = {r["food"]: float(r["cost"]) for r in foods}
    vol = {r["food"]: float(r["volume"]) for r in foods}
    amt = {(r["food"], r["nutrient"]): float(r["amount"]) for r in fn_rows}
    x = {i: f"x[{i}]" for i in F}

    variables = [{"name": x[i], "type": "integer", "lb": 0, "ub": None} for i in F]
    objective = {"sense": "min", "coefficients": {x[i]: cost[i] for i in F}, "constant": 0}

    constraints = []
    for r in nutrients:
        j = r["nutrient"]
        coefs = {x[i]: amt[(i, j)] for i in F if amt.get((i, j), 0.0) != 0.0}
        if r["min_intake"].strip() != "":
            constraints.append({"name": f"nutrient_min[{j}]", "coefficients": coefs.copy(), "sense": ">=", "rhs": float(r["min_intake"])})
        if r["max_intake"].strip() != "":
            constraints.append({"name": f"nutrient_max[{j}]", "coefficients": coefs.copy(), "sense": "<=", "rhs": float(r["max_intake"])})

    constraints.append({"name": "volume_limit", "coefficients": {x[i]: vol[i] for i in F}, "sense": "<=", "rhs": vmax})
    return {"variables": variables, "objective": objective, "constraints": constraints}
