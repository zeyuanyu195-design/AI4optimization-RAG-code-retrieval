def build_model():
    sh_rows = read_csv_rows("data/shifts.csv")[1:]
    nu_rows = read_csv_rows("data/nurses.csv")[1:]
    va_rows = read_csv_rows("data/vacations.csv")[1:]
    as_rows = read_csv_rows("data/associations.csv")[1:]
    in_rows = read_csv_rows("data/incompatibilities.csv")[1:]
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    hmax = par["max_weekly_hours"]

    dow_map = {"Monday": 0, "Tuesday": 1, "Wednesday": 2, "Thursday": 3, "Friday": 4, "Saturday": 5, "Sunday": 6}
    S, s_day, wstart, wend, dur, req = [], {}, {}, {}, {}, {}
    for sid, _, dy, st, et, mr, _ in sh_rows:
        st_f, et_f, dw = float(st), float(et), dow_map[dy]
        ws = 24.0 * dw + st_f
        we = 24.0 * dw + et_f + (24.0 if st_f >= et_f else 0.0)
        S.append(sid)
        s_day[sid], wstart[sid], wend[sid], dur[sid], req[sid] = dy, ws, we, we - ws, float(mr)

    N = [nm for nm, _, _, _ in nu_rows]
    pay = {nm: float(pr) for nm, _, _, pr in nu_rows}
    vac_days = set((nm, dy) for nm, dy in va_rows)
    P = list({(n1, n2): 1 for n1, n2 in as_rows})
    I_pairs = list({(n1, n2): 1 for n1, n2 in in_rows})
    C = [(S[a], S[b]) for a in range(len(S)) for b in range(a + 1, len(S)) if wstart[S[a]] < wend[S[b]] and wstart[S[b]] < wend[S[a]]]
    avg_s = sum(req[s] for s in S) / len(N)

    x = {(n, s): f"x[{n},{s}]" for n in N for s in S}
    y = {n: f"y[{n}]" for n in N}
    ov = {n: f"ov[{n}]" for n in N}
    un = {n: f"un[{n}]" for n in N}

    variables = [{"name": x[n, s], "type": "binary", "lb": 0, "ub": 1} for n in N for s in S]
    variables += [{"name": y[n], "type": "continuous", "lb": 0, "ub": hmax} for n in N]
    variables += [{"name": ov[n], "type": "continuous", "lb": 0, "ub": None} for n in N]
    variables += [{"name": un[n], "type": "continuous", "lb": 0, "ub": None} for n in N]

    obj = {}
    for n in N:
        obj[y[n]] = pay[n]
        obj[ov[n]] = 1.0
        obj[un[n]] = 1.0

    rows = []
    for n in N:
        for s1, s2 in C:
            rows.append(({x[n, s1]: 1, x[n, s2]: 1}, "<=", 1))
        for s in S:
            if (n, s_day[s]) in vac_days:
                rows.append(({x[n, s]: 1}, "=", 0))
        co_t = {y[n]: 1.0}
        co_d = {ov[n]: -1.0, un[n]: 1.0}
        for s in S:
            co_t[x[n, s]] = -dur[s]
            co_d[x[n, s]] = 1.0
        rows.append((co_t, "=", 0.0))
        rows.append((co_d, "=", avg_s))
    for n1, n2 in P:
        for s in S:
            rows.append(({x[n1, s]: 1, x[n2, s]: -1}, "=", 0))
    for n1, n2 in I_pairs:
        for s in S:
            rows.append(({x[n1, s]: 1, x[n2, s]: 1}, "<=", 1))
    for s in S:
        rows.append(({x[n, s]: 1 for n in N}, ">=", req[s]))

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)],
    }
