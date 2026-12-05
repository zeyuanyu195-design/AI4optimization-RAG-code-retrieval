def build_model():
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    rho = par["interest_rate"]
    blk = sorted([(int(r["rank"]), r["block"], float(r["hours_per_year"]), float(r["base_year_demand_mw"])) for r in read_csv("data/load_blocks.csv")])
    B = [b[1] for b in blk]
    tau = {B[q]: sum(b[2] for b in blk[:q + 1]) / sum(b[2] for b in blk) for q in range(len(B))}
    T = [r["year"] for r in read_csv("data/periods.csv")]
    n = {t: float(t) - par["base_year"] for t in T}
    D = {(b[1], t): round(b[3] * (1 + par["annual_demand_growth"]) ** n[t]) for b in blk for t in T}
    upto = {T[q]: T[:q + 1] for q in range(len(T))}
    P = {}
    MH = [r["plant"] for r in read_csv("data/hydro_plants.csv")]
    MT = [r["plant"] for r in read_csv("data/thermal_plants.csv")]
    for r in read_csv("data/hydro_plants.csv") + read_csv("data/thermal_plants.csv"):
        for c in r:
            if c != "plant":
                P[(r["plant"], c)] = float(r[c])
    sig = {m: rho / (1 - (1 + rho) ** (-P[(m, "life_years")])) for m in MH + MT}
    opc = {(m, v): P[(m, "op_cost")] * (1 + P[(m, "op_cost_growth")]) ** n[v] for m in MT for v in T}
    kit = {(m, v): P[(m, "init_cap_mw")] * (v == T[0]) for m in MT for v in T}
    cost = {(m, v): (P[(m, "cap_cost")] if m in MH else P[(m, "cap_cost")] * (1 + P[(m, "cap_cost_growth")]) ** n[v]) for m in MH + MT for v in T}
    X, V, obj, cons = {}, [], {}, []
    for f in ["hydro", "thermal"]:
        for r in read_csv(f"data/{f}_expansion_bounds.csv"):
            m, v, ub = r["plant"], r["year"], float(r["max_addition_mw"])
            X[(m, v)] = f"add[{m},{v}]"
            V.append({"name": X[(m, v)], "type": "continuous", "lb": float(r["min_addition_mw"]), "ub": (ub if ub < 1e300 else None)})
            obj[X[(m, v)]] = sum((1 + rho) ** (-n[t]) * sig[m] * cost[(m, v)] for t in T if v in upto[t])
    Z = {}
    for t in T:
        for b in B:
            for m in MH:
                Z[(m, "", b, t)] = (P[(m, "op_cost")], f"zh[{m},{b},{t}]")
            for m in MT:
                for v in upto[t]:
                    Z[(m, v, b, t)] = (opc[(m, v)], f"zt[{m},{v},{b},{t}]")
    for (m, v, b, t), (oc, z) in Z.items():
        V.append({"name": z, "type": "continuous", "lb": 0, "ub": None})
        obj[z] = (1 + rho) ** (-n[t]) * oc * tau[b]
    for t in T:
        for q in range(len(B)):
            cons.append({"name": f"db[{B[q]},{t}]", "coefficients": {z: 1 for (m, v, b, tt), (oc, z) in Z.items() if tt == t and b in B[q:]}, "sense": ">=", "rhs": D[(B[q], t)]})
        new = {(m, v): X[(m, v)] for (m, v) in X if v in upto[t]}
        cons.append({"name": f"pr[{t}]", "coefficients": {x: P[(m, "avail")] for (m, v), x in new.items()}, "sense": ">=",
                     "rhs": (1 + par["peak_reserve_margin"]) * D[(B[0], t)] - sum(P[(m, "avail")] * P[(m, "init_cap_mw")] for m in MH) - sum(P[(m, "avail")] * kit[(m, v)] for m in MT for v in upto[t])})
        for m in MH:
            cc = {Z[(m, "", b, t)][1]: 1 for b in B}
            ec = {Z[(m, "", b, t)][1]: tau[b] for b in B}
            for (mm, v), x in new.items():
                if mm == m:
                    cc[x] = -P[(m, "avail")]
                    ec[x] = -P[(m, "energy_factor")]
            cons.append({"name": f"cch[{m},{t}]", "coefficients": cc, "sense": "<=", "rhs": P[(m, "avail")] * P[(m, "init_cap_mw")]})
            cons.append({"name": f"ech[{m},{t}]", "coefficients": ec, "sense": "<=", "rhs": P[(m, "energy_factor")] * P[(m, "init_cap_mw")]})
        for m in MT:
            for v in upto[t]:
                cc = {Z[(m, v, b, t)][1]: 1 for b in B}
                if (m, v) in X:
                    cc[X[(m, v)]] = -P[(m, "avail")]
                cons.append({"name": f"cct[{m},{v},{t}]", "coefficients": cc, "sense": "<=", "rhs": P[(m, "avail")] * kit[(m, v)]})
        cons.append({"name": f"hcc[{t}]", "coefficients": {x: 1 for (m, v), x in new.items() if m in MH}, "sense": "<=",
                     "rhs": par["max_hydro_share_of_peak"] * D[(B[0], t)] - sum(P[(m, "init_cap_mw")] for m in MH)})
    for m in MH + MT:
        if P[(m, "max_new_mw")] < 1e300:
            cons.append({"name": f"maxnew[{m}]", "coefficients": {x: 1 for (mm, v), x in X.items() if mm == m}, "sense": "<=", "rhs": P[(m, "max_new_mw")]})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": cons}
