def build_model():
    skus = read_csv("data/skus.csv")
    bom = read_csv("data/bom.csv")
    T = [r["period"] for r in read_csv("data/periods.csv")]
    P = [r["sku"] for r in skus]
    LT = {r["sku"]: int(float(r["lead_time"])) for r in skus}
    LS = {r["sku"]: float(r["lot_size"]) for r in skus}
    I0 = {r["sku"]: float(r["initial_inventory"]) for r in skus}
    R = {(r["component"], r["parent"]): float(r["quantity_per_parent"]) for r in bom}
    dem = {(p, t): 0.0 for p in P for t in T}
    for r in read_csv("data/demand.csv"):
        dem[(r["sku"], r["period"])] = float(r["demand"])
    ures = read_csv("data/resource_usage.csv")
    U = {k: {r["sku"]: float(r["usage_fraction"]) for r in ures if r["resource"] == k} for k in sorted(set(r["resource"] for r in ures))}
    own = {p: sum(dem[(p, t)] for t in T) for p in P}
    TD = dict(own)
    for it in range(len(P)):
        TD = {p: own[p] + sum(q * TD[par] for (c, par), q in R.items() if c == p) for p in P}
    M = {p: max(TD[p], LS[p]) for p in P}
    nT = len(T)
    x = {(p, t): f"x[{p},{t}]" for p in P for t in T}
    d = {(p, t): f"d[{p},{t}]" for p in P for t in T}

    V = [{"name": x[p, t], "type": "continuous", "lb": 0, "ub": None} for p in P for t in T]
    V += [{"name": d[p, t], "type": "binary", "lb": 0, "ub": 1} for p in P for t in T]
    obj = {x[p, T[k]]: nT - k for p in P for k in range(nT)}
    C = []
    for p in P:
        for k, t in enumerate(T):
            c = {}
            for kk in range(nT):
                if kk + 1 <= k + 1 - LT[p]:
                    c[x[p, T[kk]]] = c.get(x[p, T[kk]], 0) + 1
                if kk <= k:
                    for (comp, par), q in R.items():
                        if comp == p:
                            c[x[par, T[kk]]] = c.get(x[par, T[kk]], 0) - q
            rhs = sum(dem[(p, T[kk])] for kk in range(k + 1)) - I0[p]
            if c or rhs > 0:
                C.append({"name": f"req[{p},{t}]", "coefficients": c, "sense": ">=", "rhs": rhs})
            C.append({"name": f"lot[{p},{t}]", "coefficients": {x[p, t]: 1, d[p, t]: -LS[p]}, "sense": ">=", "rhs": 0})
            C.append({"name": f"prod[{p},{t}]", "coefficients": {x[p, t]: 1, d[p, t]: -M[p]}, "sense": "<=", "rhs": 0})
    for t in T:
        for k_, use in U.items():
            C.append({"name": f"cap[{t},{k_}]", "coefficients": {x[p, t]: u for p, u in use.items()}, "sense": "<=", "rhs": 1})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
