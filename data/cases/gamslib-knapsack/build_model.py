def build_model():
    items = read_csv("data/items.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [r["item"] for r in items]
    profit = {r["item"]: float(r["profit"]) for r in items}
    weight = {r["item"]: float(r["weight"]) for r in items}
    cap = params["capacity"]

    x = {i: f"x[{i}]" for i in I}
    variables = [{"name": x[i], "type": "binary", "lb": 0, "ub": 1} for i in I]
    objective = {"sense": "max", "coefficients": {x[i]: profit[i] for i in I}, "constant": 0.0}
    constraints = [{"name": "cap_restr", "coefficients": {x[i]: weight[i] for i in I}, "sense": "<=", "rhs": cap}]

    return {"variables": variables, "objective": objective, "constraints": constraints}
