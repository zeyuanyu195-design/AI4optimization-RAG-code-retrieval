def build_model():
    TE = [r["period"] for r in read_csv("data/periods.csv")]
    sec = read_csv("data/sectors.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    sb, tib, mb, eb, gnpb, cb = par["sb"], par["tib"], par["mb"], par["eb"], par["gnpb"], par["cb"]
    rho, r, g, gama, d, alpha = par["rho"], par["r"], par["g"], par["gama"], par["d"], par["alpha"]
    mgnp, mi, p, beta, ee, q, num = par["mgnp"], par["mi"], par["p"], par["beta"], par["ee"], par["q"], par["num"]

    J = [s["sector"] for s in sec]
    Jtr = [s["sector"] for s in sec if s["is_traded"] == "1"]
    kap = {s["sector"]: float(s["capital_output_ratio"]) for s in sec}
    vb = {s["sector"]: 0.0 if s["is_traded"] == "1" else gnpb for s in sec}
    ib = {s["sector"]: 0.0 if s["is_traded"] == "1" else tib for s in sec}

    nT = len(TE) - 1
    K = list(range(1, nT + 1))
    Q = list(range(nT + 1))
    delt = {k: (1.0 + rho) ** (-k) for k in K}
    exp_t = {k: eb * ((1.0 + ee) ** k) for k in K}
    dis = ((1.0 + r) ** (-nT)) * (1.0 - alpha) * (1.0 + g) / (r - g)

    C = "continuous"
    sp = [(("v", k, j), C, 0, None) for k in K for j in J]
    sp += [(("i", tq, j), C, ib[j] if tq == 0 else 0, ib[j] if tq == 0 else None) for tq in Q for j in J]
    sp += [(("ks", tq, j), C, 0 if tq == 0 else None, 0 if tq == 0 else None) for tq in Q for j in J]
    sp += [(("s", k), C, 0, None) for k in K]
    sp += [(("gnp", k), C, None, None) for k in K] + [(("m", k), C, None, None) for k in K]
    sp += [(("f", k), C, None, None if nT - k >= num else 0.0) for k in K]
    sp += [(("ti", tq), C, None, None) for tq in Q]
    sp += [(("c", tq), C, cb if tq == 0 else None, cb if tq == 0 else None) for tq in Q]
    sp.append((("fb",), C, None, None))
    N = {v: str(v) for v, *_ in sp}
    V = [{"name": N[v], "type": tp, "lb": lo, "ub": hi} for v, tp, lo, hi in sp]

    obj = {**{N["c", k]: delt[k] for k in K}, N["fb",]: -gama, N["gnp", nT]: d * dis}
    rows = []
    for tq in Q:
        rows.append(({N["ti", tq]: 1, **{N["i", tq, j]: -1 for j in J}}, "=", 0.0))
        if tq < nT:
            for j in J:
                rows.append(({N["ks", tq + 1, j]: 1, N["ks", tq, j]: -1, N["i", tq, j]: -1}, "=", 0.0))
            rows.append(({N["ti", tq + 1]: 1, N["ti", tq]: -(1.0 + beta)}, "<=", 0.0))
            rows.append(({N["ti", tq + 1]: 1, N["ti", tq]: -1.0}, ">=", 0.0))
            rows.append(({N["c", tq + 1]: 1, N["c", tq]: -(1.0 + p)}, ">=", 0.0))
    for k in K:
        rows.append(({N["gnp", k]: 1, **{N["v", k, j]: -1 for j in J}}, "=", 0.0))
        rows.append(({N["ti", k]: 1, N["s", k]: -1, N["f", k]: -1}, "=", 0.0))
        rows.append(({N["f", k]: 1, N["m", k]: -1, **{N["v", k, j]: 1 for j in Jtr}}, "=", -exp_t[k]))
        rows.append(({N["gnp", k]: 1, N["c", k]: -1, N["ti", k]: -1, N["f", k]: 1}, "=", 0.0))
        for j in J:
            rows.append(({N["v", k, j]: 1, N["ks", k, j]: -1.0 / kap[j]}, "<=", vb[j]))
        rows.append(({N["s", k]: 1, N["gnp", k]: -alpha}, "<=", sb - alpha * gnpb))
        rows.append(({N["m", k]: 1, N["gnp", k]: -mgnp, N["ti", k]: -mi}, ">=", mb - mgnp * gnpb - mi * tib))
        rows.append(({N["f", k]: 1, N["gnp", k]: -q}, "<=", 0.0))
    rows.append(({N["fb",]: 1, **{N["f", k]: -delt[k] for k in K}}, "=", 0.0))
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
