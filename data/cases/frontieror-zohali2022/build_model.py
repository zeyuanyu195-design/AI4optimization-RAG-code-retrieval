def build_model():
    d = read_json("data/instance.json")
    n, m = int(d["num_tasks"]), int(d["num_stations"])
    V, K = list(range(1, n + 1)), list(range(1, m + 1))
    t = {i: float(d["processing_times"][i - 1]) for i in V}
    tau, mu = d["forward_setup_times"], d["backward_setup_times"]
    E = [(int(a), int(b)) for a, b in d["precedence_relations"]]
    ds, dp = {i: set() for i in V}, {i: set() for i in V}
    for i, j in E:
        ds[i].update([j])
        dp[j].update([i])
    Fs, Ps = {i: set(ds[i]) for i in V}, {i: set(dp[i]) for i in V}
    for _ in range(n):
        for i in V:
            Fs[i].update([u for v in list(Fs[i]) for u in ds[v]])
            Ps[i].update([u for v in list(Ps[i]) for u in dp[v]])
    tot = sum(t.values())
    rc = tot / m
    c_lo = int(rc) + (rc > int(rc))
    c_hi = tot + (n - 1) * max(float(tau[i][j]) for i in range(n) for j in range(n)) + max(float(mu[i][j]) for i in range(n) for j in range(n))
    if "cycle_time" in d:
        c_hi = max(c_hi, float(d["cycle_time"]))
    Ei, Li = {}, {}
    for i in V:
        re, rl = (t[i] + sum(t[j] for j in Ps[i])) / c_hi, (t[i] + sum(t[j] for j in Fs[i])) / c_hi
        Ei[i], Li[i] = max(1, int(re) + (re > int(re))), min(m, m + 1 - (int(rl) + (rl > int(rl))))
    FS = {i: list(range(Ei[i], Li[i] + 1)) for i in V}
    FSs = {i: set(FS[i]) for i in V}
    FT = {k: [i for i in V if k in FSs[i]] for k in K}
    Vs = set(V)
    A = {i: {j for j in V if i != j and not (FSs[i] & FSs[j])} for i in V}
    FF = {i: Vs - (Fs[i] - ds[i]) - Ps[i] - A[i] - {i} for i in V}
    FB = {i: Vs - Fs[i] - A[i] for i in V}
    G = {(i, j, k) for k in K for i in FT[k] for j in FT[k] if j in FF[i]}
    H = {(i, j, k) for k in K for i in FT[k] for j in FT[k] if j in FB[i]}
    sp = [(("x", i, k), "binary", 0, 1) for i in V for k in FS[i]]
    sp += [(("z", i), "integer", Ei[i], Li[i]) for i in V] + [(("r", i), "integer", len(Ps[i]) + 1, n - len(Fs[i])) for i in V]
    sp += [(("g", i, j, k), "binary", 0, 1) for k in K for i in FT[k] for j in FT[k] if (i, j, k) in G]
    sp += [(("h", i, j, k), "binary", 0, 1) for k in K for i in FT[k] for j in FT[k] if (i, j, k) in H] + [("c", "continuous", c_lo, c_hi)]
    N = {k: str(k) for k, *_ in sp}
    rows = []
    for i in V:
        rows.append(({N["x", i, k]: 1 for k in FS[i]}, "=", 1))
        rows.append(({**{N["x", i, k]: k for k in FS[i]}, N["z", i]: -1}, "=", 0))
        for k in FS[i]:
            rows.append(({N["x", i, k]: -1, **{N["g", i, j, k]: 1 for j in FT[k] if (i, j, k) in G}, **{N["h", i, j, k]: 1 for j in FT[k] if (i, j, k) in H}}, "=", 0))
            rows.append(({N["x", i, k]: -1, **{N["g", u, i, k]: 1 for u in FT[k] if (u, i, k) in G}, **{N["h", u, i, k]: 1 for u in FT[k] if (u, i, k) in H}}, "=", 0))
        for j in FF[i]:
            cs = FSs[i] & FSs[j]
            if cs:
                bm = n - len(Fs[i]) - len(Ps[j])
                rows.append(({N["r", i]: 1, N["r", j]: -1, **{N["g", i, j, k]: bm for k in cs if (i, j, k) in G}}, "<=", bm - 1))
    for i, j in E:
        rows.append(({N["r", i]: 1, N["r", j]: -1}, "<=", -1))
        rows.append(({N["z", i]: 1, N["z", j]: -1}, "<=", 0))
    for k in K:
        rows.append(({N["h", i, j, k]: 1 for i in FT[k] for j in FT[k] if (i, j, k) in H}, "=", 1))
        rows.append(({"c": -1, **{N["x", i, k]: t[i] for i in FT[k]}, **{N["g", i, j, k]: float(tau[i - 1][j - 1]) for i in FT[k] for j in FT[k] if (i, j, k) in G}, **{N["h", i, j, k]: float(mu[i - 1][j - 1]) for i in FT[k] for j in FT[k] if (i, j, k) in H}}, "<=", 0))
        for j in FT[k]:
            if (j, j, k) in H:
                rows.append(({**{N["x", i, k]: 1 for i in FT[k] if i != j}, N["h", j, j, k]: n - m + 1}, "<=", n - m + 1))
        rows.append(({N["x", i, k]: 1 for i in FT[k]}, ">=", 1))
    return {"variables": [{"name": N[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp], "objective": {"sense": "min", "coefficients": {"c": 1}, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
