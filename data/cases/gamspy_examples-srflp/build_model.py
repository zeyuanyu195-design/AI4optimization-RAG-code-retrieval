def build_model():
    mach_rows = read_csv("data/machines.csv")
    flow_rows = read_csv("data/flows.csv")

    I = [r["machine"] for r in mach_rows]
    ln = {r["machine"]: float(r["length"]) for r in mach_rows}
    fl = {(r["machine_1"], r["machine_2"]): float(r["flow"]) for r in flow_rows}

    L = sum(ln[i] for i in I)
    IJ = [(I[p], I[q]) for p in range(len(I)) for q in range(p + 1, len(I))]

    x = {i: f"x[{i}]" for i in I}
    delta = {(i, j): f"delta[{i},{j}]" for i, j in IJ}
    dist = {(i, j): f"dist[{i},{j}]" for i, j in IJ}
    b = {(i, j): f"b[{i},{j}]" for i, j in IJ}

    variables = [{"name": x[i], "type": "continuous", "lb": 0.5 * ln[i], "ub": L - 0.5 * ln[i]} for i in I]
    variables.extend([{"name": delta[i, j], "type": "continuous", "lb": None, "ub": None} for i, j in IJ])
    variables.extend([{"name": dist[i, j], "type": "continuous", "lb": 0.0, "ub": None} for i, j in IJ])
    variables.extend([{"name": b[i, j], "type": "binary", "lb": 0, "ub": 1} for i, j in IJ])

    obj = {}
    for i, j in IJ:
        w = fl.get((i, j), 0.0) + fl.get((j, i), 0.0)
        if w != 0.0:
            obj[dist[i, j]] = w

    constraints = []
    for i, j in IJ:
        M = 2.0 * L - (ln[i] + ln[j])
        constraints.extend([
            {"name": f"defdelta[{i},{j}]", "coefficients": {delta[i, j]: 1.0, x[i]: -1.0, x[j]: 1.0}, "sense": "=", "rhs": 0.0},
            {"name": f"abs_ge_pos[{i},{j}]", "coefficients": {dist[i, j]: 1.0, delta[i, j]: -1.0}, "sense": ">=", "rhs": 0.0},
            {"name": f"abs_ge_neg[{i},{j}]", "coefficients": {dist[i, j]: 1.0, delta[i, j]: 1.0}, "sense": ">=", "rhs": 0.0},
            {"name": f"abs_le_pos[{i},{j}]", "coefficients": {dist[i, j]: 1.0, delta[i, j]: -1.0, b[i, j]: M}, "sense": "<=", "rhs": M},
            {"name": f"abs_le_neg[{i},{j}]", "coefficients": {dist[i, j]: 1.0, delta[i, j]: 1.0, b[i, j]: -M}, "sense": "<=", "rhs": 0.0},
            {"name": f"no_overlap[{i},{j}]", "coefficients": {dist[i, j]: 1.0}, "sense": ">=", "rhs": 0.5 * (ln[i] + ln[j])},
        ])

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
