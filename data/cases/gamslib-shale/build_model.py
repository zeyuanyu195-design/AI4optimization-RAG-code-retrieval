def build_model():
    pe, cm, pr, un, io, uu, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("periods", "commodities", "processes", "units", "io_matrix", "unit_use", "parameters")]
    par = {k: float(v) for k, v in pa}
    y0, th, ps, nutot, kbpd, dyr, hrs, baf, ems, caps, bxh, bxw, bxl, rfs, rho, zeta, lead, bfl, bfr, nS = [
        par[k] for k in "y0 theta ps nutot kbpd days hrs baf ems caps boxh boxw boxl rfs rho zeta lead bflag bfr nseg".split()
    ]
    lag, K = int(bfl), int(nS)
    I, od = list(range(1, K + 1)), {p: k + 1 for k, (p, *_) in enumerate(pe)}
    T = [p for p, op, _ in pe if op == "1"]
    TB = [tf for tf in od if any(od[tf] < od[t] for t in T)]
    ncap = {p: kbpd * dyr / 1000 * float(mx) for p, op, mx in pe if op == "1"}
    dt = {t: (y0 + th * od[t]) - y0 for t in T}
    dl = {t: (1 + rho) ** (-dt[t]) for t in T}
    G, p0, esc, lm, pm, bgc = {r[1]: [] for r in cm}, {}, {}, {}, {}, {}
    for c, kd, v1, v2, v3, v4, v5 in cm:
        G[kd].append(c)
        p0[c], esc[c], lm[c], pm[c], bgc[c] = float(v1), float(v2), float(v3), float(v4), float(v5)
    CS, CRS, CRR, CRG, CI, CC, ER = [G[k] for k in "syncrude shale rwater gwater inter canyon emission".split()]
    CF, CW = CS + G["final"], CRR + CRG
    wb, fk = {c: baf * lm[c] / K for c in CW}, {(c, k): (p0[c] / baf) * (1 + (2 * k - 1) * (pm[c] - 1) / (2 * K)) for c in CW for k in I}
    opc, nu = {p: float(o) for p, o, *_ in pr}, {u: caps * nutot * float(cs) / (float(ds) * dyr) for u, cs, ds in un}
    P, PMU, PDU = list(opc), [p for p, _, m, _ in pr if m == "1"], [p for p, _, _, u in pr if u == "1"]
    M, a, b = list(nu), {(c, p): float(v) for c, p, v in io}, {(u, p): float(v) for u, p, v in uu}
    ebm, sig = ems / (bxh * bxw * bxl * hrs * dyr), (1 + rho) ** lead * rho / (1 - (1 + rho) ** (-zeta))
    CT = "continuous"
    pk = [("z", p, t) for p in P for t in T] + [("x", c, t) for c in CF for t in T] + [("us", c, t) for c in CRS for t in T] + [("h", m, tf) for m in M for tf in TB]
    sp = [(k, CT, 0, None) for k in pk] + [(("uur", c, k, t), CT, 0, wb[c]) for c in CRR for k in I for t in T] + [(("uug", c, k), CT, 0, wb[c]) for c in CRG for k in I]
    N = {k: str(k) for k, *_ in sp}
    V = [{"name": N[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp]
    az = {(c, t): {N["z", p, t]: v for (cc, p), v in a.items() if cc == c} for c in p0 for t in T}
    obj = {**{N["uug", c, k]: -fk[c, k] for c in CRG for k in I}, **{N["h", m, tf]: -th * sig * nu[m] * sum(dl[t] for t in T if od[tf] < od[t]) for m in M for tf in TB}}
    for t in T:
        w, d = th * dl[t], dt[t]
        obj.update({**{N["x", c, t]: w * p0[c] * (1 + esc[c]) ** d for c in CF}, **{N["uur", c, k, t]: -w * fk[c, k] * (1 + esc[c]) ** d for c in CRR for k in I}})
        obj.update({N["z", p, t]: -w * (opc[p] + ps * sum(a.get((c, p), 0) for c in CS)) for p in P})
    rows = []
    for t in T:
        rows += [({**az[c, t], N["us", c, t]: 1}, "=", 0) for c in CRS] + [({**az[c, t], **{N["uur", c, k, t]: 1 for k in I}}, "=", 0) for c in CRR]
        rows += [(az[c, t], "=", 0) for c in CI] + [({**az[c, t], N["x", c, t]: -1}, "=", 0) for c in CF]
        rows += [({k: ebm * v for k, v in az[c, t].items()}, "<=", lm[c] - bgc[c]) for c in ER]
        rows += [({**{N["z", p, t]: b[m, p] for p in P if (m, p) in b}, **{N["h", m, tf]: -1 for tf in TB if od[tf] < od[t]}}, "<=", 0) for m in M]
    rows += [({**{k: v for t in T for k, v in az[c, t].items()}, **{N["uug", c, k]: 1 for k in I}}, "=", 0) for c in CRG]
    rows.append(({N["z", p, t]: 1 for p in PDU for t in T[:lag]}, "=", 0))
    rows += [({**{N["z", p, t]: 1 for p in PDU for t in T[lag:r + 1]}, **{N["z", p, t]: -bfr for p in PMU for t in T[:r - lag + 1]}}, "<=", 0) for r in range(lag, len(T))]
    rows += [({k: th * v for t in T for k, v in az[c, t].items()}, "<=", lm[c]) for c in CC] + [({N["us", c, t]: th for t in T}, "<=", rfs * lm[c]) for c in CRS]
    rows += [({N["x", c, t]: 1, **({N["x", c, T[r - 1]]: -1} if r else {})}, "<=", ncap[t]) for r, t in enumerate(T) for c in CS]
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": r} for i, (c, s, r) in enumerate(rows)]}
