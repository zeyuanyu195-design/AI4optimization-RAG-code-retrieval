def build_model():
    dp, dm, rd, pp, ex, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("depots", "demands", "rental_durations", "depot_pairs", "expansion_options", "parameters")]
    par = {k: float(v) for k, v in pa}
    D, RD, NRD, cap = [], [], [], {}
    for d, ir, k in dp:
        D.append(d)
        cap[d] = float(k)
        (RD if ir == "1" else NRD).append(d)
    T = sorted(set(int(t) for _, t, _ in dm))
    nT = len(T)
    dem = {(d, int(t)): float(v) for d, t, v in dm}
    R, qr, mr, ps, po = [], {}, {}, {}, {}
    for r, q, m, s, o in rd:
        ri = int(r)
        R.append(ri)
        qr[ri], mr[ri], ps[ri], po[ri] = float(q), float(m), float(s), float(o)
    pct, ctr = {(a, b): float(p) for a, b, p, _ in pp}, {(a, b): float(c) for a, b, _, c in pp}
    E, edep, eadd, ecst, ereq = [], {}, {}, {}, {}
    for e, d, ak, fc, rq in ex:
        E.append(e)
        edep[e], eadd[e], ecst[e], ereq[e] = d, float(ak), float(fc), rq
    A = [(a, b) for a in D for b in D if a != b]
    au, ad, fd = par["pct_undamaged"], par["pct_damaged"], par["expected_damage_fee"]
    rev = {d: sum(qr[r] * (pct[d, d] * (ps[r] - mr[r] + fd) + sum(pct[d, b] * (po[r] - mr[r] + fd) for b in D if b != d)) for r in R) for d in D}

    C = "continuous"
    sp = [("n", C, 0, None)] + [(("z", e), "binary", 0, 1) for e in E]
    for d in D:
        for t in T:
            sp += [(("nu", d, t), C, 0, None), (("nd", d, t), C, 0, None), (("tr", d, t), C, 0, dem[d, t]), (("eu", d, t), C, 0, None), (("ed", d, t), C, 0, None), (("rp", d, t), C, 0, cap[d] if d in NRD else None)]
    for a, b in A:
        for t in T:
            sp += [(("tu", a, b, t), C, 0, None), (("td", a, b, t), C, 0, None)]
    Vn = {k: str(k) for k, *_ in sp}
    V = [{"name": Vn[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp]
    obj = {"n": -par["weekly_ownership_cost"], **{Vn["z", e]: -ecst[e] for e in E}, **{Vn["tr", d, t]: rev[d] for d in D for t in T}}
    for a, b in A:
        for t in T:
            obj[Vn["tu", a, b, t]] = -ctr[a, b]
            obj[Vn["td", a, b, t]] = -ctr[a, b]

    rows = []
    for d in D:
        for t in T:
            tm1 = (t - 1) % nT
            cu = {Vn["nu", d, t]: -1, Vn["eu", d, tm1]: 1, **{Vn["tu", a, d, tm1]: 1 for a in D if a != d}}
            cd = {Vn["nd", d, t]: -1, Vn["ed", d, tm1]: 1}
            if d in RD:
                cu[Vn["rp", d, tm1]] = 1
                cd.update({Vn["td", a, d, tm1]: 1 for a in D if a != d})
                rows.append(({Vn["rp", d, t]: 1, **{Vn["z", e]: -eadd[e] for e in E if edep[e] == d}}, "<=", cap[d]))
            for a in D:
                for r in R:
                    tk = Vn["tr", a, (t - r) % nT]
                    cu[tk] = cu.get(tk, 0) + au * pct[a, d] * qr[r]
                    cd[tk] = cd.get(tk, 0) + ad * pct[a, d] * qr[r]
            rows += [(cu, "=", 0), (cd, "=", 0), ({Vn["tr", d, t]: 1, Vn["eu", d, t]: 1, Vn["nu", d, t]: -1, **{Vn["tu", d, b, t]: 1 for b in D if b != d}}, "=", 0)]
            od = {Vn["ed", d, t]: 1, Vn["nd", d, t]: -1, **{Vn["td", d, b, t]: 1 for b in (RD if d in NRD else NRD)}}
            if d in RD:
                od[Vn["rp", d, t]] = 1
            rows.append((od, "=", 0))
    rows.append(({"n": -1, **{Vn["tr", d, 0]: qr[3] for d in D}, **{Vn["tr", d, 1]: qr[2] + qr[3] for d in D}, **{Vn["nu", d, 2]: 1 for d in D}, **{Vn["nd", d, 2]: 1 for d in D}}, "=", 0))
    for e in E:
        if ereq[e]:
            rows.append(({Vn["z", ereq[e]]: 1, Vn["z", e]: -1}, ">=", 0))
    rows.append(({Vn["z", e]: 1 for e in E}, "<=", par["max_expansions"]))
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
