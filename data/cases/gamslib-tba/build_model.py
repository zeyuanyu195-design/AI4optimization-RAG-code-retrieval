def build_model():
    pl, tb, lt, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("pools", "tbas", "lots", "parameters")]
    par = {k: float(v) for k, v in pa}
    hd, st, ppar, lstd, lmid, sm_p, md_p = [par[k] for k in "head steps price_par std_lot mid_lot sm_pen md_pen".split()]

    P = [p for p, *_ in pl]
    o = {p: float(ov) for p, ov, *_ in pl}
    a = {p: float(av) for p, _, av, *_ in pl}
    C3 = set(p for p, _, _, c3, _ in pl if c3 == "1")
    sc = {p: float(s_c) for p, _, _, _, s_c in pl}
    tl = {p: (o[p] - (hd if o[p] > hd else 0.0)) % st for p in P}
    PT = set(p for p in P if tl[p] > 1e-9)
    L = [l for (l,) in lt]

    Q, lsz, nu, mrg, mxp = [], {}, {}, {}, {}
    for i, qty, sp_i, mp_i, vr, kp in tb:
        qf, vrf, kpf, gm = float(qty), float(vr), int(round(float(kp))), (float(sp_i) - float(mp_i)) / ppar
        used = 0.0
        for l in L:
            sz = min(lstd, qf - used)
            used += sz
            if sz > 0:
                q = (i, l)
                Q.append(q)
                lsz[q], nu[q], mrg[q] = sz, vrf, gm
                mxp[q] = kpf - int(round(sm_p)) if sz < lmid else (kpf - int(round(md_p)) if sz < lstd else kpf)

    nQ = len(Q)
    m_ub = {(p, q): int(max(0.0, ((1 + nu[q]) * lsz[q] * o[p] / a[p] - hd) / st) // 1) for p in P for q in Q}
    mb_ub = {p: int(max(0.0, o[p] - hd) / st // 1) for p in P}

    CT, BN, IN = "continuous", "binary", "integer"
    sp = [(("v", p, q), CT, 0, None) for p in P for q in Q] + [(("b", p), CT, 0, None) for p in P]
    sp += [((nm, p, q), BN, 0, 1) for nm in ("z", "u0") for p in P for q in Q] + [(("ut", p, q), BN, 0, 1) for p in P if p in PT for q in Q]
    sp += [((nm, p), BN, 0, 1) for nm in ("zb1", "zb2", "u0b", "s") for p in P] + [(("ubt", p), BN, 0, 1) for p in P if p in PT]
    sp += [((nm, q), BN, 0, 1) for nm in ("w", "f1", "f2") for q in Q]
    sp += [(("u", p, q), IN, 0, m_ub[p, q]) for p in P for q in Q] + [(("ub", p), IN, 0, mb_ub[p]) for p in P]
    N = {k: str(k) for k, *_ in sp}
    V = [{"name": N[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp]

    obj = {**{N["v", p, q]: mrg[q] for p in P for q in Q}, **{N["s", p]: -sc[p] for p in P}}
    rows = []
    for q in Q:
        lo_v, hi_v, dv, mp = (1 - nu[q]) * lsz[q], (1 + nu[q]) * lsz[q], 2 * nu[q] * lsz[q], mxp[q]
        vsum, zsum = {N["v", p, q]: 1 for p in P}, {N["z", p, q]: 1 for p in P}
        rows += [({**vsum, N["w", q]: -lo_v}, ">=", 0), ({**vsum, N["w", q]: -hi_v}, "<=", 0)]
        rows.append(({**{N["v", p, q]: 1 for p in P if p not in C3}, N["w", q]: -1}, ">=", 0))
        rows += [(zsum, "<=", mp), ({**zsum, N["f1", q]: mp}, "<=", 1 + mp), ({**zsum, N["f2", q]: mp}, "<=", 2 + mp)]
        for k1, p in enumerate(P):
            co = {N["v", p, q]: o[p] / a[p], N["u0", p, q]: -hd, N["u", p, q]: -st}
            if p in PT:
                co[N["ut", p, q]] = -tl[p]
                rows.append(({N["ut", p, q]: 1, N["u0", p, q]: -1}, "<=", 0))
            rows += [(co, "=", 0), ({N["u", p, q]: 1, N["u0", p, q]: -m_ub[p, q]}, "<=", 0), ({N["v", p, q]: 1, N["z", p, q]: -hi_v}, "<=", 0)]
            rows.append(({N["f1", q]: dv, N["v", p, q]: -1}, ">=", -lo_v))
            rows += [({N["f2", q]: dv, N["v", p, q]: -1, N["v", pp, q]: -1}, ">=", -lo_v) for pp in P[k1 + 1:]]
    for p in P:
        rows.append(({**{N["v", p, q]: 1 for q in Q}, N["b", p]: 1}, "=", a[p]))
        bco = {N["b", p]: o[p] / a[p], N["u0b", p]: -hd, N["ub", p]: -st}
        if p in PT:
            bco[N["ubt", p]] = -tl[p]
            rows += [({N["ubt", p]: 1, N["u0b", p]: -1}, "<=", 0), ({**{N["ut", p, q]: 1 for q in Q}, N["ubt", p]: 1}, "<=", 1)]
        rows += [(bco, "=", 0), ({N["ub", p]: 1, N["u0b", p]: -mb_ub[p]}, "<=", 0)]
        rows += [({N["zb1", p]: 1, N["b", p]: 1 / a[p]}, ">=", 1), ({N["zb2", p]: 1, N["b", p]: -1 / a[p]}, ">=", 0)]
        rows.append(({**{N["z", p, q]: 1 for q in Q}, N["zb1", p]: 1, N["zb2", p]: 1, N["s", p]: -nQ}, "<=", 2))
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": r} for i, (c, s, r) in enumerate(rows)]}
