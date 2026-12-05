def build_model():
    inst = read_json("data/instance.json")
    n, m = int(inst["n_jobs"]), int(inst["n_machines"])
    p = [[float(v) for v in row] for row in inst["processing_times"]]
    d = [float(v) for v in inst["due_dates"]]
    I, J = list(range(m)), list(range(n))
    M = sum(p[i][j] for i in I for j in J)
    x = {(j, k): f"x_{j}_{k}" for j in J for k in J}
    S = {(i, j): f"S_{i}_{j}" for i in I for j in J}
    V = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in x.values()]
    V += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in S.values()]
    V.append({"name": "C_max", "type": "continuous", "lb": 0, "ub": None})
    rows = []
    for j in J:
        rows.append(({"C_max": 1, S[m - 1, j]: -1}, ">=", p[m - 1][j]))
        rows.append(({S[m - 1, j]: 1}, "<=", d[j] - p[m - 1][j]))
        rows.append(({x[i_j, j]: 1 for i_j in J}, "<=", 1))
        rows.append(({x[j, k]: 1 for k in J}, "<=", 1))
        rows.append(({x[j, j]: 1}, "=", 0))
        for k in range(j + 1, n):
            rows.append(({x[j, k]: 1, x[k, j]: 1}, "<=", 1))
    for i in I:
        for j in J:
            for k in J:
                if j != k:
                    rows.append(({S[i, k]: 1, S[i, j]: -1, x[j, k]: -M}, ">=", p[i][j] - M))
    for i in range(m - 1):
        for j in J:
            rows.append(({S[i + 1, j]: 1, S[i, j]: -1}, "=", p[i][j]))
    rows.append(({x[j, k]: 1 for j in J for k in J}, "=", n - 1))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": {"C_max": 1}, "constant": 0},
        "constraints": [{"name": f"c{idx}", "coefficients": co, "sense": s, "rhs": b} for idx, (co, s, b) in enumerate(rows)],
    }
