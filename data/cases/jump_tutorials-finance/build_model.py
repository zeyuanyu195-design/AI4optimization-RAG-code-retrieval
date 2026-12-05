def build_model():
    months = read_csv("data/months.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    lim = params["credit_line_limit_thousand"]
    rc = params["credit_interest_rate_monthly"]
    rp = params["paper_interest_rate_total"]
    term = int(params["paper_term_months"])
    ri = params["investment_interest_rate_monthly"]
    rows = sorted([(int(r["month_index"]), float(r["net_cash_flow_thousand"])) for r in months])
    T = [t for (t, cf) in rows]
    cf = {t: c for (t, c) in rows}
    last = T[-1]
    U = [t for t in T if t < last]
    V = [t for t in T if t + term <= last]
    u = {t: f"u[{t}]" for t in U}
    v = {t: f"v[{t}]" for t in V}
    w = {t: f"w[{t}]" for t in U}

    variables = [{"name": u[t], "type": "continuous", "lb": 0, "ub": lim} for t in U]
    variables += [{"name": v[t], "type": "continuous", "lb": 0, "ub": None} for t in V]
    variables += [{"name": w[t], "type": "continuous", "lb": 0, "ub": None} for t in U]
    variables.append({"name": "m", "type": "continuous", "lb": None, "ub": None})
    objective = {"sense": "max", "coefficients": {"m": 1}, "constant": 0}
    constraints = []
    for t in T:
        c = {}
        if t in u:
            c[u[t]] = 1
            c[w[t]] = -1
        if t in v:
            c[v[t]] = 1
        if t - 1 in u:
            c[u[t - 1]] = -(1 + rc)
            c[w[t - 1]] = 1 + ri
        if t - term in v:
            c[v[t - term]] = -(1 + rp)
        if t == last:
            c["m"] = -1
        constraints.append({"name": f"cash_balance[{t}]", "coefficients": c, "sense": "=", "rhs": -cf[t]})
    return {"variables": variables, "objective": objective, "constraints": constraints}
