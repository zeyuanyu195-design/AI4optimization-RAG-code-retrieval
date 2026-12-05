def build_model():
    nurses = read_csv_rows("data/nurses.csv")[1:]
    W = [r[0] for r in read_csv_rows("data/weeks.csv")[1:]]
    D = [r[0] for r in read_csv_rows("data/days.csv")[1:]]
    S = [r[0] for r in read_csv_rows("data/shifts.csv")[1:]]
    dem = {(d, s): float(v) for d, s, v in read_csv_rows("data/demand.csv")[1:]}
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}

    N = [n for n, _ in nurses]
    NS = [n for n, r in nurses if r == "senior"]
    NJ = [n for n, r in nurses if r == "junior"]

    keys = (
        [("x", n, w, d, s) for n in N for w in W for d in D for s in S]
        + [("y", n, w, d) for n in N for w in W for d in D]
        + [("u", n, w) for n in N for w in W]
        + [("q", n, w) for n in N for w in W]
        + [("f", n, w) for n in N for w in W]
        + [("z", w, d, s) for w in W for d in D for s in S]
        + [("v", j, w, d, s) for j in NJ for w in W for d in D for s in S]
    )
    VN = {k: str(k) for k in keys}
    variables = [{"name": VN[k], "type": "binary", "lb": 0, "ub": 1} for k in keys]

    obj = {}
    for n in N:
        for w in W:
            obj[VN["q", n, w]] = par["cost_incomplete"]
            obj[VN["f", n, w]] = par["cost_night"]
    for j in NJ:
        for w in W:
            for d in D:
                for s in S:
                    obj[VN["v", j, w, d, s]] = par["cost_unsupervised"]

    rows = []
    for w in W:
        for d in D:
            for s in S:
                rows.append(({VN["x", n, w, d, s]: 1 for n in N}, ">=", dem[d, s]))
                for n in NS:
                    rows.append(({VN["z", w, d, s]: 1, VN["x", n, w, d, s]: -1}, ">=", 0))
                co_or = {VN["z", w, d, s]: 1}
                for n in NS:
                    co_or[VN["x", n, w, d, s]] = -1
                rows.append((co_or, "<=", 0))
                for j in NJ:
                    vj, xj, zw = VN["v", j, w, d, s], VN["x", j, w, d, s], VN["z", w, d, s]
                    rows.append(({vj: 1, xj: -1, zw: 1}, ">=", 0))
                    rows.append(({vj: 1, xj: -1}, "<=", 0))
                    rows.append(({vj: 1, zw: 1}, "<=", 1))

    for n in N:
        tot_y = {VN["y", n, w, d]: 1 for w in W for d in D}
        rows.append((tot_y, ">=", par["min_days"]))
        rows.append((tot_y.copy(), "<=", par["max_days"]))
        rows.append(({VN["u", n, w]: 1 for w in W}, "<=", par["max_weekends"]))
        for w in W:
            for d in D:
                co_d = {VN["y", n, w, d]: 1}
                for s in S:
                    co_d[VN["x", n, w, d, s]] = -1
                rows.append((co_d, "=", 0))
            un, sat, sun = VN["u", n, w], VN["y", n, w, "sat"], VN["y", n, w, "sun"]
            qn, fn, fri_n = VN["q", n, w], VN["f", n, w], VN["x", n, w, "fri", "night"]
            rows.append(({un: 1, sat: -1}, ">=", 0))
            rows.append(({un: 1, sun: -1}, ">=", 0))
            rows.append(({un: 1, sat: -1, sun: -1}, "<=", 0))
            rows.append(({qn: 1, sat: -1, sun: 1}, ">=", 0))
            rows.append(({qn: 1, sat: 1, sun: -1}, ">=", 0))
            rows.append(({qn: 1, sat: -1, sun: -1}, "<=", 0))
            rows.append(({qn: 1, sat: 1, sun: 1}, "<=", 2))
            rows.append(({fn: 1, fri_n: -1, un: 1}, ">=", 0))
            rows.append(({fn: 1, fri_n: -1}, "<=", 0))
            rows.append(({fn: 1, un: 1}, "<=", 1))

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)],
    }
