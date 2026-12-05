def build_model():
    food_rows = read_csv("data/foods.csv")
    nut_rows = read_csv("data/nutrients.csv")
    val_rows = read_csv("data/nutrition_values.csv")

    F = [r["food"] for r in food_rows]
    N = [r["nutrient"] for r in nut_rows]
    b = {r["nutrient"]: float(r["min_allowance"]) for r in nut_rows}
    a = {(r["food"], r["nutrient"]): float(r["value_per_dollar"]) for r in val_rows}

    x = {f: f"x[{f}]" for f in F}

    variables = [{"name": x[f], "type": "continuous", "lb": 0, "ub": None} for f in F]
    objective = {"sense": "min", "coefficients": {x[f]: 1.0 for f in F}, "constant": 0}

    constraints = []
    for n in N:
        constraints.append({
            "name": f"nb[{n}]",
            "coefficients": {x[f]: a[f, n] for f in F if (f, n) in a},
            "sense": ">=",
            "rhs": b[n],
        })

    return {"variables": variables, "objective": objective, "constraints": constraints}
