def build_model():
    T = [int(r["period_id"]) for r in read_csv("data/periods.csv")]
    J = [int(r["channel_id"]) for r in read_csv("data/channels.csv")]
    hq = {int(r["channel_id"]): float(r["headline_quota"]) for r in read_csv("data/headline_quota.csv")}
    sq = {int(r["period_id"]): float(r["support_quota"]) for r in read_csv("data/support_quota.csv")}
    pr_rows = read_csv("data/promo_requirements.csv")
    pairs = [(int(r["sender_channel_id"]), int(r["target_channel_id"])) for r in pr_rows]
    rc = {(int(r["sender_channel_id"]), int(r["target_channel_id"])): float(r["required_count"]) for r in pr_rows}
    pen = {(int(r["period_id"]), int(r["channel_id"])): float(r["penalty_weight"]) for r in read_csv("data/penalized_headline.csv")}
    cad = read_csv("data/cadence_rules.csv")

    out_t = {j: [] for j in J}
    inc_s = {u: [] for u in J}
    for j, u in pairs:
        out_t[j].append(u)
        inc_s[u].append(j)

    A = {(t, j): f"A[{t},{j}]" for t in T for j in J}
    B = {(t, j): f"B[{t},{j}]" for t in T for j in J}
    P = {(t, j, u): f"P[{t},{j},{u}]" for t in T for j, u in pairs}

    variables = (
        [{"name": A[t, j], "type": "binary", "lb": 0, "ub": 1} for t in T for j in J]
        + [{"name": B[t, j], "type": "binary", "lb": 0, "ub": 1} for t in T for j in J]
        + [{"name": P[t, j, u], "type": "binary", "lb": 0, "ub": 1} for t in T for j, u in pairs]
    )

    obj = {A[t, j]: w for (t, j), w in pen.items() if w != 0.0}
    rows = []
    for t in T:
        rows.append(({A[t, j]: 1.0 for j in J}, "=", 1.0))
    for j in J:
        rows.append(({A[t, j]: 1.0 for t in T}, "=", hq[j]))
    for t in T:
        rows.append(({B[t, j]: 1.0 for j in J}, "=", sq[t]))
    for t in T:
        for j in J:
            rows.append(({A[t, j]: 1.0, B[t, j]: 1.0, **{P[t, j, u]: 1.0 for u in out_t[j]}}, "=", 1.0))
    for t in T:
        for j, u in pairs:
            rows.append(({B[t, u]: 1.0, P[t, j, u]: -1.0}, ">=", 0.0))
    for j, u in pairs:
        rows.append(({P[t, j, u]: 1.0 for t in T}, "=", rc[j, u]))
    for t in T:
        for u in J:
            rows.append(({P[t, j, u]: 1.0 for j in inc_s[u]}, "<=", 1.0))
    for r in cad:
        tg, sn = r["target"].strip(), "<=" if r["sense"].strip() == "LE" else ">="
        j, st, sp, ln, rhs = int(r["channel_id"]), int(r["start_period"]), int(r["step"]), int(r["length"]), float(r["rhs"])
        ws = [st + sp * s for s in range(ln)]
        co = {}
        for t in ws:
            if tg == "B":
                co[B[t, j]] = co.get(B[t, j], 0.0) + 1.0
            elif tg == "AB":
                co[A[t, j]] = co.get(A[t, j], 0.0) + 1.0
                co[B[t, j]] = co.get(B[t, j], 0.0) + 1.0
            else:
                for u in out_t[j]:
                    co[P[t, j, u]] = co.get(P[t, j, u], 0.0) + 1.0
        rows.append((co, sn, rhs))

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)],
    }
