def build_model():
    acts = read_csv("data/activities.csv")
    prods = read_csv("data/products.csv")
    ios = read_csv("data/io_coefficients.csv")

    A = [r["activity"] for r in acts]
    P = [r["product"] for r in prods]
    cost = {r["activity"]: float(r["unit_cost"]) for r in acts}
    demand = {r["product"]: float(r["demand"]) for r in prods}
    io = {(r["product"], r["activity"]): float(r["output_per_unit"]) for r in ios}

    x = {j: f"Level[{j}]" for j in A}
    variables = [{"name": x[j], "type": "continuous", "lb": 0, "ub": None} for j in A]
    objective = {"sense": "min", "coefficients": {x[j]: cost[j] for j in A}, "constant": 0}
    constraints = [
        {
            "name": f"Demand[{i}]",
            "coefficients": {x[j]: io[(i, j)] for j in A if io.get((i, j), 0.0) != 0.0},
            "sense": ">=",
            "rhs": demand[i],
        }
        for i in P
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
