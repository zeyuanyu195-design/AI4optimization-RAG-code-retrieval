def build_model():
    cm, mp, pe, cl, pi, en_r, fn, un, cr, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("commodities", "mcp", "periods", "labor", "pig_io", "nutrients", "fert_nutrients", "upland_req", "recipes", "parameters")]
    Lp, Lu, mha, jpk, gq, lsup, kc, hdr, aqc, aqo, hym, rcr, gm = [float(v) for _, v in pa]
    CA = [r[0] for r in cm]
    C, G, CU, CP, CS, CF = [[r[0] for r in cm if ch in r[1]] for ch in "CGUPSF"]
    d = {r[0]: [float(x) for x in r[2:]] for r in cm}
    yv, sq = {a: d[a][0] / jpk / 1000 for a in CA}, {s: h for s, h, _, _ in mp}
    SS = [(s, "normal") for s in sq] + [(s, "high") for s, h in sq.items() if h == "1"]
    X = {k: k[0] + k[1] for k in SS}
    m = {(s, c): 0.0 for s in sq for c in C}
    m.update({(s, c): float(v) for s, _, c, v in mp})
    lu, cxp, pio = {(t, c): float(v) for t, c, v in cl}, {k: float(c) for k, c, _, _ in pi}, {(a, k): float(v) for k, _, a, v in pi}
    EN, mult, nup = [e for e, _ in en_r], {e: float(v) for e, v in en_r}, {(a, e): float(v) for a, e, v in un}
    enc = {(f, e): 0.0 for f in CF for e in EN}
    for f, _, pc, e, ut in fn:
        enc[f, e] += float(ut) * float(pc) / 100
    fq, sy, sr, er = {}, {}, {}, "e-rice"
    for c in C:
        cn, cp_, ck = [d[c][i] * yv[c] / 100 for i in (12, 13, 14)]
        fq[c, EN[1]], fq[c, EN[2]], fq[c, EN[0]] = cn * d[c][17], cn, hdr * cn * (1 - d[c][17])
        fq[c, EN[3]], fq[c, EN[4]] = cp_ * (1 - d[c][15]), ck * (1 - d[c][16]) - d[c][18] * kc / mha / 1e6
    for s, f in SS:
        w, hf = X[s, f], f == "high"
        for c in C:
            sy[c, w] = yv[c] * (hym if hf else 1) * m[s, c]
        sy["straw", w] = sum(d[c][2] * sy[c, w] for c in C if c != er)
        sy["rapes-c", w] = rcr * sy["rapeseed", w]
        for e in EN:
            sr[w, e] = sum(fq[c, e] * (mult[e] if hf else 1) * m[s, c] for c in C) - d[er][2] * sy[er, w] * enc["c-straw", e] / 100 * m[s, er]
    crec = {(a, f): float(v) for a, f, v in cr}
    crec.update({(f, f): 1 for f in CF if not any(ff == f for _, ff in crec)})
    W = list(X.values())
    sp = [(w, 0, None) for w in W] + [(w + a, 0, None) for w, A in (("u", CU), ("p", cxp), ("g", G), ("f", CF), ("a", CS)) for a in A] + [("b" + a, 0, d[a][7] or None) for a in CP] + [("s" + a, d[a][4], None) for a in CS]
    V = [{"name": n, "type": "continuous", "lb": l, "ub": u} for n, l, u in sp]
    obj = {**{"s" + a: d[a][3] for a in CS}, **{"a" + a: (aqc if a in C else aqo) * d[a][3] for a in CS}, **{X[s, f]: -sum(d[c][1] * m[s, c] for c in C) for s, f in SS}, **{"p" + k: -cxp[k] for k in cxp}, **{"f" + f: -d[f][8] for f in CF}, **{"b" + a: -d[a][6] for a in CP}}
    rows = [({X[s, f]: sum(lu.get((t, c), 0) * m[s, c] for c in C) / float(dy) for s, f in SS}, "<=", (1 + float(adj)) * lsup) for t, dy, adj in pe] + [({**{w: sr[w, e] for w in W}, **{"u" + a: 0.001 * nup[a, e] for a in CU if (a, e) in nup}, **{"f" + f: -0.01 * enc[f, e] for f in CF}}, "<=", 0) for e in EN]
    for a in CA:
        co = {**{w: sy[a, w] for w in W if sy.get((a, w), 0)}, **{"p" + k: pio[a, k] for k in cxp if (a, k) in pio}, **{"f" + f: -crec[a, f] for f in CF if (a, f) in crec}}
        if a in CP: co["b" + a] = 1
        if a in G: co["g" + a] = -1
        if a == "g-feed": co.update({"g" + g: 1 for g in G})
        if a in CU: co["u" + a] = d[a][5]
        if a in CS: co["s" + a], co["a" + a] = -1, -1
        if co: rows.append((co, ">=", 0))
    rows += [({**{X[s, f]: 0.001 * sum(d[c][9] * m[s, c] for c in C) for s, f in SS}, **{"s" + a: d[a][10] for a in CS}, **{"a" + a: d[a][11] for a in CS}, "bamm-bi": -1}, ">=", 0), ({w: 1 for w in W}, "<=", Lp), ({"u" + a: 1 for a in CU}, "<=", Lu), ({X[s, f]: (1 - gm) * m[s, "gm-seeds"] - gm * m[s, "g-manure"] for s, f in SS}, ">=", 0), ({"s" + g: 1 for g in G}, ">=", gq)]
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"r{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
