def build_model():
    yr, ld, ag, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("years", "lands", "ages", "parameters")]
    p = {k: float(v) for k, v in pa}
    T = [int(y) for (y,) in yr]
    L, ga, gy = [int(l) for l, _, _ in ld], {int(l): float(a) for l, a, _ in ld}, {int(l): float(y) for l, _, y in ld}
    K, KD, n0 = [int(k) for k, _, _ in ag], [int(k) for k, d, _ in ag if int(d) == 1], {int(k): float(c) for k, _, c in ag}
    t1, tH, k1, k2, kM = T[0], T[-1], K[0], KD[0], K[-1]
    sby, inst = p["sb_yield"], p["installment"]

    s, gb, gs, bb, bs, ot, u, hs, nb, pi = [{t: f"v{w}_{t}" for t in T} for w in range(10)]
    g = {(t, l): f"g{t}_{l}" for t in T for l in L}
    x = {(t, k): f"x{t}_{k}" for t in T for k in K}
    names = [d[t] for d in (s, gb, gs, bb, bs, ot, u, hs, nb, pi) for t in T] + list(g.values()) + list(x.values())
    V = [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in names]
    obj = {**{pi[t]: 1.0 for t in T}, **{u[t]: -inst * (p["loan_term"] - (tH - t + 1)) for t in T}}

    rows = [({x[t1, k]: 1}, "=", n0[k]) for k in K]
    rD = p["bl_price"] * p["birthrate"] / 2 + p["milk_price"] - p["cow_cost"]
    for t in T:
        rows.append(({nb[t]: 1, x[t, k1]: 1, **{x[t, k]: 1 for k in KD}, **{u[d]: -1 for d in T if d <= t}}, "<=", p["housing_cap"]))
        rows.append(({**{x[t, k]: p["gr_intake"] for k in KD}, gb[t]: -1, gs[t]: 1, **{g[t, l]: -1 for l in L}}, "<=", 0))
        rows.append(({**{x[t, k]: p["sb_intake"] for k in KD}, bb[t]: -1, bs[t]: 1, s[t]: -1}, "<=", 0))
        for l in L:
            rows.append(({g[t, l]: 1}, "<=", gy[l] * ga[l]))
        rows.append(({s[t]: 1 / sby, nb[t]: p["hf_land"], x[t, k1]: p["hf_land"], **{g[t, l]: 1 / gy[l] for l in L}, **{x[t, k]: 1 for k in KD}}, "<=", p["land_cap"]))
        rows.append(({nb[t]: p["hf_labor"], x[t, k1]: p["hf_labor"], **{x[t, k]: p["cow_labor"] for k in KD}, **{g[t, l]: p["gr_labor"] / gy[l] for l in L}, s[t]: p["sb_labor"] / sby, ot[t]: -1}, "<=", p["labor_cap"]))
        rows.append(({nb[t]: 1, hs[t]: 1, **{x[t, k]: -p["birthrate"] / 2 for k in KD}}, "=", 0))
        rows.append(({pi[t]: 1, **{x[t, k]: -rD for k in KD}, hs[t]: -p["hf_price"], x[t, kM]: -p["cow_price"], gs[t]: -p["gr_price"], bs[t]: -p["sb_price"], gb[t]: p["gr_cost"], bb[t]: p["sb_cost"], ot[t]: p["overtime_cost"], nb[t]: p["hf_cost"], x[t, k1]: p["hf_cost"], **{g[t, l]: p["gr_land_cost"] / gy[l] for l in L}, s[t]: p["sb_land_cost"] / sby, **{u[d]: inst for d in T if d <= t}}, "=", -p["regular_time_cost"]))
    for t in T[1:]:
        rows.append(({x[t, k1]: 1, nb[t - 1]: -(1 - p["hf_decay"])}, "=", 0))
        rows.append(({x[t, k2]: 1, x[t - 1, k1]: -(1 - p["hf_decay"])}, "=", 0))
        for k in KD:
            rows.append(({x[t, k + 1]: 1, x[t - 1, k]: -(1 - p["cow_decay"])}, "=", 0))
    rows.append(({x[tH, k]: 1 for k in KD}, ">=", p["min_final_cows"]))
    rows.append(({x[tH, k]: 1 for k in KD}, "<=", p["max_final_cows"]))
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s0, "rhs": b} for i, (c, s0, b) in enumerate(rows)]}
