def build_model():
    cm = read_csv("data/commodities.csv")
    pl = read_csv("data/plants.csv")
    dm = read_csv("data/demand.csv")
    rd = read_csv("data/road_distances.csv")
    io = read_csv("data/io_coefficients.csv")
    cu = read_csv("data/capacity_utilization.csv")
    dc = read_csv("data/design_capacity.csv")
    ex = read_csv("data/process_exclusions.csv")
    dp = read_csv("data/domestic_prices.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    df, er, ut = par["days_factor"], par["exchange_rate"], par["utilization"]
    rf, rk, bf, bk = par["road_fixed_le"], par["road_per_km_le"], par["barge_fixed_le"], par["barge_per_km_le"]

    C = [r["commodity"] for r in cm]
    CF = [r["commodity"] for r in cm if r["is_final"] == "1"]
    CR = [r["commodity"] for r in cm if r["is_raw"] == "1"]
    pv = {r["commodity"]: float(r["import_price_usd"]) for r in cm if float(r["import_price_usd"]) > 0}
    pmisc = {r["commodity"]: float(r["misc_cost_le"]) for r in cm if float(r["misc_cost_le"]) > 0}

    I = [r["plant"] for r in pl]
    mur = {}
    for r in pl:
        i, bg, rdk = r["plant"], float(r["barge_km"]), float(r["road_km"])
        mur[i] = (bf + bk * bg if bg else 0.0) + (rf + rk * rdk if rdk else 0.0)

    J = list({r["region"]: 1 for r in dm})
    cf75 = {(r["region"], r["commodity"]): float(r["demand_ktpy"]) for r in dm}
    road = {(r["region"], r["origin"]): float(r["distance_km"]) for r in rd}
    muf = {(i, j): (rf + rk * road[j, i] if (j, i) in road else 0.0) for i in I for j in J}
    mufv = {j: (rf + rk * road[j, "abu-kir"] if (j, "abu-kir") in road else 0.0) for j in J}

    P = list({r["process"]: 1 for r in cu})
    M = list({r["unit"]: 1 for r in cu})
    a = {(r["commodity"], r["process"]): float(r["coeff"]) for r in io}
    b = {(r["unit"], r["process"]): float(r["coeff"]) for r in cu}
    k = {(r["unit"], r["plant"]): df * float(r["capacity_tpd"]) for r in dc}
    excl = {(r["process"], r["plant"]) for r in ex}

    pd = {(r["plant"], r["commodity"]): float(r["price_le"]) for r in dp}
    for i in I:
        for c in CR:
            if c in pmisc:
                pd[i, c] = pmisc[c]

    mpos = set(k)
    ppos = {(p, i) for p in P for i in I if (p, i) not in excl and all((m, i) in mpos for m in M if b.get((m, p), 0) != 0)}
    cposp = {(c, i) for c in C for i in I if any(a.get((c, p), 0) > 0 for p in P if (p, i) in ppos)}
    cposn = {(c, i) for c in C for i in I if any(a.get((c, p), 0) < 0 for p in P if (p, i) in ppos)}
    cposd = {(c, i) for c in CR for i in I if (c, i) in cposn and pd.get((i, c), 0) != 0}
    cposr = {(c, i) for c in CR for i in I if (c, i) in cposn and c in pv}

    vs = [(f"z,{p},{i}", 0, 0.0) for p in P for i in I if (p, i) in ppos]
    vs += [(f"xf,{c},{i},{j}", 0, muf[i, j]) for c in CF for i in I if (c, i) in cposp for j in J]
    vs += [(f"vf,{c},{j}", 0, mufv[j] + er * pv.get(c, 0.0)) for c in CF for j in J]
    vs += [(f"vr,{c},{i}", 0, mur[i] + er * pv[c]) for c in CR for i in I if (c, i) in cposr]
    vs += [(f"u,{c},{i}", 0, pd[i, c]) for c in CR for i in I if (c, i) in cposd]

    rows = []
    for c in CF:
        for j in J:
            if (j, c) in cf75:
                co = {f"xf,{c},{i},{j}": 1.0 for i in I if (c, i) in cposp}
                if c in pv:
                    co[f"vf,{c},{j}"] = 1.0
                rows.append((co, ">=", cf75[j, c]))
    for c in C:
        for i in I:
            co = {f"z,{p},{i}": a[c, p] for p in P if (p, i) in ppos and (c, p) in a}
            if (c, i) in cposr:
                co[f"vr,{c},{i}"] = 1.0
            if (c, i) in cposd:
                co[f"u,{c},{i}"] = 1.0
            if c in CF and (c, i) in cposp:
                for j in J:
                    co[f"xf,{c},{i},{j}"] = -1.0
            if co:
                rows.append((co, ">=", 0.0))
    for m in M:
        for i in I:
            if (m, i) in mpos:
                rows.append(({f"z,{p},{i}": b[m, p] for p in P if (p, i) in ppos and (m, p) in b}, "<=", ut * k[m, i]))

    return {
        "variables": [{"name": n, "type": "continuous", "lb": lb, "ub": None} for n, lb, _ in vs],
        "objective": {"sense": "min", "coefficients": {n: c for n, _, c in vs if c}, "constant": 0},
        "constraints": [{"name": f"c{r}", "coefficients": co, "sense": s, "rhs": b0} for r, (co, s, b0) in enumerate(rows)],
    }
