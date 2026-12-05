def build_model():
    pt_rows = read_csv("data/processing_times.csv")
    rt_rows = read_csv("data/machine_routes.csv")

    J = sorted({int(r["job"]) for r in pt_rows})
    I = sorted({int(r["machine"]) for r in pt_rows})
    S = sorted({int(r["stage"]) for r in rt_rows})

    dur = {(int(r["job"]), int(r["machine"])): float(r["duration"]) for r in pt_rows}
    route = {(int(r["job"]), int(r["stage"])): int(r["machine"]) for r in rt_rows}
    M = sum(dur.values())

    x = {(j, i): f"x[{j},{i}]" for j in J for i in I}
    y = {(j, k, i): f"y[{j},{k},{i}]" for j in J for k in J if k != j for i in I}

    variables = [{"name": "C", "type": "continuous", "lb": 0, "ub": None}]
    variables += [{"name": x[j, i], "type": "continuous", "lb": 0, "ub": None} for j in J for i in I]
    variables += [{"name": y[j, k, i], "type": "binary", "lb": 0, "ub": 1} for j in J for k in J if k != j for i in I]

    rows = []
    for j in J:
        for s in S[1:]:
            mc, mp = route[j, s], route[j, s - 1]
            rows.append(({x[j, mc]: 1.0, x[j, mp]: -1.0}, ">=", dur[j, mp]))

    for j in J:
        for k in J:
            if k != j:
                for i in I:
                    rows.append(({x[j, i]: 1.0, x[k, i]: -1.0, y[j, k, i]: M}, ">=", dur[k, i]))
                    rows.append(({x[j, i]: -1.0, x[k, i]: 1.0, y[j, k, i]: -M}, ">=", dur[j, i] - M))

    s_last = S[-1]
    for j in J:
        ml = route[j, s_last]
        rows.append(({"C": 1.0, x[j, ml]: -1.0}, ">=", dur[j, ml]))

    constraints = [{"name": f"c{idx}", "coefficients": co, "sense": sn, "rhs": rh} for idx, (co, sn, rh) in enumerate(rows)]
    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {"C": 1.0}, "constant": 0.0},
        "constraints": constraints,
    }
