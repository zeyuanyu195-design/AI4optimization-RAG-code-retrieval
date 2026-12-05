def build_model():
    bonds = read_csv("data/bonds.csv")
    periods = read_csv("data/periods.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    now, spread, budget = par["current_year"], par["borrowing_spread"], par["initial_budget"]

    I = [r["bond"] for r in bonds]
    price = {r["bond"]: float(r["price"]) / 100.0 for r in bonds}
    coupon = {r["bond"]: float(r["coupon"]) / 100.0 for r in bonds}
    mat = {r["bond"]: float(r["maturity_year"]) - now for r in bonds}

    T = [r["year"] for r in periods]
    liab = {r["year"]: float(r["liability"]) for r in periods}
    rf = {r["year"]: float(r["reinvestment_rate"]) for r in periods}
    tau = {t: h for h, t in enumerate(T)}
    H = len(T) - 1
    TA = T[:-1]

    F = {(t, i): (1.0 if tau[t] == mat[i] else 0.0) + (coupon[i] if 0 < tau[t] <= mat[i] else 0.0) for t in T for i in I}

    x = {i: f"x[{i}]" for i in I}
    u = {t: f"surplus[{t}]" for t in TA}
    v = {t: f"borrow[{t}]" for t in TA}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    variables += [{"name": u[t], "type": "continuous", "lb": 0, "ub": None} for t in TA]
    variables += [{"name": v[t], "type": "continuous", "lb": 0, "ub": None} for t in TA]
    variables.append({"name": "HorizonRet", "type": "continuous", "lb": None, "ub": None})

    constraints = []
    for h, t in enumerate(T):
        c = {}
        for i in I:
            val = F[t, i] - (price[i] if h == 0 else 0.0)
            if val != 0.0:
                c[x[i]] = val
        if h < H:
            c[v[t]] = 1.0
            c[u[t]] = -1.0
        if h > 0:
            tp = T[h - 1]
            c[u[tp]] = 1.0 + rf[tp]
            c[v[tp]] = -(1.0 + rf[tp] + spread)
        if h == H:
            c["HorizonRet"] = -1.0
        rhs = -budget if h == 0 else liab[t]
        constraints.append({"name": f"CashFlowCon[{t}]", "coefficients": c, "sense": "=", "rhs": rhs})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": {"HorizonRet": 1.0}, "constant": 0.0},
        "constraints": constraints,
    }
