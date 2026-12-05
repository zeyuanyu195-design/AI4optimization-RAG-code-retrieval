def build_model():
    rows = read_csv("data/prices.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    t_train = int(params["training_days"])
    max_stocks = params["max_stocks"]

    D = list({r["date"]: 1 for r in rows})
    S = list({r["symbol"]: 1 for r in rows})
    pr = {(r["date"], r["symbol"]): float(r["price"]) for r in rows}

    n_dates = len(D)
    avg = {s: sum(pr[d, s] for d in D) / n_dates for s in S}
    tot_avg = sum(avg[s] for s in S)
    wt = {s: avg[s] / tot_avg for s in S}
    idx = {d: sum(wt[s] * pr[d, s] for s in S) for d in D}
    DS = D[:t_train]

    p = {s: f"p[{s}]" for s in S}
    w = {s: f"w[{s}]" for s in S}
    sp = {d: f"slpos[{d}]" for d in DS}
    sn = {d: f"slneg[{d}]" for d in DS}

    variables = (
        [{"name": p[s], "type": "binary", "lb": 0, "ub": 1} for s in S]
        + [{"name": w[s], "type": "continuous", "lb": 0, "ub": None} for s in S]
        + [{"name": sp[d], "type": "continuous", "lb": 0, "ub": None} for d in DS]
        + [{"name": sn[d], "type": "continuous", "lb": 0, "ub": None} for d in DS]
    )
    obj = {**{sp[d]: 1.0 for d in DS}, **{sn[d]: 1.0 for d in DS}}
    constraints = []
    for d in DS:
        co = {w[s]: pr[d, s] for s in S}
        co[sp[d]] = -1.0
        co[sn[d]] = 1.0
        constraints.append({"name": f"deffit[{d}]", "coefficients": co, "sense": "=", "rhs": idx[d]})
    for s in S:
        constraints.append({"name": f"defpick[{s}]", "coefficients": {w[s]: 1.0, p[s]: -1.0}, "sense": "<=", "rhs": 0.0})
    constraints.append({"name": "defnumstock", "coefficients": {p[s]: 1.0 for s in S}, "sense": "<=", "rhs": max_stocks})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": constraints,
    }
