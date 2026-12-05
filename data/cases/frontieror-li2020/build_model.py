def build_model():
    d = read_json("data/instance.json")
    gp, ip, it = d["global_parameters"], d["instance_parameters"], d["interdiction_parameters"]
    th, sg, al, be, ga = gp["theta"], gp["sigma"], gp["alpha"], gp["beta"], gp["gamma"]
    ap, bp, gp_ = gp["alpha_prime"], gp["beta_prime"], gp["gamma_prime"]
    nI, n1, n2, km, B = ip["num_customers"], ip["num_level1_facilities"], ip["num_level2_facilities"], ip["k_max"], ip["total_interdiction_budget"]
    I, S1, S2, F, K, KP = range(nI), range(n1), range(n2), range(n1 + n2), range(km + 1), range(1, km + 1)
    h1, h2, d1, d2 = [{0: 0, **{int(k): v for k, v in it[q].items()}} for q in ("interdiction_cost_level1_h1", "interdiction_cost_level2_h2", "capacity_reduction_level1_d1", "capacity_reduction_level2_d2")]
    z, c1, f2, ds = d["customers"]["demands"], d["level1_facilities"]["capacity_type1"], d["level2_facilities"], d["distances"]
    cs1, cs2, sx, sy = f2["capacity_type1"], f2["capacity_type2"], f2["x_coordinates"], f2["y_coordinates"]
    l1, l2 = ds["customer_to_level1_facility"], ds["customer_to_level2_facility"]
    lf = list(ds["level1_to_level2_facility"]) + [[((sx[j] - sx[f]) ** 2 + (sy[j] - sy[f]) ** 2) ** 0.5 for f in S2] for j in S2]
    M, C = max(ap + sg * gp_, bp, gp_) * 2.0, "continuous"
    tiers = ((S1, c1, d1, "p", "a", 0), (S2, cs1, d2, "r", "b", n1), (S2, cs2, d2, "t", "g", n1))
    sp = [(("x", j, k), "binary", 0, 1) for j in F for k in K]
    sp += [(("l", i), C, None, ap + sg * gp_) for i in I] + [(("m", i), C, None, bp) for i in I] + [(("n", j), C, None, gp_) for j in F]
    for J, _, _, yn, wn, _ in tiers:
        sp += [((yn, j), C, -M, 0) for j in J] + [((wn, j, k), C, -M, 0) for j in J for k in KP]
    pk = [("u", i, j) for i in I for j in F] + [("v", i, j) for i in I for j in S2] + [("w", j, f) for j in F for f in S2]
    sp += [(k, C, 0, None) for k in pk + [("d", i) for i in I] + [("e", i) for i in I] + [("f", j) for j in F]]
    N = {k: str(k) for k, *_ in sp}
    rows = [({N["x", j, k]: 1 for k in K}, "=", 1) for j in F]
    rows.append(({**{N["x", j, k]: h1[k] for j in S1 for k in K}, **{N["x", n1 + j, k]: h2[k] for j in S2 for k in K}}, "<=", B))
    obj, sd = {}, {}
    for i in I:
        li, mi = N["l", i], N["m", i]
        obj[li], obj[mi], sd[N["d", i]], sd[N["e", i]] = th * z[i], (1 - th) * z[i], ap + sg * gp_, bp
        for j in S1:
            c = l1[i][j] * al
            sd[N["u", i, j]] = c
            rows.append(({li: 1, N["n", j]: -sg, N["p", j]: 1}, "<=", c))
        for j in S2:
            c = l2[i][j] * be
            sd[N["u", i, n1 + j]] = sd[N["v", i, j]] = c
            rows.extend([({li: 1, N["n", n1 + j]: -sg, N["r", j]: 1}, "<=", c), ({mi: 1, N["t", j]: 1}, "<=", c)])
        rows.extend([({**{N["u", i, j]: 1 for j in F}, N["d", i]: 1}, "=", th * z[i]), ({**{N["v", i, j]: 1 for j in S2}, N["e", i]: 1}, "=", (1 - th) * z[i])])
    for j in F:
        sd[N["f", j]] = gp_
        for f in S2:
            c = lf[j][f] * ga
            sd[N["w", j, f]] = c
            rows.append(({N["n", j]: 1, N["t", f]: 1}, "<=", c))
        rows.append(({**{N["u", i, j]: sg for i in I}, **{N["w", j, f]: -1 for f in S2}, N["f", j]: -1}, "=", 0))
    for J, cap, dr, yn, wn, off in tiers:
        for j in J:
            yj, cj = N[yn, j], cap[j]
            obj[yj] = cj
            for k in KP:
                xk, wk = N["x", off + j, k], N[wn, j, k]
                obj[wk] = -cj * dr[k]
                rows.extend([({wk: 1, yj: -1, xk: -M}, ">=", -M), ({wk: 1, yj: -1, xk: M}, "<=", M), ({wk: 1, xk: M}, ">=", 0)])
            fl = {**{N["v", i, j]: 1 for i in I}, **{N["w", f, j]: 1 for f in F}} if yn == "t" else {N["u", i, off + j]: 1 for i in I}
            rows.append(({**fl, **{N["x", off + j, k]: cj * dr[k] for k in KP}}, "<=", cj))
    for k, v in obj.items():
        sd[k] = -v
    rows.append((sd, "=", 0))
    return {"variables": [{"name": N[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp], "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
