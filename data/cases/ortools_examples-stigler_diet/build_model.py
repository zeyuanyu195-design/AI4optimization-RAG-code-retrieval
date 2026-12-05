def build_model():
    F = [r["commodity"] for r in read_csv("data/commodities.csv")]
    nut_rows = read_csv("data/nutrients.csv")
    N = [r["nutrient"] for r in nut_rows]
    min_daily = {r["nutrient"]: float(r["min_daily"]) for r in nut_rows}
    content = {(r["commodity"], r["nutrient"]): float(r["amount_per_dollar"]) for r in read_csv("data/nutrient_content.csv")}

    x = {f: f"x[{f}]" for f in F}
    variables = [{"name": x[f], "type": "continuous", "lb": 0, "ub": None} for f in F]
    objective = {"sense": "min", "coefficients": {x[f]: 1.0 for f in F}, "constant": 0}
    constraints = []
    for n in N:
        co = {x[f]: content[f, n] for f in F if content.get((f, n), 0.0) != 0.0}
        constraints.append({"name": f"nutrient_min[{n}]", "coefficients": co, "sense": ">=", "rhs": min_daily[n]})

    return {"variables": variables, "objective": objective, "constraints": constraints}
