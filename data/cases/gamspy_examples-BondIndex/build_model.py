def build_model():
    cu, bo, sc, fx, bs, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("currencies", "bonds", "scenarios", "exchange_rates_1", "bond_scenarios", "parameters")]
    par = {k: float(v) for k, v in pa}
    e0 = {j: float(r) for j, r, _ in cu}
    lim = {j: t == "1" for j, _, t in cu}
    I, jc, p0, a0, h0 = [], {}, {}, {}, {}
    for b, j, p, a, h in bo:
        I.append(b)
        jc[b], p0[b], a0[b], h0[b] = j, float(p), float(a), float(h)
    L, pr, rv, ix = [], {}, {}, {}
    for l, q, r, u in sc:
        L.append(l)
        pr[l], rv[l], ix[l] = float(q), float(r), float(u)
    e1 = {(j, l): float(v) for j, l, v in fx}
    tb = par["buy_transaction_cost"]
    ts = par["sell_transaction_cost"]
    ci = par["cash_infusion"]
    ep = par["eps_tolerance"]
    ub = par["max_holding_fraction"]
    cl = par["restricted_currency_trade_limit"]
    iv = ci + sum(e0[jc[i]] * h0[i] * (p0[i] + a0[i]) for i in I)

    X = {i: f"X0[{i}]" for i in I}
    Y = {i: f"Y0[{i}]" for i in I}
    Z = {i: f"Z0[{i}]" for i in I}
    FC = {l: f"FinalCash[{l}]" for l in L}
    C = "continuous"

    variables = [{"name": X[i], "type": C, "lb": 0, "ub": cl / p0[i] if lim[jc[i]] else None} for i in I]
    variables += [{"name": Y[i], "type": C, "lb": 0, "ub": cl / p0[i] if lim[jc[i]] else None} for i in I]
    variables += [{"name": Z[i], "type": C, "lb": 0, "ub": iv / e0[jc[i]] / p0[i] * ub} for i in I]
    variables.append({"name": "Cash", "type": C, "lb": 0, "ub": None})
    variables += [{"name": FC[l], "type": C, "lb": 0, "ub": None} for l in L]

    objective = {
        "sense": "max",
        "coefficients": {FC[l]: 1000.0 * pr[l] / iv for l in L},
        "constant": -1000.0 * sum(pr[l] for l in L),
    }

    cash_co = {"Cash": 1.0}
    for i in I:
        cash_co[X[i]] = e0[jc[i]] * p0[i] * (1.0 + tb)
        cash_co[Y[i]] = -e0[jc[i]] * p0[i] * (1.0 - ts)
    constraints = [{"name": "cash_balance", "coefficients": cash_co, "sense": "=", "rhs": ci}]

    for i in I:
        constraints.append({"name": f"inv[{i}]", "coefficients": {Y[i]: 1.0, Z[i]: 1.0, X[i]: -1.0}, "sense": "=", "rhs": h0[i]})

    fc_co = {l: {"Cash": rv[l], FC[l]: -1.0} for l in L}
    for b, l, p1, ou, a1 in bs:
        v = e1[jc[b], l] * (float(a1) + float(ou) * float(p1) * (1.0 - ts))
        if v:
            fc_co[l][Z[b]] = v

    for l in L:
        constraints.append({"name": f"final_cash[{l}]", "coefficients": fc_co[l], "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"mad[{l}]", "coefficients": {FC[l]: 1.0 / iv}, "sense": ">=", "rhs": 1.0 + ix[l] - ep})

    return {"variables": variables, "objective": objective, "constraints": constraints}
