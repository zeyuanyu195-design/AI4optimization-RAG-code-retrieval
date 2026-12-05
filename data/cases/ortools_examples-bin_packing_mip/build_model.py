def build_model():
    item_rows = read_csv("data/items.csv")
    I = [r["item"] for r in item_rows]
    weight = {r["item"]: float(r["weight"]) for r in item_rows}
    B = [r["bin"] for r in read_csv("data/bins.csv")]
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    cap = params["bin_capacity"]

    x = {(i, j): f"x[{i},{j}]" for i in I for j in B}
    y = {j: f"y[{j}]" for j in B}

    variables = (
        [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in B]
        + [{"name": y[j], "type": "binary", "lb": 0, "ub": 1} for j in B]
    )
    objective = {"sense": "min", "coefficients": {y[j]: 1 for j in B}, "constant": 0}
    constraints = []
    for i in I:
        constraints.append({"name": f"item_pack[{i}]", "coefficients": {x[i, j]: 1 for j in B}, "sense": "=", "rhs": 1})
    for j in B:
        co = {x[i, j]: weight[i] for i in I}
        co[y[j]] = -cap
        constraints.append({"name": f"bin_cap[{j}]", "coefficients": co, "sense": "<=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
