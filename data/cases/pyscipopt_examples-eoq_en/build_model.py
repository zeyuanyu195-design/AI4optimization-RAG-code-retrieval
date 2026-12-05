def build_model():
    items = read_csv("data/items.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    W = params["weight_capacity"]
    a0, aK = params["cycle_time_lb"], params["cycle_time_ub"]
    K = int(params["num_breakpoints"])
    delta = (aK - a0) / K

    I = [r["item"] for r in items]
    F = {r["item"]: float(r["ordering_cost"]) for r in items}
    h = {r["item"]: float(r["holding_cost"]) for r in items}
    d = {r["item"]: float(r["demand"]) for r in items}
    u = {r["item"]: float(r["unit_weight"]) for r in items}

    KS = list(range(K))
    T = {k: a0 + delta * k for k in KS}
    b = {(i, k): F[i] / T[k] + 0.5 * h[i] * d[i] * T[k] for i in I for k in KS}

    x = {i: f"x[{i}]" for i in I}
    c = {i: f"c[{i}]" for i in I}
    lam = {(i, k): f"w[{i},{k}]" for i in I for k in KS}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    variables += [{"name": c[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    variables += [{"name": lam[i, k], "type": "continuous", "lb": 0, "ub": 1} for i in I for k in KS]

    objective = {"sense": "min", "coefficients": {c[i]: 1 for i in I}, "constant": 0}

    constraints = []
    for i in I:
        constraints.append({"name": f"conv[{i}]", "coefficients": {lam[i, k]: 1 for k in KS}, "sense": "=", "rhs": 1})
        cx = {lam[i, k]: T[k] for k in KS}
        cx[x[i]] = -1
        constraints.append({"name": f"xdef[{i}]", "coefficients": cx, "sense": "=", "rhs": 0})
        cc = {lam[i, k]: b[i, k] for k in KS}
        cc[c[i]] = -1
        constraints.append({"name": f"cdef[{i}]", "coefficients": cc, "sense": "=", "rhs": 0})

    constraints.append({"name": "weight_cap", "coefficients": {x[i]: u[i] * d[i] for i in I}, "sense": "<=", "rhs": W})

    return {"variables": variables, "objective": objective, "constraints": constraints}
