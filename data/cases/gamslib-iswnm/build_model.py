def build_model():
    nd, mo, ca, ar, lc, wc, lm, sp, rs, ri, ro, tr, rm, pa = [
        read_csv_rows(f"data/{f}.csv")[1:]
        for f in ("nodes", "months", "canals", "arcs", "link_canals", "width_curve", "link_monthly", "river_seepage", "rim_stations", "rim_inflows", "node_runoff", "tributaries", "reservoir_monthly", "parameters")
    ]
    par = {k: float(v) for k, v in pa}
    lf, a_sq, t_sec, kp, st, sa = par["canal_mile_feet"], par["sqft_per_acre"], par["seconds_per_month"], par["permeability"], par["taf_per_maf"], par["acre_feet_per_maf"]
    caf, cmft = t_sec / a_sq, lf / a_sq

    NB = [n for n, hb, _, _ in nd if hb == "1"]
    rcap = {n: float(rc) for n, _, rc, _ in nd if float(rc) > 0}
    ircont = {n: float(ic) for n, _, rc, ic in nd if float(rc) > 0}
    M = [m for m, _ in mo]
    MF = {m for m, fx in mo if fx == "1"}
    prv = {M[k]: M[k - 1] for k in range(len(M))}

    C, cn, ccap = [c for c, _, _ in ca], {c: n for c, n, _ in ca}, {c: float(cp) for c, _, cp in ca}
    A = [(u, v) for u, v in ar]
    ncap = {(u, v): float(cp) for u, v, cp, _, _ in lc}
    pts = [(float(x), float(y)) for _, x, y in wc]
    lm_map = {(u, v, m): (float(ma), float(px), float(hc), float(hw)) for u, v, m, ma, px, hc, hw in lm}
    cf = {}
    for u, v, cp, ln_s, wd_s in lc:
        cap, ln, wd = float(cp), float(ln_s), float(wd_s)
        ftn = sum(y0 + (wd - x0) * (y1 - y0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(pts, pts[1:]) if x0 <= wd < x1)
        ph = ln * lf * ftn * kp * caf
        for m in M:
            ma, px, hc, hw = lm_map.get((u, v, m), (0.0, 0.0, 0.0, 0.0))
            cf[u, v, m] = 1.0 - (ln * wd * cmft * px + ph * ma * (hc - hw)) / (cap * sa)

    seep = {(u, v, m): float(val) for u, v, m, val in sp}
    infl, run, rm_map = {(i, m): float(v) for i, m, v in ri}, {(n, m): float(v) for n, m, v in ro}, {(n, m): (float(lo), float(up), float(ev)) for n, m, lo, up, ev in rm}
    trib = {}
    for n, _, m, val in tr:
        trib[n, m] = trib.get((n, m), 0.0) + float(val)

    V, obj = [], {}
    for n, rc in rcap.items():
        for m in M:
            lo, up, _ = rm_map[n, m]
            nm = f"r[{n},{m}]"
            V.append({"name": nm, "type": "continuous", "lb": ircont[n] if m in MF else lo * rc / 100.0, "ub": ircont[n] if m in MF else up * rc / 100.0})
            obj[nm] = 1.0
    V += [{"name": f"c[{c},{m}]", "type": "continuous", "lb": 0.0, "ub": ccap[c]} for c in C for m in M]
    V += [{"name": f"f[{u},{v},{m}]", "type": "continuous", "lb": 0.0, "ub": ncap.get((u, v))} for u, v in A for m in M]

    rows = []
    for n in NB:
        iu, ov, oc, ir = [u for u, v in A if v == n], [v for u, v in A if u == n], [c for c in C if cn[c] == n], [i for i, nn in rs if nn == n]
        for m in M:
            co = {**{f"f[{n},{v},{m}]": 1.0 for v in ov}, **{f"c[{c},{m}]": 1.0 for c in oc}}
            rhs = sum(infl.get((i, m), 0.0) for i in ir) + run.get((n, m), 0.0) / st + trib.get((n, m), 0.0)
            for u in iu:
                co[f"f[{u},{n},{m}]"] = -cf[u, n, m] if (u, n) in ncap else -1.0
                if (u, n) not in ncap:
                    rhs -= seep.get((u, n, m), 0.0) / st
            if n in rcap:
                co[f"r[{n},{m}]"], co[f"r[{n},{prv[m]}]"] = 1.0, -1.0
                rhs -= rm_map[n, m][2] / st
            if co:
                rows.append({"name": f"b[{n},{m}]", "coefficients": co, "sense": "=", "rhs": rhs})
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": rows}
