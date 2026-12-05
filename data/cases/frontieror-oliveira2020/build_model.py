def build_model():
    d = read_json("data/instance.json")
    by_id = {int(r["id"]): r for r in d["jobs"]}
    J = sorted(by_id.keys())
    p = {j: int(by_id[j]["processing_time"]) for j in J}
    w = {j: int(by_id[j]["weight"]) for j in J}
    due = {j: int(by_id[j]["due_date"]) for j in J}
    m = int(d["parameters"]["m"])
    K = list(range(m))
    pmax = max(p[j] for j in J)
    H = int(d.get("time_horizon", (sum(p[j] for j in J) - pmax) // m + pmax))
    M = float(H)

    a, S, T, b = {}, {}, {}, {}
    variables = []
    for j in J:
        for k in K:
            a[j, k] = f"a[{j},{k}]"
            variables.append({"name": a[j, k], "type": "binary", "lb": 0, "ub": 1})
    for j in J:
        S[j] = f"S[{j}]"
        variables.append({"name": S[j], "type": "continuous", "lb": 0, "ub": H - p[j]})
    for j in J:
        T[j] = f"T[{j}]"
        variables.append({"name": T[j], "type": "continuous", "lb": 0, "ub": None})
    for pos, i in enumerate(J):
        for j in J[pos + 1:]:
            for k in K:
                b[i, j, k] = f"b[{i},{j},{k}]"
                b[j, i, k] = f"b[{j},{i},{k}]"
                variables.append({"name": b[i, j, k], "type": "binary", "lb": 0, "ub": 1})
                variables.append({"name": b[j, i, k], "type": "binary", "lb": 0, "ub": 1})

    rows = []
    for j in J:
        rows.append(({a[j, k]: 1 for k in K}, "=", 1))
        rows.append(({T[j]: 1, S[j]: -1}, ">=", p[j] - due[j]))

    for pos, i in enumerate(J):
        for j in J[pos + 1:]:
            for k in K:
                bij, bji = b[i, j, k], b[j, i, k]
                aik, ajk = a[i, k], a[j, k]
                rows.append(({bij: 1, aik: -1}, "<=", 0))
                rows.append(({bij: 1, ajk: -1}, "<=", 0))
                rows.append(({bji: 1, aik: -1}, "<=", 0))
                rows.append(({bji: 1, ajk: -1}, "<=", 0))
                rows.append(({bij: 1, bji: 1, aik: -1, ajk: -1}, ">=", -1))
                rows.append(({bij: 1, bji: 1}, "<=", 1))
                rows.append(({S[j]: 1, S[i]: -1, bij: -M}, ">=", p[i] - M))
                rows.append(({S[i]: 1, S[j]: -1, bji: -M}, ">=", p[j] - M))

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {T[j]: w[j] for j in J}, "constant": 0},
        "constraints": [
            {"name": f"c{idx}", "coefficients": co, "sense": s, "rhs": rhs}
            for idx, (co, s, rhs) in enumerate(rows)
        ],
    }
