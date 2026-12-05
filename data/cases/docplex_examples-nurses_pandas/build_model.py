def build_model():
    nurses = read_csv("data/nurses.csv")
    shifts = read_csv("data/shifts.csv")
    vacs = read_csv("data/vacations.csv")
    assocs = read_csv("data/associations.csv")
    incomps = read_csv("data/incompatibilities.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    dow_map = {"Monday": 0, "Tuesday": 1, "Wednesday": 2, "Thursday": 3, "Friday": 4, "Saturday": 5, "Sunday": 6}
    N = [r["nurse"] for r in nurses]
    pay = {r["nurse"]: float(r["pay_rate"]) for r in nurses}
    S, dow, wstart, wend, dur, min_req = [], {}, {}, {}, {}, {}
    for r in shifts:
        s = r["shift_id"]
        S.append(s)
        d = dow_map[r["day"].strip()]
        st, et = int(r["start_time"]), int(r["end_time"])
        ws = 24 * d + st
        we = 24 * d + et + (24 if st >= et else 0)
        dow[s], wstart[s], wend[s], dur[s], min_req[s] = d, ws, we, float(we - ws), float(r["min_req"])

    avg_w = sum(min_req[s] for s in S) / float(len(N))
    h_max = par["max_work_time"]

    x = {(i, s): f"x[{i},{s}]" for i in N for s in S}
    wt = {i: f"wt[{i}]" for i in N}
    wk = {i: f"wk[{i}]" for i in N}
    ov = {i: f"ov[{i}]" for i in N}
    un = {i: f"un[{i}]" for i in N}

    variables = [{"name": x[i, s], "type": "binary", "lb": 0, "ub": 1} for i in N for s in S]
    variables.extend([{"name": wt[i], "type": "continuous", "lb": 0, "ub": h_max} for i in N])
    variables.extend([{"name": wk[i], "type": "continuous", "lb": 0, "ub": None} for i in N])
    variables.extend([{"name": ov[i], "type": "continuous", "lb": 0, "ub": None} for i in N])
    variables.extend([{"name": un[i], "type": "continuous", "lb": 0, "ub": None} for i in N])

    obj = {**{wt[i]: pay[i] for i in N}, **{ov[i]: 1.0 for i in N}, **{un[i]: 1.0 for i in N}}
    rows = []
    for idx1, s1 in enumerate(S):
        for s2 in S[idx1 + 1:]:
            if wstart[s1] < wend[s2] and wstart[s2] < wend[s1]:
                for i in N:
                    rows.append(({x[i, s1]: 1.0, x[i, s2]: 1.0}, "<=", 1.0))
    for r in vacs:
        i, d = r["nurse"].strip(), dow_map[r["day"].strip()]
        for s in S:
            if dow[s] == d:
                rows.append(({x[i, s]: 1.0}, "=", 0.0))
    for r in assocs:
        i1, i2 = r["nurse_1"].strip(), r["nurse_2"].strip()
        for s in S:
            rows.append(({x[i1, s]: 1.0, x[i2, s]: -1.0}, "=", 0.0))
    for r in incomps:
        i1, i2 = r["nurse_1"].strip(), r["nurse_2"].strip()
        for s in S:
            rows.append(({x[i1, s]: 1.0, x[i2, s]: 1.0}, "<=", 1.0))
    for i in N:
        rows.append(({**{x[i, s]: -dur[s] for s in S}, wt[i]: 1.0}, "=", 0.0))
    for s in S:
        rows.append(({x[i, s]: 1.0 for i in N}, ">=", min_req[s]))
    for i in N:
        rows.append(({**{x[i, s]: -1.0 for s in S}, wk[i]: 1.0}, "=", 0.0))
        rows.append(({wk[i]: 1.0, ov[i]: -1.0, un[i]: 1.0}, "=", avg_w))

    constraints = [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
