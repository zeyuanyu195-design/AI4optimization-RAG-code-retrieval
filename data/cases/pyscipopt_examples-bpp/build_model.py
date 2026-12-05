def build_model():
    items = read_csv("data/items.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    B = params["bin_capacity"]
    I = [r["item"] for r in items]
    s = {r["item"]: float(r["size"]) for r in items}

    remain = [B]
    for w in sorted([s[i] for i in I], reverse=True):
        for j, free in enumerate(remain):
            if free >= w:
                remain[j] -= w
                break
        else:
            remain.append(B - w)
    J = list(range(len(remain)))

    x = {(i, j): f"x[{i},{j}]" for i in I for j in J}
    y = {j: f"y[{j}]" for j in J}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in J]
    variables += [{"name": y[j], "type": "binary", "lb": 0, "ub": 1} for j in J]

    objective = {"sense": "min", "coefficients": {y[j]: 1 for j in J}, "constant": 0}

    constraints = []
    for i in I:
        constraints.append({"name": f"assign[{i}]", "coefficients": {x[i, j]: 1 for j in J}, "sense": "=", "rhs": 1})
    for j in J:
        co = {x[i, j]: s[i] for i in I}
        co[y[j]] = -B
        constraints.append({"name": f"cap[{j}]", "coefficients": co, "sense": "<=", "rhs": 0})
        for i in I:
            constraints.append({"name": f"strong[{i},{j}]", "coefficients": {x[i, j]: 1, y[j]: -1}, "sense": "<=", "rhs": 0})
    for j in J[:-1]:
        constraints.append({"name": f"tiebrk[{j}]", "coefficients": {y[j]: 1, y[j + 1]: -1}, "sense": ">=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
