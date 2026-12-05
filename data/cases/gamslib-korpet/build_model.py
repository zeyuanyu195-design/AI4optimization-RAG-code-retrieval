def build_model():
    pe_r, lc_r, un_r, cp_r, pr_r, io_r, cm_r, bl_r, qb_r, ds_r, tc_r, pa_r = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("periods", "locations", "units", "capacities", "processes", "io_matrix", "commodities", "blending", "quality_bounds", "demand_shares", "transport_costs", "parameters")]
    pa = {k: float(v) for k, v in pa_r}
    yr, my0, y0, rh, s3, s4 = pa["yr"], pa["my0"], pa["y0"], pa["rho"], pa["s3"], pa["s4"]
    sig, C = rh / (1 - (1 + rh) ** (-pa["life"])), "continuous"
    T, TE, su_m, dt, wt = [], [], {}, {}, {}
    for h, (t, ex, sm) in enumerate(pe_r):
        T.append(t)
        TE += [t] * (ex == "1")
        su_m[t], dt[t] = float(sm), my0 + yr * (h + 1) - y0
        wt[t] = yr * (1 + rh) ** (-dt[t])
    I, J, ex1, site = [], [], {}, {}
    for kd, l, e1, st in lc_r:
        if kd == "p":
            I.append(l)
            ex1[l], site[l] = float(e1), float(st)
        else:
            J.append(l)
    cap0, a, tc, sh = {(u, i): float(v) for u, i, v in cp_r}, {(c, p): float(v) for c, p, v in io_r}, {(i, d): float(v) for i, d, v in tc_r}, {(c, j): float(v) for c, j, v in ds_r}
    P, up, bp, op = [], {}, {}, {}
    for p, u, bu, oc_ in pr_r:
        P.append(p)
        up[p], bp[p], op[p] = u, float(bu), float(oc_)
    CB, at = [c for c, rl, *_ in cm_r if rl == "cb"], {}
    for c, _, _, _, _, _, _, oc, va, su in cm_r:
        at[c, "oc"], at[c, "va"], at[c, "su"] = float(oc), float(va), float(su)
    B = [(f, b) for f, b in bl_r if b in CB]
    pk, bsp, rows = [], [], []
    for u, sz, cs_, sc in un_r:
        knots = [(0, 0.5 ** (float(sc) - 1) - 1), (1, 1), (s3, s3), (s4, s4 * pa["pen4"])]
        for ht, t in enumerate(T):
            act = [tau for tau in T[: ht + 1] if tau in TE]
            wc = sig * float(cs_) * sum(wt[q] for q in T[ht:])
            for i in I:
                if t in TE:
                    bsp.append((("y", u, i, t), "binary", 0, 1, 0))
                    pk += [(("s", u, g, i, t), wc * site[i] * cm) for g, (_, cm) in enumerate(knots)]
                    rows.append(({**{("s", u, g, i, t): 1 for g in range(4)}, ("y", u, i, t): -1}, "=", 0))
                co = {("z", p, i, t): bp[p] for p in P if up[p] == u}
                co.update({("s", u, g, i, tau): -sm * float(sz) for tau in act for g, (sm, _) in enumerate(knots) if sm})
                rows.append((co, "<=", cap0.get((u, i), 0) * (1 + ex1[i])))
    for t in T:
        w, e_co, v_co = wt[t], {}, {}
        pk += [(("z", p, i, t), w * op[p]) for p in P for i in I] + [(("w", b, f, i, t), 0) for f, b in B for i in I]
        for c, rl, sp_, q0, gw, pi, px, *_ in cm_r:
            pif, pxf = float(pi), float(px)
            if sp_ == "1":
                pk += [(("xi", c, i, k, t), w * tc[i, k]) for i in I for k in I if tc.get((i, k), 0) > 0]
            if rl in ("cfr", "cfp"):
                pk += [(("xf", c, i, j, t), w * tc.get((i, j), 0)) for i in I for j in J]
                for j in J:
                    co = {("xf", c, i, j, t): 1 for i in I}
                    if rl == "cfp":
                        pk.append((("vf", c, j, t), w * pif))
                        co["vf", c, j, t] = v_co["vf", c, j, t] = 1
                    rows.append((co, ">=", (float(q0) * sh.get((c, j), 0) / 100) * ((1 + float(gw)) ** dt[t])))
            for i in I:
                co = {("z", p, i, t): a[c, p] for p in P if (c, p) in a}
                if rl == "cr":
                    pk.append((("vr", c, i, t), w * pif))
                    co["vr", c, i, t] = 1
                    rows.append((co, ">=", 0))
                elif rl in ("cb", "ci"):
                    if sp_ == "1":
                        co.update({("xi", c, k, i, t): 1 for k in I if tc.get((i, k), 0) > 0})
                        co.update({("xi", c, i, k, t): -1 for k in I if tc.get((i, k), 0) > 0})
                    if rl == "cb":
                        co.update({("w", c, f, i, t): -1 for f, b in B if b == c})
                    rows.append((co, ">=", 0))
                elif rl == "cfr":
                    rows.append(({**{("w", b, c, i, t): 1 for f, b in B if f == c}, **{("xf", c, i, j, t): -1 for j in J}}, "=", 0))
                else:
                    pk.append((("e", c, i, t), -w * pxf))
                    e_co["e", c, i, t] = 1
                    co["e", c, i, t] = -1
                    co.update({("xf", c, i, j, t): -1 for j in J})
                    rows.append((co, ">=", 0))
        for i in I:
            for f, q, sn, bnd, dyn in qb_r:
                lim = su_m[t] if dyn == "1" else float(bnd)
                rows.append(({**{("w", b, f, i, t): at[b, q] for f2, b in B if f2 == f and at[b, q]}, **{("xf", f, i, j, t): -lim for j in J}}, sn, 0))
        rows += [(e_co, "<=", pa["eu"]), (v_co, "<=", pa["imu"])]
    sp = [(q, C, 0, None, v) for q, v in pk] + bsp
    return {"variables": [{"name": str(q), "type": tp, "lb": lo, "ub": hi} for q, tp, lo, hi, _ in sp], "objective": {"sense": "min", "coefficients": {str(q): v for q, _, _, _, v in sp if v}, "constant": 0}, "constraints": [{"name": f"c{q}", "coefficients": {str(k): v for k, v in c.items()}, "sense": s, "rhs": b} for q, (c, s, b) in enumerate(rows)]}
