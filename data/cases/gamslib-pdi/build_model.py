def build_model():
    fac = read_csv("data/facilities.csv")
    dcs = read_csv("data/distribution_centers.csv")
    czs = read_csv("data/customer_zones.csv")
    mos = read_csv("data/months.csv")
    fe = read_csv("data/first_echelon_costs.csv")
    se = read_csv("data/second_echelon_costs.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    P = [r["facility"] for r in fac]
    D = [r["center"] for r in dcs]
    C = [r["zone"] for r in czs]
    M = [r["month"] for r in mos]

    min_p = {r["facility"]: float(r["min_prod"]) for r in fac}
    max_p = {r["facility"]: float(r["max_prod"]) for r in fac}
    ovr_p = {r["facility"]: float(r["over_prod"]) for r in fac}
    pc0 = {r["facility"]: float(r["prod_cost"]) for r in fac}
    po0 = {r["facility"]: float(r["over_cost"]) for r in fac}

    max_inv = {r["center"]: float(r["max_invent"]) for r in dcs}
    hcost = {r["center"]: float(r["hold_cost"]) for r in dcs}

    min_d = {r["zone"]: float(r["min_demand"]) for r in czs}
    max_d = {r["zone"]: float(r["max_demand"]) for r in czs}
    rev = {r["zone"]: float(r["revenue"]) for r in czs}

    rfac = {r["month"]: float(r["revenue_factor"]) for r in mos}
    nadd = {r["month"]: float(r["normal_cost_add"]) for r in mos}
    oadd = {r["month"]: float(r["overtime_cost_add"]) for r in mos}

    fdec = {(r["facility"], r["center"]): float(r["unit_cost"]) for r in fe}
    sdec = {(r["center"], r["zone"]): float(r["unit_cost"]) for r in se}
    PD = list(fdec.keys())
    DC = list(sdec.keys())

    variables = []
    obj = {}
    for p, d in PD:
        for m in M:
            xn = f"x[{p},{d},{m}]"
            variables.append({"name": xn, "type": "continuous", "lb": 0, "ub": None})
            obj[xn] = -fdec[(p, d)]
    for d, c in DC:
        for m in M:
            yn = f"y[{d},{c},{m}]"
            variables.append({"name": yn, "type": "continuous", "lb": 0, "ub": None})
            obj[yn] = rfac[m] * rev[c] - sdec[(d, c)]
    for p in P:
        for m in M:
            pnn = f"pn[{p},{m}]"
            pon = f"po[{p},{m}]"
            variables.append({"name": pnn, "type": "continuous", "lb": min_p[p], "ub": max_p[p]})
            variables.append({"name": pon, "type": "continuous", "lb": 0, "ub": ovr_p[p]})
            obj[pnn] = -(pc0[p] + nadd[m])
            obj[pon] = -(po0[p] + oadd[m])
    for d in D:
        for m in M:
            hn = f"h[{d},{m}]"
            sn = f"s[{d},{m}]"
            slb = par["min_final_inventory"] if m == M[-1] else 0
            variables.append({"name": hn, "type": "continuous", "lb": 0, "ub": max_inv[d]})
            variables.append({"name": sn, "type": "continuous", "lb": slb, "ub": None})
            obj[sn] = -hcost[d]
    for c in C:
        variables.append({"name": f"dm[{c}]", "type": "continuous", "lb": min_d[c], "ub": max_d[c]})

    constraints = []
    for p in P:
        for m in M:
            coef = {f"pn[{p},{m}]": 1, f"po[{p},{m}]": 1}
            for pp, d in PD:
                if pp == p:
                    coef[f"x[{p},{d},{m}]"] = -1
            constraints.append({"name": f"pb[{p},{m}]", "coefficients": coef, "sense": "=", "rhs": 0})
    for d in D:
        for k, m in enumerate(M):
            coef = {f"h[{d},{m}]": 1}
            if k > 0:
                coef[f"s[{d},{M[k - 1]}]"] = -1
            for p, dd in PD:
                if dd == d:
                    coef[f"x[{p},{d},{m}]"] = -1
            constraints.append({"name": f"ib[{d},{m}]", "coefficients": coef, "sense": "=", "rhs": 0})
            coef_h = {f"s[{d},{m}]": 1, f"h[{d},{m}]": -1}
            for dd, c in DC:
                if dd == d:
                    coef_h[f"y[{d},{c},{m}]"] = 1
            constraints.append({"name": f"hb[{d},{m}]", "coefficients": coef_h, "sense": "=", "rhs": 0})
    for c in C:
        for m in M:
            coef = {f"dm[{c}]": -1}
            for d, cc in DC:
                if cc == c:
                    coef[f"y[{d},{c},{m}]"] = 1
            constraints.append({"name": f"db[{c},{m}]", "coefficients": coef, "sense": "=", "rhs": 0})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj, "constant": par["fixed_profit_offset"]},
        "constraints": constraints,
    }
