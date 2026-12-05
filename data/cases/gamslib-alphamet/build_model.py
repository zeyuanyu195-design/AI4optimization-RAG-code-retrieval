def build_model():
    letter_rows = read_csv("data/letters.csv")
    slice_rows = read_csv("data/slices.csv")
    lhs_rows = read_csv("data/lhs_counts.csv")
    rhs_rows = read_csv("data/rhs_counts.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    radix = params["radix"]
    vmin = params["min_leading_value"]
    I = [r["letter"] for r in letter_rows]
    L = [r["letter"] for r in letter_rows if r["is_leading"] == "1"]
    K = [r["slice"] for r in slice_rows]
    KP = K[:-1]

    lhs = {(r["slice"], r["letter"]): float(r["count"]) for r in lhs_rows}
    rhs = {(r["letter"], r["slice"]): float(r["count"]) for r in rhs_rows}

    x = {(i, j): f"x[{i},{j}]" for i in I for j in I}
    y = {i: f"y[{i}]" for i in I}
    c = {k: f"c[{k}]" for k in KP}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    variables += [{"name": y[i], "type": "continuous", "lb": None, "ub": None} for i in I]
    variables += [{"name": c[k], "type": "integer", "lb": 0, "ub": None} for k in KP]

    objective = {"sense": "min", "coefficients": {c[k]: 1.0 for k in KP}, "constant": 0}
    constraints = []

    nK = len(K)
    for q, k in enumerate(K):
        coef = {}
        if q > 0:
            coef[c[K[q - 1]]] = 1.0
        if q < nK - 1:
            coef[c[k]] = -radix
        for i in I:
            net = lhs.get((k, i), 0.0) - rhs.get((i, k), 0.0)
            if net != 0.0:
                coef[y[i]] = net
        constraints.append({"name": f"eq[{k}]", "coefficients": coef, "sense": "=", "rhs": 0.0})

    for i in I:
        coef = {x[i, j]: -float(idx) for idx, j in enumerate(I)}
        coef[y[i]] = 1.0
        constraints.append({"name": f"ydef[{i}]", "coefficients": coef, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"x1[{i}]", "coefficients": {x[i, j]: 1.0 for j in I}, "sense": "=", "rhs": 1.0})

    for j in I:
        constraints.append({"name": f"x2[{j}]", "coefficients": {x[i, j]: 1.0 for i in I}, "sense": "=", "rhs": 1.0})

    for i in L:
        constraints.append({"name": f"ld[{i}]", "coefficients": {y[i]: 1.0}, "sense": ">=", "rhs": vmin})

    return {"variables": variables, "objective": objective, "constraints": constraints}
