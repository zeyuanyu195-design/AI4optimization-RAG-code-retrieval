def build_model():
    cm_r, pr_r, io_r, lc_r, un_r, rs_r, rc_r, ds_r, pa_r = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("commodities", "processes", "io_matrix", "locations", "units", "reserves", "region_commodities", "distances", "parameters")]
    pa = {k: float(v) for k, v in pa_r}
    rh, lf, ml, H = pa["rho"], pa["life"], pa["max_mult"], pa["H"]
    sig, K, C = rh * (1 + rh) ** lf / ((1 + rh) ** lf - 1), ("m", "s"), "continuous"
    Ck, G, tc = {"m": [], "s": []}, {"cim": [], "cil": [], "cfr": [], "cfs": []}, {}
    for c, im, is_, rl, fx, sv, rv in cm_r:
        Ck["m"] += [c] * (im == "1")
        Ck["s"] += [c] * (is_ == "1")
        G[rl].append(c)
        tc[c] = (float(fx), float(sv), float(rv))
    CM, CL, CR, CS = G["cim"], G["cil"], G["cfr"], G["cfs"]
    a, res = {(c, p): float(v) for c, p, v in io_r}, {(l, p): float(v) for l, p, v in rs_r}
    Lk, dg, sg, tfr, tfs = {"m": [], "s": []}, {}, {}, {}, {}
    for k, l, g1, g2, s_, tr, ts in lc_r:
        Lk[k].append(l)
        sg[k, l] = (1 + float(s_) / 100) ** H
        dg[l] = ((1 + float(g1) / 100) ** pa["y1"]) * ((1 + float(g2) / 100) ** pa["y2"])
        tfr[l], tfs[l] = pa["p_ref"] * float(tr) / 100000, pa["p_semi"] * float(ts) / 100000
    I, J = Lk["m"], Lk["s"]
    sc = {(l, c): float(s) * sg[k, l] for k, l, c, s, _ in rc_r if float(s) > 0}
    dem = {(l, c): float(d) * dg[l] for k, l, c, _, d in rc_r if k == "s"}
    ac = {(k, l, c): {} for k in K for l in Lk[k] for c in Ck[k] if c not in CL or (l, c) in sc}
    ND, s0, rr, nt = list(I) + [j for j in J if j not in I], {}, {}, {}
    for u, v, s, r, f in ds_r:
        if float(s):
            s0[u, v] = s0[v, u] = float(s)
        if float(r):
            rr[u, v] = rr[v, u] = float(r)
        if f == "1":
            nt[u, v] = 1
    sea = {(u, v): s0.get((u, v), 0) - max([0] + [s0.get((u, v), 0) - s0.get((u, w), 0) - s0.get((w, v), 0) for w in ND]) for u in ND for v in ND}
    fr = {(c, u, v): ((tc[c][0] if sea[u, v] > 0 else 0) + tc[c][1] * sea[u, v] + tc[c][2] * rr.get((u, v), 0)) / 1000 for c in tc for u in ND for v in ND}
    pk = [(("xi", c, i, q), fr[c, i, q]) for c in CM for i in I for q in I if q != i]
    pk += [((w, i, j), fr[c, i, j] + (0 if (i, j) in nt else tfr[j])) for c in CR for i in I for j in J for w in ("xir", "xfr")]
    pk += [(("xfs", c, j, q), fr[c, j, q] + (0 if j == q else tfs[q])) for c in CS for j in J for q in J]
    sp, rows, cap, u_co = [(q, C, 0, None, v) for q, v in pk], [], {}, {}
    for _, l, u, cp, bo, fx, vr, ec in un_r:
        ef, om_u, hk, sk, yk = float(ec), sig * float(fx) / float(ec), ("h", u, l), ("s", u, l), ("y", u, l)
        cap[l, u], u_co[l, u] = (float(cp), float(bo)), {hk: -1}
        sp += [(hk, C, 0, None, om_u + sig * float(vr)), (sk, C, 0, None, om_u), (yk, "binary", 0, 1, 0)]
        rows += [(u_co[l, u], "<=", float(cp)), ({hk: 1, yk: -ml * ef}, "<=", 0), ({hk: 1, sk: 1, yk: -ef}, ">=", 0)]
    for p, k, om_, u, bu, sp_p, mc in pr_r:
        bf, sc_in = float(bu), -sum(a.get((c, p), 0) for c in CL)
        for l in Lk[k]:
            if all((k, l, c) in ac for c in CL if a.get((c, p), 0) < 0):
                cp, bo = cap[l, u]
                zk = ("z", p, l)
                u_co[l, u][zk] = bf
                for c in Ck[k]:
                    if (k, l, c) in ac and (c, p) in a:
                        ac[k, l, c][zk] = a[c, p]
                sp.append((zk, C, cp if mc == "1" else 0, 1000 * res.get((l, p), 0) / H if om_ == "1" else None, bf * (bo / (1000 if k == "m" else 1) + sc_in * float(sp_p) / 1000)))
    for (k, l, c), co in ac.items():
        if c in CL:
            sp.append((("sr", c, l), C, 0, sc[l, c] if k == "m" else None, 0))
            co["sr", c, l] = 1
        if k == "m":
            if c in CM:
                co.update({("xi", c, q, l): 1 for q in I if q != l})
                co.update({("xi", c, l, q): -1 for q in I if q != l})
            if c in CR:
                co.update({(w, l, j): -1 for j in J for w in ("xfr", "xir")})
        else:
            if c in CR:
                co.update({("xir", i, l): 1 for i in I})
            if c in CS:
                co.update({("xfs", c, l, q): -1 for q in J})
        rows.append((co, ">=", 0))
    for j in J:
        for c in CR + CS:
            rows.append(({("xfr", i, j): 1 for i in I} if c in CR else {("xfs", c, q, j): 1 for q in J}, ">=", dem[j, c]))
        sc_co = {("sr", c, j): 1 for c in CL if ("s", j, c) in ac}
        if sc_co:
            rows.append((sc_co, "<=", sum(sc.get((j, c), 0) for c in Ck["s"] if c in CL)))
    return {"variables": [{"name": str(q), "type": t, "lb": l, "ub": u} for q, t, l, u, _ in sp], "objective": {"sense": "min", "coefficients": {str(q): v for q, _, _, _, v in sp if v}, "constant": 0}, "constraints": [{"name": f"c{q}", "coefficients": {str(k): v for k, v in c.items()}, "sense": s, "rhs": b} for q, (c, s, b) in enumerate(rows)]}
