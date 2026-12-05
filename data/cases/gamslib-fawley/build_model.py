def build_model():
    cm, crd, fp, un, prc, py, trf, rcp, qb, prp, qs, pa = [
        read_csv_rows(f"data/{f}.csv")[1:]
        for f in ("commodities", "crudes", "final_products", "units", "processes", "process_yields",
                  "transfers", "recipes", "quality_blends", "properties", "quality_specs", "parameters")
    ]
    par = {k: float(v) for k, v in pa}
    m3, ocpb = par["m3tob"], par["pbmg"] * par["ppb"]
    C, CI, pimp, inv, g0 = [], [], {}, {}, {}
    for c, _, iim, pim, iv, gv in cm:
        C.append(c)
        inv[c], g0[c] = float(iv), float(gv)
        if iim == "1":
            CI.append(c)
            pimp[c] = float(pim)
    CR, sup, pcr, trc, g = [], {}, {}, {}, dict(g0)
    for cr, sp, pb, tr, gv in crd:
        CR.append(cr)
        sup[cr], trc[cr], g[cr], pcr[cr] = float(sp), float(tr), float(gv), float(pb) * m3 / float(gv)
    CF, dem, pf = [f for f, _, _ in fp], {f: float(d) for f, d, _ in fp}, {f: float(p) for f, _, p in fp}
    K, kp, oc = [k for k, _, _, _ in un], {k: float(c) * float(d) / m3 for k, c, _, d in un}, {k: float(o) * m3 for k, _, o, _ in un}
    P, ku = [p for p, _ in prc], {p: k for p, k in prc}
    ap, at = {(c, p): float(v) for c, p, v in py}, {(c, t): float(v) for c, t, v in trf}
    TR = sorted({t for _, t, _ in trf})
    rec = {(f, c, r): float(v) for f, c, r, v in rcp}
    CFR = {f for f, _, _, _ in rcp}
    CFQ, REC = [f for f in CF if f not in CFR], sorted({(f, r) for f, _, r, _ in rcp})
    BP, prop = [(f, c) for f, c in qb], {(c, s): float(v) for c, s, v in prp}
    ch = {**{(c, "weight"): 1.0 for c in C}, **{(c, "volume"): (1.0 / g0[c] if g0[c] > 0 else 0.0) for c in C}}
    bp = {p: 1.0 / sum(-ap[c, p] * g[c] for c in C if ap.get((c, p), 0.0) < 0) for p in P}
    CFM = sorted({(f, "weight") for f in CFQ} | {(f, m) for f, _, _, m, _ in qs if f in CFQ})

    sp = ([(("u", c), 0.0, sup[c]) for c in CR] + [(("z", p), 0.0, None) for p in P] + [(("cap", k), 0.0, kp[k]) for k in K]
          + [(("tr", t), 0.0, None) for t in TR] + [(("im", c), 0.0, None) for c in CI] + [(("bq", c, f), 0.0, None) for f, c in BP]
          + [(("rb", f, r), 0.0, None) for f, r in REC] + [(("q", f, m), 0.0, None) for f, m in CFM] + [(("sl", f), dem[f], dem[f]) for f in CF])
    N = {k: str(k) for k, _, _ in sp}
    V = [{"name": N[k], "type": "continuous", "lb": lo, "ub": hi} for k, lo, hi in sp]
    obj = {**{N["sl", f]: pf[f] for f in CF}, **{N["cap", k]: -oc[k] for k in K}, N["q", "motor-gas", "volume"]: -ocpb,
           **{N["u", c]: -(pcr[c] + trc[c]) for c in CR}, **{N["im", c]: -pimp[c] for c in CI}}

    rows = []
    for c in C:
        co = {**{N["z", p]: ap[c, p] for p in P if (c, p) in ap}, **{N["tr", t]: at[c, t] for t in TR if (c, t) in at},
              **{N["bq", c, f]: -1.0 for f, c2 in BP if c2 == c}, **{N["rb", f, r]: -rec[f, c, r] for f, r in REC if (f, c, r) in rec}}
        if c in sup:
            co[N["u", c]] = 1.0
        if c in pimp:
            co[N["im", c]] = 1.0
        if co or inv[c]:
            rows.append((co, "=", inv[c]))
    for k in K:
        rows.append(({N["cap", k]: 1.0, **{N["z", p]: -bp[p] for p in P if ku[p] == k}}, "=", 0.0))
    for f in CF:
        co = {N["sl", f]: 1.0, N["q", f, "weight"]: -1.0} if f in CFQ else {N["sl", f]: 1.0, **{N["rb", f, r]: -sum(rec.get((f, c, r), 0.0) for c in C) for f2, r in REC if f2 == f}}
        rows.append((co, "=", 0.0))
    for f, m in CFM:
        rows.append(({N["q", f, m]: 1.0, **{N["bq", c, f]: -ch[c, m] for f2, c in BP if f2 == f and ch[c, m]}}, "=", 0.0))
    for f, lim, s, m, val in qs:
        co = {N["q", f, m]: -float(val), **{N["bq", c, f]: prop[c, s] * ch[c, m] for f2, c in BP if f2 == f and prop.get((c, s), 0.0) * ch[c, m]}}
        rows.append((co, ">=" if lim == "lower" else "<=", 0.0))

    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0},
            "constraints": [{"name": f"c{i}", "coefficients": co, "sense": s, "rhs": b} for i, (co, s, b) in enumerate(rows)]}
