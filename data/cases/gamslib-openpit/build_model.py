def build_model():
    T = [r["period"] for r in read_csv("data/periods.csv")]
    P = [r["pit"] for r in read_csv("data/pits.csv")]
    seg_rows = read_csv("data/segments.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    S = []
    seen_s = {}
    nev, evo = {}, {}
    for r in seg_rows:
        p, s = r["pit"], r["segment"]
        if s not in seen_s:
            seen_s[s] = 1
            S.append(s)
        nev[p, s] = float(r["net_benefit"])
        evo[p, s] = float(r["volume"])

    dem = sum(evo.values()) * par["total_demand_share"] / len(T)
    pout_ub = par["max_pit_demand_share"] * dem
    rho = par["discount_rate"]
    delta = {t: (1.0 + rho) ** (-ti) for ti, t in enumerate(T)}

    b = {(p, s, t): f"b[{p},{s},{t}]" for p in P for s in S for t in T}
    e = {(p, s, t): f"e[{p},{s},{t}]" for p in P for s in S for t in T}
    op = {(p, s): f"open[{p},{s}]" for p in P for s in S}
    ej = {(p, t): f"ej[{p},{t}]" for p in P for t in T}
    out = {(p, s, t): f"out[{p},{s},{t}]" for p in P for s in S for t in T}
    pout = {(p, t): f"pout[{p},{t}]" for p in P for t in T}

    V = [{"name": b[k], "type": "binary", "lb": 0, "ub": 1} for k in b]
    V += [{"name": e[k], "type": "binary", "lb": 0, "ub": 1} for k in e]
    V += [{"name": op[k], "type": "binary", "lb": 0, "ub": 1} for k in op]
    V += [{"name": ej[k], "type": "integer", "lb": 0, "ub": None} for k in ej]
    V += [{"name": out[k], "type": "continuous", "lb": 0, "ub": None} for k in out]
    V += [{"name": pout[k], "type": "continuous", "lb": 0, "ub": pout_ub} for k in pout]

    obj = {out[p, s, t]: delta[t] * nev[p, s] for p in P for s in S for t in T}
    rows = []
    for p in P:
        for ti, t in enumerate(T):
            rows.append(({e[p, s, t]: 1.0 for s in S}, "=", 1.0))
            rows.append(({**{e[p, s, t]: float(si + 1) for si, s in enumerate(S)}, ej[p, t]: -1.0}, "=", 0.0))
            if ti > 0:
                rows.append(({ej[p, T[ti - 1]]: 1.0, ej[p, t]: -1.0}, "<=", 0.0))
            rows.append(({**{out[p, s, t]: -1.0 for s in S}, pout[p, t]: 1.0}, "=", 0.0))
            for si, s in enumerate(S):
                co = {b[p, s, t]: 1.0}
                if si > 0:
                    co[b[p, S[si - 1], t]] = -1.0
                    co[e[p, S[si - 1], t]] = 1.0
                if ti > 0:
                    co[e[p, s, T[ti - 1]]] = -1.0
                rows.append((co, "=", 1.0 if (ti == 0 and si == 0) else 0.0))
                rows.append(({op[p, s]: 1.0, b[p, s, t]: -1.0}, ">=", 0.0))
                rows.append(({out[p, s, t]: 1.0, b[p, s, t]: -evo[p, s]}, "<=", 0.0))
        for si, s in enumerate(S):
            rows.append(({**{b[p, s, t]: -1.0 for t in T}, op[p, s]: 1.0}, "<=", 0.0))
            co_all = {out[p, s, t]: 1.0 for t in T}
            if si + 1 < len(S):
                co_all[op[p, S[si + 1]]] = -evo[p, s]
            rows.append((co_all, ">=", 0.0))
            rows.append(({**{out[p, s, t]: 1.0 for t in T}, op[p, s]: -evo[p, s]}, "<=", 0.0))
    for t in T:
        rows.append(({pout[p, t]: 1.0 for p in P}, "=", dem))

    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": r} for i, (c, s, r) in enumerate(rows)]}
