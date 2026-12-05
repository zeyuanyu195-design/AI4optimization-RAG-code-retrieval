def build_model():
    it_rows = read_csv("data/items.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [int(r["item"]) for r in it_rows]
    w = {int(r["item"]): float(r["size"]) for r in it_rows}
    b = {int(r["item"]): float(r["demand"]) for r in it_rows}
    n = int(par["max_bars"])
    L = par["bar_length"]
    J = list(range(n))

    x = {(i, j): f"x[{i},{j}]" for i in I for j in J}
    y = {j: f"y[{j}]" for j in J}

    variables = [{"name": x[i, j], "type": "integer", "lb": 0, "ub": None} for i in I for j in J]
    variables += [{"name": y[j], "type": "binary", "lb": 0, "ub": 1} for j in J]
    obj = {y[j]: 1.0 for j in J}

    rows = []
    for i in I:
        rows.append(({x[i, j]: 1.0 for j in J}, ">=", b[i]))
    for j in J:
        co = {x[i, j]: w[i] for i in I}
        co[y[j]] = -L
        rows.append((co, "<=", 0.0))
    for j in J[1:]:
        rows.append(({y[j - 1]: 1.0, y[j]: -1.0}, ">=", 0.0))

    constraints = [{"name": f"c{idx}", "coefficients": co, "sense": sn, "rhs": rh} for idx, (co, sn, rh) in enumerate(rows)]
    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
