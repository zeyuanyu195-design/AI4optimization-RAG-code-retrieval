def build_model():
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    ip = read_csv("data/item_periods.csv")
    ru = read_csv("data/resource_usage.csv")
    rc = read_csv("data/resource_capacities.csv")
    bm = read_csv("data/bom.csv")

    nT = int(par["num_periods"])
    Ts = list(range(1, nT + 1))
    P = sorted({int(r["item"]) for r in ip})
    K = sorted({int(r["resource"]) for r in rc})

    f, g, c, d, h, UB = {}, {}, {}, {}, {}, {}
    for r in ip:
        tp = (int(r["period"]), int(r["item"]))
        f[tp], g[tp], c[tp] = float(r["setup_cost"]), float(r["setup_time"]), float(r["variable_cost"])
        d[tp], h[tp], UB[tp] = float(r["demand"]), float(r["holding_cost"]), float(r["prod_ub"])

    a = {(int(r["period"]), int(r["resource"]), int(r["item"])): float(r["usage"]) for r in ru}
    M = {(int(r["period"]), int(r["resource"])): float(r["capacity"]) for r in rc}
    phi = {(int(r["child_item"]), int(r["parent_item"])): float(r["quantity"]) for r in bm}

    rho = {}
    for _ in range(len(P)):
        nxt = {}
        for i in P:
            for j in P:
                val = phi.get((i, j), 0.0) + sum(phi[i, r] * rho.get((r, j), 0.0) for r in P if (i, r) in phi)
                if val > 0.0:
                    nxt[i, j] = val
        rho = nxt

    H = {(t, p): h[t, p] - sum(h[t, q] * phi[q, p] for q in P if (q, p) in phi) for t in Ts for p in P}
    D = {(t, p): d[t, p] + sum(rho[p, q] * d[t, q] for q in P if (p, q) in rho) for t in Ts for p in P}

    y = {(t, p): f"y[{t},{p}]" for t in Ts for p in P}
    x = {(t, p): f"x[{t},{p}]" for t in Ts for p in P}
    E = {(t, p): f"E[{t},{p}]" for t in [0] + Ts for p in P}

    V = [{"name": y[t, p], "type": "binary", "lb": 0, "ub": 1} for t in Ts for p in P]
    V += [{"name": x[t, p], "type": "continuous", "lb": 0.0, "ub": None} for t in Ts for p in P]
    V += [{"name": E[t, p], "type": "continuous", "lb": 0.0, "ub": None} for t in [0] + Ts for p in P]

    obj = {}
    for t in Ts:
        for p in P:
            obj[y[t, p]] = f[t, p]
            obj[x[t, p]] = c[t, p]
            if H[t, p] != 0.0:
                obj[E[t, p]] = H[t, p]

    C = [{"name": f"init[{p}]", "coefficients": {E[0, p]: 1.0}, "sense": "=", "rhs": 0.0} for p in P]
    for t in Ts:
        for p in P:
            C.append({"name": f"flow[{t},{p}]", "coefficients": {E[t - 1, p]: 1.0, x[t, p]: 1.0, E[t, p]: -1.0}, "sense": "=", "rhs": D[t, p]})
            C.append({"name": f"ub[{t},{p}]", "coefficients": {x[t, p]: 1.0, y[t, p]: -UB[t, p]}, "sense": "<=", "rhs": 0.0})
            ech_lb = {E[t, p]: 1.0}
            for q in P:
                if (p, q) in phi:
                    ech_lb[E[t, q]] = -phi[p, q]
            C.append({"name": f"ech_lb[{t},{p}]", "coefficients": ech_lb, "sense": ">=", "rhs": 0.0})
        for k in K:
            cap_co = {}
            for p in P:
                if a.get((t, k, p), 0.0) != 0.0:
                    cap_co[x[t, p]] = a[t, k, p]
                if g[t, p] != 0.0:
                    cap_co[y[t, p]] = g[t, p]
            C.append({"name": f"res[{t},{k}]", "coefficients": cap_co, "sense": "<=", "rhs": M[t, k]})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": C}
