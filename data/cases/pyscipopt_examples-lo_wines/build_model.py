def build_model():
    grapes = read_csv("data/grapes.csv")
    blends = read_csv("data/blends.csv")
    usage = read_csv("data/grape_usage.csv")
    I = [r["grape"] for r in grapes]
    J = [r["blend"] for r in blends]
    inv = {r["grape"]: float(r["inventory"]) for r in grapes}
    prof = {r["blend"]: float(r["profit"]) for r in blends}
    use = {(r["grape"], r["blend"]): float(r["usage"]) for r in usage}
    x = {j: f"x[{j}]" for j in J}

    variables = [{"name": x[j], "type": "continuous", "lb": 0, "ub": None} for j in J]
    objective = {"sense": "max", "coefficients": {x[j]: prof[j] for j in J}, "constant": 0}
    constraints = [
        {
            "name": f"use[{i}]",
            "coefficients": {x[j]: use[i, j] for j in J if use[i, j] != 0},
            "sense": "<=",
            "rhs": inv[i],
        }
        for i in I
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
