def build_model():
    ben_rows = read_csv_rows("data/relocation_benefits.csv")[1:]
    com_rows = read_csv_rows("data/communication_costs.csv")[1:]
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    D, C, ben = [], [], {}
    for d, c, v in ben_rows:
        if d not in D:
            D.append(d)
        if c not in C:
            C.append(c)
        ben[d, c] = float(v)
    Q = [(d1, c1, d2, c2) for d1, c1, d2, c2, _ in com_rows]
    com = {(d1, c1, d2, c2): float(v) for d1, c1, d2, c2, v in com_rows}

    x = {(d, c): f"x[{d},{c}]" for d in D for c in C}
    y = {q: f"y[{q[0]},{q[1]},{q[2]},{q[3]}]" for q in Q}
    V = [{"name": x[d, c], "type": "binary", "lb": 0, "ub": 1} for d in D for c in C]
    V += [{"name": y[q], "type": "binary", "lb": 0, "ub": 1} for q in Q]

    obj = {x[d, c]: ben[d, c] for d in D for c in C}
    obj.update({y[q]: -com[q] for q in Q})

    rows = []
    for d in D:
        rows.append(({x[d, c]: 1 for c in C}, "=", 1))
    for c in C:
        rows.append(({x[d, c]: 1 for d in D}, "<=", par["max_departments_per_city"]))
    for q in Q:
        d1, c1, d2, c2 = q
        rows.append(({y[q]: 1, x[d1, c1]: -1}, "<=", 0))
        rows.append(({y[q]: 1, x[d2, c2]: -1}, "<=", 0))
        rows.append(({x[d1, c1]: 1, x[d2, c2]: 1, y[q]: -1}, "<=", 1))

    return {
        "variables": V,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)],
    }
