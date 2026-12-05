def build_model():
    bonds = read_csv("data/bonds.csv")
    periods = read_csv("data/periods.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    now = par["current_year"]
    E = 2.718281828459045

    I = [r["bond"] for r in bonds]
    coupon = {r["bond"]: float(r["coupon"]) / 100.0 for r in bonds}
    mat = {r["bond"]: float(r["maturity_year"]) - now for r in bonds}
    yld = {r["bond"]: float(r["yield_rate"]) for r in bonds}

    T = [r["year"] for r in periods]
    liab = {r["year"]: float(r["liability"]) for r in periods}
    spot = {r["year"]: float(r["spot_rate"]) for r in periods}
    tau = {t: float(h) for h, t in enumerate(T)}
    disc = {t: E ** (-spot[t] * tau[t]) for t in T}

    F = {(t, i): (1.0 if tau[t] == mat[i] else 0.0) + (coupon[i] if 0.0 < tau[t] <= mat[i] else 0.0) for t in T for i in I}

    pv = {i: sum(F[t, i] * disc[t] for t in T) for i in I}
    dur_pv = {i: sum(tau[t] * F[t, i] * disc[t] for t in T) for i in I}
    conv_pv = {i: sum((tau[t] ** 2) * F[t, i] * disc[t] for t in T) for i in I}

    pv_l = sum(liab[t] * disc[t] for t in T)
    dur_pv_l = sum(tau[t] * liab[t] * disc[t] for t in T)
    conv_pv_l = sum((tau[t] ** 2) * liab[t] * disc[t] for t in T)

    x = {i: f"x[{i}]" for i in I}
    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    objective = {"sense": "max", "coefficients": {x[i]: (dur_pv[i] * yld[i]) / dur_pv_l for i in I}, "constant": 0.0}
    constraints = [
        {"name": "PresentValueMatch", "coefficients": {x[i]: pv[i] for i in I}, "sense": "=", "rhs": pv_l},
        {"name": "DurationMatch", "coefficients": {x[i]: dur_pv[i] for i in I}, "sense": "=", "rhs": dur_pv_l},
        {"name": "ConvexityMatch", "coefficients": {x[i]: conv_pv[i] for i in I}, "sense": ">=", "rhs": conv_pv_l},
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
