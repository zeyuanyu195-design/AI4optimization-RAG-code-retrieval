def build_model():
    bonds = read_csv("data/bonds.csv")
    periods = read_csv("data/periods.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    now, fpar = par["now_year"], par["face_value_par"]
    spread, lot = par["borrowing_spread"], par["lot_size"]
    fc, vc = par["fixed_cost"], par["variable_cost"]

    I = [r["bond"] for r in bonds]
    T = [r["year"] for r in periods]
    price = {r["bond"]: float(r["price"]) / fpar for r in bonds}
    coupon = {r["bond"]: float(r["coupon"]) / fpar for r in bonds}
    mat = {r["bond"]: int(round(float(r["maturity"]) - now)) for r in bonds}
    liab = {r["year"]: float(r["liability"]) for r in periods}
    rf = {r["year"]: float(r["reinvestment_rate"]) for r in periods}

    tau = {t: k for k, t in enumerate(T)}
    H = len(T) - 1
    TB = [t for t in T if tau[t] < H]
    F = {(t, i): (1.0 if tau[t] == mat[i] else 0.0) + (coupon[i] if 0 < tau[t] <= mat[i] else 0.0) for t in T for i in I}

    tot_liab = sum(liab[t] for t in T)
    yup = {}
    for i in I:
        q = tot_liab / price[i] / lot
        yup[i] = int(q) + (1 if q > int(q) else 0)
    xup = {i: lot * yup[i] for i in I}

    x = {i: f"x[{i}]" for i in I}
    Y = {i: f"Y[{i}]" for i in I}
    Z = {i: f"Z[{i}]" for i in I}
    sur = {t: f"surplus[{t}]" for t in T}
    bor = {t: f"borrow[{t}]" for t in TB}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": xup[i]} for i in I]
    variables += [{"name": Y[i], "type": "integer", "lb": 0, "ub": yup[i]} for i in I]
    variables += [{"name": Z[i], "type": "binary", "lb": 0, "ub": 1} for i in I]
    variables += [{"name": sur[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables += [{"name": bor[t], "type": "continuous", "lb": 0, "ub": None} for t in TB]
    for nm in ("v0", "TransCosts", "TotalCost"):
        variables.append({"name": nm, "type": "continuous", "lb": None, "ub": None})

    constraints = []
    for k, t in enumerate(T):
        co = {sur[t]: -1.0}
        for i in I:
            val = F[t, i] - (price[i] if k == 0 else 0.0)
            if val != 0.0:
                co[x[i]] = val
        if k == 0:
            co["v0"] = 1.0
        if k < H:
            co[bor[t]] = 1.0
        if k > 0:
            tp = T[k - 1]
            co[sur[tp]] = 1.0 + rf[tp]
            co[bor[tp]] = -(1.0 + rf[tp] + spread)
        constraints.append({"name": f"CashFlowCon[{t}]", "coefficients": co, "sense": "=", "rhs": liab[t] if k > 0 else 0.0})

    for i in I:
        constraints.append({"name": f"EvenLot[{i}]", "coefficients": {x[i]: 1.0, Y[i]: -lot}, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"UpBounds[{i}]", "coefficients": {x[i]: 1.0, Z[i]: -xup[i]}, "sense": "<=", "rhs": 0.0})

    tr_co = {"TransCosts": 1.0}
    for i in I:
        tr_co[Z[i]] = -fc
        tr_co[x[i]] = -vc
    constraints.append({"name": "TransDef", "coefficients": tr_co, "sense": "=", "rhs": 0.0})
    constraints.append({"name": "CostDef", "coefficients": {"TotalCost": 1.0, "v0": -1.0, "TransCosts": -1.0}, "sense": "=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {"TotalCost": 1.0}, "constant": 0.0},
        "constraints": constraints,
    }
