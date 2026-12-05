def build_model():
    per_rows = read_csv("data/periods.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    T = [r["period"] for r in per_rows]
    dem = {r["period"]: float(r["demand"]) for r in per_rows}
    f_cost = params["setup_cost"]
    p_cost = params["production_cost"]
    h_cost = params["holding_cost"]
    s0 = params["initial_stock"]

    nT = len(T)
    M = {
        t: sum(dem[T[k]] - (s0 if idx == 0 else 0.0) for k in range(idx, nT))
        for idx, t in enumerate(T)
    }
    h = {t: (h_cost if idx < nT - 1 else h_cost / 2.0) for idx, t in enumerate(T)}

    x = {t: f"x[{t}]" for t in T}
    s = {t: f"s[{t}]" for t in T}
    y = {t: f"y[{t}]" for t in T}

    variables = [{"name": x[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables.extend([{"name": s[t], "type": "continuous", "lb": 0, "ub": None} for t in T])
    variables.extend([{"name": y[t], "type": "binary", "lb": 0, "ub": 1} for t in T])

    obj_coeffs = {}
    for t in T:
        obj_coeffs[y[t]] = f_cost
        obj_coeffs[x[t]] = p_cost
        obj_coeffs[s[t]] = h[t]
    objective = {"sense": "min", "coefficients": obj_coeffs, "constant": 0}

    constraints = []
    for t in T:
        constraints.append({
            "name": f"Production[{t}]",
            "coefficients": {x[t]: 1.0, y[t]: -M[t]},
            "sense": "<=",
            "rhs": 0.0,
        })
    for idx, t in enumerate(T):
        if idx == 0:
            constraints.append({
                "name": f"Balance[{t}]",
                "coefficients": {x[t]: 1.0, s[t]: -1.0},
                "sense": "=",
                "rhs": dem[t] - s0,
            })
        else:
            prev_t = T[idx - 1]
            constraints.append({
                "name": f"Balance[{t}]",
                "coefficients": {s[prev_t]: 1.0, x[t]: 1.0, s[t]: -1.0},
                "sense": "=",
                "rhs": dem[t],
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
