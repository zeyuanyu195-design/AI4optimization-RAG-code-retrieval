def build_model():
    bond_rows = read_csv("data/bonds.csv")
    curr_rows = read_csv("data/currencies.csv")
    scen_rows = read_csv("data/scenarios.csv")
    bp_rows = read_csv("data/bond_prices.csv")
    fx_rows = read_csv("data/exchange_rates.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    B = [r["bond"] for r in bond_rows]
    curr = {r["bond"]: r["currency"] for r in bond_rows}
    bp0 = {r["bond"]: float(r["initial_price"]) for r in bond_rows}
    fx0 = {r["currency"]: float(r["initial_exchange_rate"]) for r in curr_rows}
    S = [r["scenario"] for r in scen_rows]
    bp1 = {(r["scenario"], r["bond"]): float(r["final_price"]) for r in bp_rows}
    fx1 = {(r["scenario"], r["currency"]): float(r["final_exchange_rate"]) for r in fx_rows}

    fwd = {"DEM": par["usd_dem_forward_rate"], "CHF": par["usd_chf_forward_rate"]}
    mu = par["target_return"]
    pr = 1.0 / len(S)

    fx_ret = {(l, e): (fx1[l, e] - fx0[e]) / fx0[e] for l in S for e in fx0}
    U, H = {}, {}
    for l in S:
        for i in B:
            br = (bp1[l, i] - bp0[i]) / bp0[i]
            ci = curr[i]
            U[l, i] = br if ci == "USD" else br + fx_ret[l, ci]
            H[l, i] = 0.0 if ci == "USD" else br + fwd[ci]

    EU = {i: sum(pr * U[s, i] for s in S) for i in B}
    EH = {i: sum(pr * H[s, i] for s in S) for i in B}

    h = {i: f"h[{i}]" for i in B}
    u = {i: f"u[{i}]" for i in B}
    y = {l: f"y[{l}]" for l in S}

    variables = [{"name": h[i], "type": "continuous", "lb": 0.0, "ub": None} for i in B]
    variables.extend([{"name": u[i], "type": "continuous", "lb": 0.0, "ub": None} for i in B])
    variables.extend([{"name": y[l], "type": "continuous", "lb": 0.0, "ub": None} for l in S])

    obj = {y[l]: pr for l in S}
    ret_co = {}
    norm_co = {}
    for i in B:
        if EU[i] != 0.0:
            ret_co[u[i]] = EU[i]
        if EH[i] != 0.0:
            ret_co[h[i]] = EH[i]
        norm_co[h[i]] = 1.0
        norm_co[u[i]] = 1.0

    constraints = [
        {"name": "ReturnCon", "coefficients": ret_co, "sense": ">=", "rhs": mu},
        {"name": "NormalCon", "coefficients": norm_co, "sense": "=", "rhs": 1.0},
    ]

    for l in S:
        pos_co = {y[l]: 1.0}
        neg_co = {y[l]: 1.0}
        for i in B:
            du = U[l, i] - EU[i]
            dh = H[l, i] - EH[i]
            if du != 0.0:
                pos_co[u[i]] = -du
                neg_co[u[i]] = du
            if dh != 0.0:
                pos_co[h[i]] = -dh
                neg_co[h[i]] = dh
        constraints.append({"name": f"yPosDef[{l}]", "coefficients": pos_co, "sense": ">=", "rhs": 0.0})
        constraints.append({"name": f"yNegDef[{l}]", "coefficients": neg_co, "sense": ">=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
