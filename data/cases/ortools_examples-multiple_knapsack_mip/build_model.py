def build_model():
    item_rows = read_csv("data/items.csv")
    I = [r["item"] for r in item_rows]
    weight = {r["item"]: float(r["weight"]) for r in item_rows}
    value = {r["item"]: float(r["value"]) for r in item_rows}
    bin_rows = read_csv("data/bins.csv")
    B = [r["bin"] for r in bin_rows]
    cap = {r["bin"]: float(r["capacity"]) for r in bin_rows}

    x = {(i, b): f"x[{i},{b}]" for i in I for b in B}
    variables = [{"name": x[i, b], "type": "binary", "lb": 0, "ub": 1} for i in I for b in B]
    objective = {"sense": "max", "coefficients": {x[i, b]: value[i] for i in I for b in B}, "constant": 0}
    constraints = []
    for i in I:
        constraints.append({"name": f"item_once[{i}]", "coefficients": {x[i, b]: 1 for b in B}, "sense": "<=", "rhs": 1})
    for b in B:
        constraints.append({"name": f"bin_cap[{b}]", "coefficients": {x[i, b]: weight[i] for i in I}, "sense": "<=", "rhs": cap[b]})

    return {"variables": variables, "objective": objective, "constraints": constraints}
