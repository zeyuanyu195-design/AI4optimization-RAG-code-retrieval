def build_model():
    pe_r, lc_r, mn_r, cm_r, un_r, pr_r, io_r, cp_r, rd_r, pa_r = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("periods", "locations", "mines", "commodities", "units", "processes", "io_matrix", "capacities", "rail_distances", "parameters")]
    pa = {k: float(v) for k, v in pa_r}
    th, rh, nq, s3, s4 = pa["theta"], pa["rho"], int(pa["n_levels"]), pa["s3"], pa["s4"]
    sig, rf, rv, C = rh / (1 - (1 + rh) ** (-pa["zeta"])), pa["rail_fix"], pa["rail_var"], "continuous"
    T, TE = [p for p, _ in pe_r], [p for p, e in pe_r if e == "1"]
    wt = {t: th * (1 + rh) ** (-th * (h + 1)) for h, t in enumerate(T)}
    I, J, site, sub, sh, pt = [], [], {}, {}, {}, {}
    for kd, l, st, sb_, s_, pk_ in lc_r:
        (I if kd == "p" else J).append(l)
        site[l], sub[l], sh[l] = float(st), float(sb_), float(s_)
        pt[l] = rf + rv * float(pk_) if float(pk_) > 0 else 0
    IM = [(m, c, float(pl), float(ph), pa["rlev"] * float(wm) / nq / th, float(ex)) for m, c, pl, ph, wm, ex in mn_r]
    P, PI, up, bp, rd = [], [], {}, {}, {}
    for p, u, bu, ir in pr_r:
        P.append(p)
        PI += [p] * (ir == "1")
        up[p], bp[p] = u, float(bu)
    a, cap0 = {(c, p): float(v) for c, p, v in io_r}, {(u, i): float(v) for u, i, v in cp_r}
    for kd, u, v, km in rd_r:
        d = rf + rv * float(km) if float(km) > 0 else 0
        rd[kd, u, v] = d
        if kd == "pp":
            rd[kd, v, u] = d
    pk, bsp, rows = [], [], []
    for u, ex, hh, ph, bt in un_r:
        knots = [(0, 0.5 ** (float(bt) - 1) - 1), (1, 1), (s3, s3), (s4, s4 * pa["pen4"])]
        if ex == "1":
            for h, te in enumerate(TE):
                wc = sig * float(ph) * sum(wt[t] for t in TE[h:])
                for i in I:
                    bsp.append((("y", u, i, te), "binary", 0, 1, 0))
                    pk += [(("s", u, g, i, te), wc * site[i] * cm) for g, (_, cm) in enumerate(knots)]
                    rows.append(({**{("s", u, g, i, te): 1 for g in range(4)}, ("y", u, i, te): -1}, "=", 0))
        for ht, t in enumerate(T):
            act = [tau for h2, tau in enumerate(T) if tau in TE and h2 <= ht] if (ex == "1" and t in TE) else []
            for i in I:
                co = {("z", p, i, t): bp[p] for p in P if up[p] == u}
                co.update({("s", u, g, i, tau): -sm * float(hh) for tau in act for g, (sm, _) in enumerate(knots) if sm})
                rows.append((co, "<=", cap0.get((u, i), 0)))
    for ht, t in enumerate(T):
        w, e_co = wt[t], {}
        for i in I:
            pk += [(("z", p, i, t), 0) for p in P]
            rows.append(({("z", p, i, t): 1 for p in PI}, "<=", pa["iron"]))
        for m, _, pl, ph, _, ex in IM:
            pk += [(("w", m, q, t), w * (pl + (ph - pl) * ((q / (nq - 1)) ** ex))) for q in range(nq)] + [(("xm", m, i, t), w * rd.get(("mp", m, i), 0)) for i in I]
            rows.append(({**{("w", m, q, t): 1 for q in range(nq)}, **{("xm", m, i, t): -1 for i in I}}, ">=", 0))
        for c, rl, en, p0, rc, pi, px in cm_r:
            p0f, rcf, pif, pxf = float(p0), float(rc), float(pi), float(px)
            base = min(rcf, p0f + (rcf - p0f) * ht / (len(T) - 1)) if rcf > 0 else p0f
            if rl == "cf":
                for j in J:
                    pk.append((("v", c, j, t), w * (pt[j] + pif)))
                    rows.append(({**{("x", c, i, j, t): 1 for i in I}, ("v", c, j, t): 1}, ">=", pa["dt"] * (1 + pa["rse"] / 100) * sh[j] * ((1 + pa["gd"] / 100) ** (th * (ht + 1)))))
            for i in I:
                co = {("z", p, i, t): a[c, p] for p in P if (c, p) in a}
                if rl == "cr":
                    pk.append((("u", c, i, t), w * base * (1 - sub[i] * (en == "1"))))
                    co["u", c, i, t] = 1
                elif rl == "cm":
                    pk.append((("vr", c, i, t), w * (pt[i] + pif)))
                    co["vr", c, i, t] = 1
                    co.update({("xm", m, i, t): 1 for m, cm, *_ in IM if cm == c})
                elif rl == "ci":
                    pk += [(("xn", c, i, k, t), w * rd.get(("pp", i, k), 0)) for k in I if k != i]
                    co.update({("xn", c, k, i, t): 1 for k in I if k != i})
                    co.update({("xn", c, i, k, t): -1 for k in I if k != i})
                elif rl == "cf":
                    pk += [(("x", c, i, j, t), w * rd.get(("pm", i, j), 0)) for j in J] + [(("e", c, i, t), w * (pt[i] - pxf))]
                    e_co["e", c, i, t] = 1
                    co["e", c, i, t] = -1
                    co.update({("x", c, i, j, t): -1 for j in J})
                rows.append((co, ">=", 0))
        rows.append((e_co, "<=", pa["eu"]))
    for m, _, _, _, wb, _ in IM:
        for q in range(nq):
            rows.append(({("w", m, q, t): 1 for t in T}, "<=", wb))
    sp = [(q, C, 0, None, v) for q, v in pk] + bsp
    return {"variables": [{"name": str(q), "type": tp, "lb": lo, "ub": hi} for q, tp, lo, hi, _ in sp], "objective": {"sense": "min", "coefficients": {str(q): v for q, _, _, _, v in sp if v}, "constant": 0}, "constraints": [{"name": f"c{q}", "coefficients": {str(k): v for k, v in c.items()}, "sense": s, "rhs": b} for q, (c, s, b) in enumerate(rows)]}
