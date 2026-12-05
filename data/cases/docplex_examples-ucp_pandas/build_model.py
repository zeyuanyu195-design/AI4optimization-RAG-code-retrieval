def build_model():
    co2 = {r["energy"]: float(r["co2_cost"]) for r in read_csv("data/energies.csv")}
    urows = read_csv("data/units.csv")
    drows = read_csv("data/demands.csv")
    U = [r["unit"] for r in urows]
    T = [int(r["period"]) for r in drows]
    nT = len(T)
    dem = {int(r["period"]): float(r["demand"]) for r in drows}
    up = {r["unit"]: r for r in urows}

    x = {(u, t): f"x[{u},{t}]" for u in U for t in T}
    v = {(u, t): f"v[{u},{t}]" for u in U for t in T}
    w = {(u, t): f"w[{u},{t}]" for u in U for t in T}
    p = {(u, t): f"p[{u},{t}]" for u in U for t in T}

    V = [{"name": x[u, t], "type": "binary", "lb": 0, "ub": 1} for u in U for t in T]
    V += [{"name": v[u, t], "type": "binary", "lb": 0, "ub": 1} for u in U for t in T]
    V += [{"name": w[u, t], "type": "continuous", "lb": 0, "ub": 1} for u in U for t in T]
    V += [{"name": p[u, t], "type": "continuous", "lb": 0, "ub": None} for u in U for t in T]

    obj = {}
    rows = []
    for u in U:
        r = up[u]
        p0, pmin, pmax = float(r["initial"]), float(r["min_gen"]), float(r["max_gen"])
        lu, ld = int(r["min_uptime"]), int(r["min_downtime"])
        rup, rdn = float(r["ramp_up"]), float(r["ramp_down"])
        cst, cfx = float(r["start_cost"]), float(r["fixed_cost"])
        cvar = float(r["variable_cost"]) + co2[r["energy"]]
        for t in T:
            obj[x[u, t]] = cfx
            obj[v[u, t]] = cst
            obj[p[u, t]] = cvar
            rows.append(({p[u, t]: 1, x[u, t]: -pmax}, "<=", 0))
            rows.append(({p[u, t]: 1, x[u, t]: -pmin}, ">=", 0))
        if p0 > 0:
            rows.append(({v[u, T[0]]: 1}, "=", 0))
            rows.append(({w[u, T[0]]: 1, x[u, T[0]]: 1}, "=", 1))
        else:
            rows.append(({v[u, T[0]]: 1, x[u, T[0]]: -1}, "=", 0))
            rows.append(({w[u, T[0]]: 1}, "=", 0))
        rows.append(({p[u, T[0]]: 1}, "<=", p0 + rup))
        rows.append(({p[u, T[0]]: -1}, "<=", rdn - p0))
        for tc, tn in zip(T, T[1:]):
            rows.append(({p[u, tn]: 1, p[u, tc]: -1}, "<=", rup))
            rows.append(({p[u, tc]: 1, p[u, tn]: -1}, "<=", rdn))
            rows.append(({x[u, tn]: 1, x[u, tc]: -1, v[u, tn]: -1}, "<=", 0))
            rows.append(({x[u, tc]: 1, x[u, tn]: -1, v[u, tn]: 1, w[u, tn]: -1}, "=", 0))
        for idx in range(lu, nT):
            co = {v[u, T[k]]: 1 for k in range(idx - lu + 1, idx + 1)}
            co[x[u, T[idx]]] = -1
            rows.append((co, "<=", 0))
        for idx in range(ld, nT):
            co = {w[u, T[k]]: 1 for k in range(idx - ld + 1, idx + 1)}
            co[x[u, T[idx]]] = 1
            rows.append((co, "<=", 1))
    for t in T:
        rows.append(({p[u, t]: 1 for u in U}, ">=", dem[t]))

    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)],
    }
