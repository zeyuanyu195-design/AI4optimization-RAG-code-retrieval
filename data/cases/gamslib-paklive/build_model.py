def build_model():
    cr, lv, se, nu, ci, li, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("crops", "livestock", "seasons", "nutrients", "crop_io", "livestock_io", "parameters")]
    par = {k: float(v) for k, v in pa}
    C = [c for c, *_ in cr]
    pr = {c: float(p) for c, p, _, _ in cr}
    br = {c: float(b) for c, _, b, _ in cr}
    uc = {c: (float(u) if u.strip() else None) for c, _, _, u in cr}
    H = [h for h, *_ in lv]
    gm = {h: float(g) for h, g, _ in lv}
    ba = {h: float(b) for h, _, b in lv}
    T = [t for t, *_ in se]
    waf = {t: float(w) for t, w, _ in se}
    flab = {t: float(l) for t, _, l in se}
    N = [n for n, *_ in nu]
    rc = {n: float(r) for n, r, _ in nu}
    eff = {n: float(e) for n, _, e in nu}
    Ntr = [n for n in N if eff[n] > 0]
    A = {(f, p, c): float(v) for f, p, c, v in ci}
    B = {(f, p, h): float(v) for f, p, h, v in li}
    fs, wc, lc, cmx, wpup, dc = par["farm_size"], par["water_cost"], par["labor_cost"], par["max_credit"], par["max_water_purchase"], par["draft_cost"]
    crev = {c: -pr[c] * A.get(("yield", "annual", c), 0.0) for c in C}

    sp = [(("xc", c), uc[c]) for c in C] + [(("wp", t), wpup) for t in T]
    sp += [(("xr", n, t), None) for n in N for t in T] + [(("xl", t), None) for t in T]
    sp += [(("xt", n, t), None) for n in Ntr for t in T] + [("dh", None)] + [(("xh", h), None) for h in H]
    VN = {k: str(k) for k, _ in sp}
    V = [{"name": VN[k], "type": "continuous", "lb": 0.0, "ub": hi} for k, hi in sp]

    obj = {**{VN["xc", c]: crev[c] for c in C if crev[c]}, **{VN["xh", h]: gm[h] for h in H if gm[h]}}
    obj.update({**{VN["xl", t]: -lc for t in T}, **{VN["wp", t]: -wc for t in T}, **{VN["xr", n, t]: -rc[n] for n in N for t in T}, VN["dh"]: -dc})

    rows = []
    for t in T:
        rows.append(({VN["xc", c]: A["landuse", t, c] for c in C if ("landuse", t, c) in A}, "<=", fs))
        rows.append(({**{VN["xc", c]: A["irrwat", t, c] for c in C if ("irrwat", t, c) in A}, VN["wp", t]: -1.0}, "<=", fs * waf[t]))
        rows.append(({**{VN["xc", c]: A["labor", t, c] for c in C if ("labor", t, c) in A}, **{VN["xh", h]: B["labor", t, h] for h in H if ("labor", t, h) in B}, VN["xl", t]: -1.0}, "<=", flab[t]))
        rows.append(({**{VN["xc", c]: A["draftpower", t, c] for c in C if ("draftpower", t, c) in A}, **{VN["xh", h]: B["draftpower", t, h] for h in H if ("draftpower", t, h) in B}}, "<=", 0.0))

    rows.append(({**{VN["xc", c]: br[c] for c in C if br[c]}, **{VN["xh", h]: -ba[h] for h in H if ba[h]}, VN["dh"]: -1.0}, "<=", 0.0))
    rows.append(({
        **{VN["xc", c]: A["credit", "annual", c] for c in C if ("credit", "annual", c) in A},
        **{VN["xh", h]: B["credit", "annual", h] for h in H if ("credit", "annual", h) in B},
        **{VN["xr", n, t]: rc[n] for n in N for t in T},
        **{VN["xl", t]: lc for t in T},
        **{VN["wp", t]: wc for t in T},
        VN["dh"]: dc,
    }, "<=", cmx))

    for n in N:
        for i, t in enumerate(T):
            co = {**{VN["xc", c]: -A[n, t, c] for c in C if (n, t, c) in A}, **{VN["xh", h]: -B[n, t, h] for h in H if (n, t, h) in B}, VN["xr", n, t]: 1.0}
            if n in Ntr:
                co[VN["xt", n, T[(i - 1) % len(T)]]] = eff[n]
            rows.append((co, ">=", 0.0))

    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
