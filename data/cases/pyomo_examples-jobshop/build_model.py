def build_model():
    I = [r["job"] for r in read_csv("data/jobs.csv")]
    S = [r["stage"] for r in read_csv("data/stages.csv")]
    dur_rows = read_csv("data/durations.csv")
    tau = {(r["job"], r["stage"]): float(r["duration"]) for r in dur_rows}

    T = sum(tau.values())
    pre = {(i, S[q]): sum(tau.get((i, S[m]), 0.0) for m in range(q)) for i in I for q in range(len(S))}
    tot = {i: sum(tau.get((i, s), 0.0) for s in S) for i in I}
    L = [(I[a], I[b], s) for a in range(len(I)) for b in range(a + 1, len(I)) for s in S if tau.get((I[a], s), 0.0) > 0 and tau.get((I[b], s), 0.0) > 0]

    t = {i: f"t[{i}]" for i in I}
    y = {(i, k, j): f"y[{i},{k},{j}]" for (i, k, j) in L}

    variables = [{"name": "ms", "type": "continuous", "lb": 0, "ub": None}]
    variables += [{"name": t[i], "type": "continuous", "lb": 0, "ub": T} for i in I]
    variables += [{"name": y[q], "type": "binary", "lb": 0, "ub": 1} for q in L]

    objective = {"sense": "min", "coefficients": {"ms": 1}, "constant": 0}

    constraints = []
    for i in I:
        constraints.append({"name": f"feas[{i}]", "coefficients": {"ms": 1, t[i]: -1}, "sense": ">=", "rhs": tot[i]})

    for (i, k, j) in L:
        m1 = T + pre[(i, j)] + tau[(i, j)] - pre[(k, j)]
        m2 = T + pre[(k, j)] + tau[(k, j)] - pre[(i, j)]
        constraints.append({"name": f"disj_ik[{i},{k},{j}]", "coefficients": {t[i]: 1, t[k]: -1, y[(i, k, j)]: m1}, "sense": "<=", "rhs": T})
        constraints.append({"name": f"disj_ki[{i},{k},{j}]", "coefficients": {t[k]: 1, t[i]: -1, y[(i, k, j)]: -m2}, "sense": "<=", "rhs": pre[(i, j)] - pre[(k, j)] - tau[(k, j)]})

    return {"variables": variables, "objective": objective, "constraints": constraints}
