def build_model():
    bonds = read_csv("data/bonds.csv")
    periods = read_csv("data/periods.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    now, fpar = par["now_year"], par["face_value_par"]
    I = [r["bond"] for r in bonds]
    T = [r["year"] for r in periods]
    price = {r["bond"]: float(r["price"]) / fpar for r in bonds}
    coupon = {r["bond"]: float(r["coupon"]) / fpar for r in bonds}
    mat = {r["bond"]: int(round(float(r["maturity"]) - now)) for r in bonds}
    liab = {r["year"]: float(r["liability"]) for r in periods}
    rf = {r["year"]: float(r["reinvestment_rate"]) for r in periods}

    tau = {t: k for k, t in enumerate(T)}
    F = {(t, i): (1.0 if tau[t] == mat[i] else 0.0) + (coupon[i] if 0 < tau[t] <= mat[i] else 0.0) for t in T for i in I}

    x = {i: f"x[{i}]" for i in I}
    sur = {t: f"surplus[{t}]" for t in T}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    variables += [{"name": sur[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables.append({"name": "v0", "type": "continuous", "lb": None, "ub": None})

    constraints = []
    for k, t in enumerate(T):
        co = {sur[t]: -1.0}
        for i in I:
            val = F[t, i] - (price[i] if k == 0 else 0.0)
            if val != 0.0:
                co[x[i]] = val
        if k == 0:
            co["v0"] = 1.0
        else:
            tp = T[k - 1]
            co[sur[tp]] = 1.0 + rf[tp]
        constraints.append({"name": f"CashFlowCon[{t}]", "coefficients": co, "sense": "=", "rhs": liab[t] if k > 0 else 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {"v0": 1.0}, "constant": 0.0},
        "constraints": constraints,
    }
