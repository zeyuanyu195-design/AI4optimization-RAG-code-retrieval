def build_model():
    pl = read_csv("data/plants.csv")
    mk = read_csv("data/markets.csv")
    cm = read_csv("data/commodities.csv")
    io = read_csv("data/io_coefficients.csv")
    cu = read_csv("data/capacity_utilization.csv")
    uc = read_csv("data/unit_capacities.csv")
    rd = read_csv("data/rail_distances.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    fc, rk = par["rail_fixed_cost"], par["rail_rate_per_km"]
    dt, rse, eb = par["total_final_demand"], par["raw_steel_equivalence_pct"], par["export_bound"]

    I = [r["plant"] for r in pl]
    J = [r["market"] for r in mk]
    CR = [r["commodity"] for r in cm if r["role"] == "raw"]
    CI = [r["commodity"] for r in cm if r["role"] == "intermediate"]
    CF = [r["commodity"] for r in cm if r["role"] == "final"]
    P = list({r["process"]: 1 for r in cu})
    M = list({r["unit"]: 1 for r in cu})

    pd = {r["commodity"]: float(r["domestic_price"]) for r in cm}
    pv = {r["commodity"]: float(r["import_price"]) for r in cm}
    pe = {r["commodity"]: float(r["export_price"]) for r in cm}

    a = {(r["commodity"], r["process"]): float(r["coefficient"]) for r in io}
    b = {(r["unit"], r["process"]): float(r["utilization"]) for r in cu}
    k0 = {(r["unit"], r["plant"]): float(r["capacity"]) for r in uc}

    dem = {(c, r["market"]): dt * (1.0 + rse / 100.0) * float(r["demand_share_pct"]) / 100.0 for c in CF for r in mk}
    muf = {(r["plant"], r["market"]): (fc + rk * float(r["distance_km"]) if float(r["distance_km"]) > 0 else 0.0) for r in rd}
    muv = {r["market"]: (fc + rk * float(r["import_distance_km"]) if float(r["import_distance_km"]) > 0 else 0.0) for r in mk}
    mue = {r["plant"]: (fc + rk * float(r["export_distance_km"]) if float(r["export_distance_km"]) > 0 else 0.0) for r in pl}

    V, obj, cons = [], {}, []
    for p in P:
        for i in I:
            V.append({"name": f"z[{p},{i}]", "type": "continuous", "lb": 0, "ub": None})
    for c in CF:
        for i in I:
            for j in J:
                xn = f"x[{c},{i},{j}]"
                V.append({"name": xn, "type": "continuous", "lb": 0, "ub": None})
                obj[xn] = muf[(i, j)]
            en = f"e[{c},{i}]"
            V.append({"name": en, "type": "continuous", "lb": 0, "ub": None})
            obj[en] = mue[i] - pe[c]
        for j in J:
            vn = f"v[{c},{j}]"
            V.append({"name": vn, "type": "continuous", "lb": 0, "ub": None})
            obj[vn] = pv[c] + muv[j]
    for c in CR:
        for i in I:
            un = f"u[{c},{i}]"
            V.append({"name": un, "type": "continuous", "lb": 0, "ub": None})
            obj[un] = pd[c]

    for c in CF:
        for i in I:
            co = {f"z[{p},{i}]": a[(c, p)] for p in P if (c, p) in a}
            for j in J:
                co[f"x[{c},{i},{j}]"] = -1.0
            co[f"e[{c},{i}]"] = -1.0
            cons.append({"name": f"mbf[{c},{i}]", "coefficients": co, "sense": ">=", "rhs": 0.0})
        for j in J:
            co = {f"x[{c},{i},{j}]": 1.0 for i in I}
            co[f"v[{c},{j}]"] = 1.0
            cons.append({"name": f"mr[{c},{j}]", "coefficients": co, "sense": ">=", "rhs": dem[(c, j)]})
        cons.append({"name": f"me[{c}]", "coefficients": {f"e[{c},{i}]": 1.0 for i in I}, "sense": "<=", "rhs": eb})

    for c in CI:
        for i in I:
            cons.append({"name": f"mbi[{c},{i}]", "coefficients": {f"z[{p},{i}]": a[(c, p)] for p in P if (c, p) in a}, "sense": ">=", "rhs": 0.0})

    for c in CR:
        for i in I:
            co = {f"z[{p},{i}]": a[(c, p)] for p in P if (c, p) in a}
            co[f"u[{c},{i}]"] = 1.0
            cons.append({"name": f"mbr[{c},{i}]", "coefficients": co, "sense": ">=", "rhs": 0.0})

    for m in M:
        for i in I:
            cons.append({"name": f"cc[{m},{i}]", "coefficients": {f"z[{p},{i}]": b[(m, p)] for p in P if (m, p) in b}, "sense": "<=", "rhs": k0.get((m, i), 0.0)})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": cons}
