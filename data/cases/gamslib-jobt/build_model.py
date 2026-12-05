def build_model():
    p_rows = read_csv("data/periods.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    T = [r["period"] for r in p_rows]
    dem = {r["period"]: float(r["demand"]) for r in p_rows}
    si = {r["period"]: float(r["initial_stock"]) for r in p_rows}
    wi = {r["period"]: float(r["initial_workers"]) for r in p_rows}
    sf = {r["period"]: float(r["firing_salary"]) for r in p_rows}

    rho = params["worker_productivity"]
    alpha = params["trainer_capability"]
    wage = params["weekly_wage"]
    c_store = params["storage_cost"]
    c_unmet = params["unmet_demand_penalty"]

    p = {t: f"p[{t}]" for t in T}
    s = {t: f"s[{t}]" for t in T}
    u = {t: f"u[{t}]" for t in T}
    w = {t: f"w[{t}]" for t in T}
    h = {t: f"h[{t}]" for t in T}
    f = {t: f"f[{t}]" for t in T}

    variables = []
    for var_map in (p, s, u, w, h, f):
        for t in T:
            variables.append({"name": var_map[t], "type": "continuous", "lb": 0, "ub": None})

    obj_coeff = {}
    for t in T:
        obj_coeff[s[t]] = c_store
        obj_coeff[u[t]] = c_unmet
        obj_coeff[w[t]] = wage + sf[t]

    constraints = []
    for idx, t in enumerate(T):
        cb_coeffs = {s[t]: 1.0, p[t]: -1.0, u[t]: -1.0}
        if idx > 0:
            prev_t = T[idx - 1]
            cb_coeffs[s[prev_t]] = -1.0
            cb_coeffs[u[prev_t]] = 1.0
        constraints.append({"name": f"cb[{t}]", "coefficients": cb_coeffs, "sense": "=", "rhs": si[t] - dem[t]})

        wb_coeffs = {w[t]: 1.0, h[t]: -1.0, f[t]: 1.0}
        if idx > 0:
            wb_coeffs[w[T[idx - 1]]] = -1.0
        constraints.append({"name": f"wb[{t}]", "coefficients": wb_coeffs, "sense": "=", "rhs": wi[t]})

        wd_coeffs = {w[t]: 1.0, p[t]: -1.0 / rho, h[t]: -(1.0 + 1.0 / alpha)}
        constraints.append({"name": f"wd[{t}]", "coefficients": wd_coeffs, "sense": ">=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
