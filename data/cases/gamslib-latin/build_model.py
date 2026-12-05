def build_model():
    S = [r["square"] for r in read_csv("data/squares.csv")]
    K = [r["row"] for r in read_csv("data/rows.csv")]
    L = [r["column"] for r in read_csv("data/columns.csv")]
    V = [r["value"] for r in read_csv("data/values.csv")]
    fixed = read_csv("data/fixed_cells.csv")

    y = {(s, v, k, l): f"y[{s},{v},{k},{l}]" for s in S for v in V for k in K for l in L}
    variables = [{"name": y[idx], "type": "binary", "lb": 0, "ub": 1} for idx in y]
    obj = {y[idx]: 1 for idx in y}

    constraints = []
    for s in S:
        for k in K:
            for l in L:
                constraints.append({"name": f"cell[{s},{k},{l}]", "coefficients": {y[s, v, k, l]: 1 for v in V}, "sense": "=", "rhs": 1})
        for v in V:
            for l in L:
                constraints.append({"name": f"col[{s},{v},{l}]", "coefficients": {y[s, v, k, l]: 1 for k in K}, "sense": "=", "rhs": 1})
            for k in K:
                constraints.append({"name": f"row[{s},{v},{k}]", "coefficients": {y[s, v, k, l]: 1 for l in L}, "sense": "=", "rhs": 1})
    for v in V:
        for k in K:
            for l in L:
                constraints.append({"name": f"diff[{v},{k},{l}]", "coefficients": {y[s, v, k, l]: 1 for s in S}, "sense": "<=", "rhs": 1})
    for r in fixed:
        s, v, k, l = r["square"], r["value"], r["row"], r["column"]
        constraints.append({"name": f"fix[{s},{v},{k},{l}]", "coefficients": {y[s, v, k, l]: 1}, "sense": "=", "rhs": 1})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
