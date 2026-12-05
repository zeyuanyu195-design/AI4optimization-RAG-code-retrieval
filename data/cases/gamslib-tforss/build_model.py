def build_model():
    cm, sp, sc, ag, ym, pr, io, mi, mu, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("commodities", "species", "site_classes", "age_classes", "managed_forest_yield", "processes", "process_io", "mills", "mill_usage", "parameters")]
    par = {k: float(v) for k, v in pa}
    C, CL, CF = [c for c, _, _ in cm], [c for c, r, _ in cm if r == "log"], [c for c, r, _ in cm if r == "final"]
    pd = {c: float(p) for c, r, p in cm if r == "final"}
    land, scd = {s: float(v) for s, v in sp}, {k: float(v) for k, v in sc}
    S, K, AT = list(land), list(scd), [a for (a,) in ag]
    age = {a: par["age_step_years"] * (i + 1) for i, a in enumerate(AT)}
    pc, nu = {p: float(v) for p, v in pr}, {m: float(v) for m, v in mi}
    ymf = {(a, k, s, c): float(v) for a, k, s, c, v in ym}
    aio, bu = {(c, p): float(v) for c, p, v in io}, {(m, p): float(v) for m, p, v in mu}
    rho = par["discount_rate"]
    crf = rho / (1 - (1 + rho) ** (-par["plant_life_years"]))

    v = {(s, k, a): f"v[{s},{k},{a}]" for s in S for k in K for a in AT}
    rv, z, h, x = {c: f"r[{c}]" for c in CL}, {p: f"z[{p}]" for p in pc}, {m: f"h[{m}]" for m in nu}, {c: f"x[{c}]" for c in CF}
    vs = [(v[s, k, a], 0) for s in S for k in K for a in AT] + [(rv[c], None) for c in CL] + [(z[p], 0) for p in pc] + [(h[m], None) for m in nu] + [(x[c], 0) for c in CF] + [(nm, None) for nm in ("phik", "phir", "phix", "phil", "phip")]
    V = [{"name": n, "type": "continuous", "lb": lb, "ub": None} for n, lb in vs]

    rows = [({**{v[s, k, a]: -ymf[a, k, s, c] for s in S for k in K for a in AT if (a, k, s, c) in ymf}, rv[c]: 1}, "=", 0) for c in CL]
    for c in C:
        co = {z[p]: aio[c, p] for p in pc if (c, p) in aio}
        if c in CL:
            co[rv[c]] = 1
        if c in CF:
            co[x[c]] = -1
        rows.append((co, ">=", 0))
    rows += [({**{z[p]: bu[m, p] for p in pc if (m, p) in bu}, h[m]: -1}, "=", 0) for m in nu]
    rows += [({v[s, k, a]: age[a] for a in AT}, "<=", land[s] * scd[k]) for s in S for k in K]
    rows += [({**{h[m]: -crf * nu[m] for m in nu}, "phik": 1}, "=", 0), ({**{z[p]: -pc[p] for p in pc}, "phir": 1}, "=", 0), ({**{x[c]: -pd[c] for c in CF}, "phix": 1}, "=", 0), ({**{rv[c]: -par["cutting_cost_per_m3"] for c in CL}, "phil": 1}, "=", 0), ({**{v[s, k, a]: -par["planting_cost_per_ha"] * (1 + rho) ** age[a] for s in S for k in K for a in AT}, "phip": 1}, "=", 0)]
    return {"variables": V, "objective": {"sense": "max", "coefficients": {"phix": 1, "phik": -1, "phir": -1, "phil": -1, "phip": -1}, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
