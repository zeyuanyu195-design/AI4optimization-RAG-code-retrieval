def build_model():
    items = read_csv("data/items.csv")
    dims = read_csv("data/dimensions.csv")
    weights = read_csv("data/weights.csv")

    J = [r["item"] for r in items]
    I = [r["dimension"] for r in dims]
    v = {r["item"]: float(r["value"]) for r in items}
    b = {r["dimension"]: float(r["capacity"]) for r in dims}
    a = {(r["dimension"], r["item"]): float(r["weight"]) for r in weights}
    x = {j: f"x[{j}]" for j in J}

    variables = [{"name": x[j], "type": "binary", "lb": 0, "ub": 1} for j in J]
    objective = {"sense": "max", "coefficients": {x[j]: v[j] for j in J}, "constant": 0}
    constraints = [
        {
            "name": f"capacity[{i}]",
            "coefficients": {x[j]: a[i, j] for j in J},
            "sense": "<=",
            "rhs": b[i],
        }
        for i in I
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
