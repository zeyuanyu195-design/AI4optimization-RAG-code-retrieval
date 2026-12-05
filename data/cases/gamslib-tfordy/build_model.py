def build_model():
    pa, sp, sc, ag, ia, ef, mf, pe, cm, pr, ioR, mi, mu = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("parameters", "species", "site_classes", "age_classes", "initial_age_distribution", "existing_forest_yield", "managed_forest_yield", "periods", "commodities", "processes", "process_io", "mills", "mill_usage")]
    par = {k: float(v) for k, v in pa}
    rho, plen = par["discount_rate"], par["period_length_years"]
    S, K = {s: float(v) for s, v in sp}, {k: float(v) for k, v in sc}
    ay = {a: float(y) for a, y in ag}
    AT = list(ay)
    pos = {a: i for i, a in enumerate(AT)}
    pct = {(a, s): float(v) for a, s, v in ia}
    U = [a for a in AT if any((a, s) in pct for s in S)]
    iad = {(u, s): pct.get((u, s), 0) / sum(pct.get((a, s), 0) for a in U) / 100 for u in U for s in S}
    yef = {(a, s, c): float(y) for a, s, c, y in ef if float(y)}
    ymf = {(a, k, s, c): float(y) for a, k, s, c, y in mf if float(y)}
    TE, T = [e for e, _ in pe], [e for e, fl in pe if fl == "1"]
    tq = {t: q for q, t in enumerate(T)}
    CL, CF = [c for c, r, _ in cm if r == "log"], [c for c, r, _ in cm if r == "final"]
    price = {c: float(p) for c, _, p in cm}
    pc, nu = {p: float(v) for p, v in pr}, {m: float(v) for m, v in mi}
    io, use = {(c, p): float(v) for c, p, v in ioR}, {(m, p): float(v) for m, p, v in mu}
    sgm, life = rho / (1 - (1 + rho) ** (-par["mill_life_years"])), round(par["mill_life_years"] / plen)
    yw = {(T[q], u, s, c): y for u in U for q in range(len(T)) if pos[u] + q < len(AT) for (a, s, c), y in yef.items() if a == AT[pos[u] + q]}
    yv = {(T[a], TE[b], s, c, k): y for a in range(len(T)) for b in range(len(TE)) if (b > a and TE[b] in T) or b - a == 3 for (g, k, s, c), y in ymf.items() if g == AT[b - a - 1]}
    W, VP = sorted({(u, t) for t, u, _, _ in yw}), sorted({(t, e) for t, e, _, _, _ in yv})
    keys = [("w", s, k, u, t) for u, t in W for s in S for k in K] + [("v", s, k, t, e) for t, e in VP for s in S for k in K] + [("r", c, e) for c in CL for e in TE] + [(x, p, t) for x, P in (("z", pc), ("h", nu), ("x", CF)) for p in P for t in T]
    N = {k: str(k) for k in keys}
    V = [{"name": n, "type": "continuous", "lb": 0, "ub": None} for n in N.values()]
    obj, rows, cc, cp = {}, [], par["cutting_cost_per_m3"], par["planting_cost_per_ha"]
    for q, t in enumerate(T):
        dl = (1 + rho) ** (-plen * q)
        obj.update({**{N["x", c, t]: dl * price[c] for c in CF}, **{N["z", p, t]: -dl * pc[p] for p in pc}, **{N["r", c, t]: -dl * cc for c in CL}, **{N["v", s, k, t, e]: -dl * cp for tt, e in VP if tt == t for s in S for k in K}})
        for m in nu:
            for tp in T[max(0, q - life + 1):q + 1]:
                obj[N["h", m, tp]] = obj.get(N["h", m, tp], 0) - dl * sgm * nu[m]
    for s in S:
        for k in K:
            for u in U:
                rows.append(("efs", {N["w", s, k, u, t]: plen for uu, t in W if uu == u}, "<=", iad[(u, s)] * K[k] * S[s]))
            for t in T:
                rows.append(("pfs", {**{N["v", s, k, t, e]: 1 for tt, e in VP if tt == t}, **{N["w", s, k, u, t]: -1 for u, tt in W if tt == t}, **{N["v", s, k, tp, t]: -1 for tp, e in VP if e == t}}, "<=", 0))
    for c in CL:
        for b, e in enumerate(TE):
            rows.append(("lbal", {N["r", c, e]: 1, **{N["v", s, k, t, e]: -yv[(t, e, s, c, k)] for t, tt in VP if tt == e for s in S for k in K if (t, e, s, c, k) in yv}, **{N["w", s, k, u, t]: -yw[(t, u, s, c)] for u, t in W if t == e for s in S for k in K if (t, u, s, c) in yw}}, "=", 0))
            if b > 0:
                rows.append(("sy2", {N["r", c, e]: 1, N["r", c, TE[b - 1]]: -1}, ">=", 0))
    for q, t in enumerate(T):
        for c in price:
            co = {N["z", p, t]: io[(c, p)] for p in pc if (c, p) in io}
            if c in CL:
                co[N["r", c, t]] = 1
            if c in CF:
                co[N["x", c, t]] = -1
            rows.append(("bal", co, ">=", 0))
        for m in nu:
            rows.append(("cap", {**{N["z", p, t]: use[(m, p)] for p in pc if (m, p) in use}, **{N["h", m, tp]: -1 for tp in T[max(0, q - life + 1):q + 1]}}, "<=", 0))
    rows.append(("wbnd", {N["w", s, k, u, t]: 1 for u, t in W if ay[u] + plen * tq[t] <= par["max_protected_cut_age_years"] for s in S for k in K}, "=", 0))
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"{t}_{i}", "coefficients": c, "sense": s, "rhs": b} for i, (t, c, s, b) in enumerate(rows)]}
