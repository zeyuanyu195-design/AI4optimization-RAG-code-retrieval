def build_model():
    st, ed, dm, fq, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("stations", "edges", "demands", "frequencies", "parameters")]
    par = {k: float(v) for k, v in pa}
    m0, A = int(round(par["mincars"])), int(round(par["max_add_cars"]))
    ccap, cfx, crm, trm = par["ccap"], par["cfx"], par["crm"], par["trm"]
    mph, fmax = par["minutes_per_hour"], par["max_edge_freq"]
    maxtcap = (m0 + A) * ccap

    S = [s for s, _ in st]
    tt = {s: float(t) for s, t in st}
    ord_s = {s: k for k, s in enumerate(S)}
    E = [(a, b) for a, b, _, _ in ed]
    rt = {(a, b): float(r) for a, b, r, _ in ed}
    lfr = {(a, b): float(f) for a, b, _, f in ed}
    od = {(a, b): float(p) for a, b, p in dm}
    LF = [f for (f,) in fq]
    phi = {f: k + 1 for k, f in enumerate(LF)}

    D = [(a, b) for a in S for b in S if (a, b) in rt or (b, a) in rt]
    w = {(a, b): max(rt.get((a, b), 0.0), rt.get((b, a), 0.0)) for a, b in D}
    pred = {}
    for root in S:
        dist = {s: 1e18 for s in S}
        dist[root] = 0.0
        for _ in range(len(S) - 1):
            for a, b in D:
                if dist[a] + w[a, b] < dist[b] - 1e-9:
                    dist[b] = dist[a] + w[a, b]
                    pred[root, b] = a

    LL = [(u, v) for u in S for v in S if ord_s[u] < ord_s[v]]
    L_by_e = {e: [] for e in E}
    ln_len = {}
    for u, v in LL:
        cur = v
        pe = set()
        for _ in range(len(S)):
            if cur != u:
                p = pred[u, cur]
                pe.update(((p, cur), (cur, p)))
                cur = p
        tot = 0.0
        for e in E:
            if e in pe:
                L_by_e[e].append((u, v))
                tot += rt[e]
        ln_len[u, v] = tot

    sp = []
    obj = {}
    for u, v in LL:
        sig = (ln_len[u, v] + tt[u] + tt[v]) / mph
        for f in LF:
            pf = phi[f]
            nc = int(-(-((sig * pf) - 1e-12) // 1))
            xk, yk = f"x[{u},{v},{f}]", f"y[{u},{v},{f}]"
            sp.append((xk, "binary", 0, 1))
            sp.append((yk, "integer", 0, A))
            obj[xk] = pf * ln_len[u, v] * (trm + m0 * crm) + m0 * nc * cfx
            obj[yk] = pf * ln_len[u, v] * crm + nc * cfx

    for e in E:
        ld = sum(od.get(uv, 0.0) for uv in L_by_e[e])
        flo = max(lfr[e], float(int(-(-((ld / maxtcap) - 1e-12) // 1))) if ld > 0 else 0.0)
        sp.append((f"freq[{e[0]},{e[1]}]", "continuous", flo, fmax))

    V = [{"name": nm, "type": tp, "lb": lo, "ub": hi} for nm, tp, lo, hi in sp]
    rows = []
    for e in E:
        ld = sum(od.get(uv, 0.0) for uv in L_by_e[e])
        req = float(int(-(-((ld / ccap) - 1e-12) // 1))) if ld > 0 else 0.0
        rows.append(({f"freq[{e[0]},{e[1]}]": 1, **{f"x[{u},{v},{f}]": -phi[f] for u, v in L_by_e[e] for f in LF}}, "=", 0.0))
        co = {}
        for u, v in L_by_e[e]:
            for f in LF:
                co[f"x[{u},{v},{f}]"] = phi[f] * m0
                co[f"y[{u},{v},{f}]"] = phi[f]
        rows.append((co, ">=", req))
    for u, v in LL:
        rows.append(({f"x[{u},{v},{f}]": 1 for f in LF}, "<=", 1.0))
        for f in LF:
            rows.append(({f"y[{u},{v},{f}]": 1, f"x[{u},{v},{f}]": -A}, "<=", 0.0))
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": r} for i, (c, s, r) in enumerate(rows)]}
