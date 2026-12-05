def build_model():
    f_rows = read_csv("data/fields.csv")
    y_rows = read_csv("data/years.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    F = [r["field"] for r in f_rows]
    ac = {r["field"]: float(r["acres"]) for r in f_rows}
    ic = {r["field"]: float(r["initial_corn"]) for r in f_rows}

    Y = [r["year"] for r in y_rows]
    P = [r["year"] for r in y_rows if r["is_planning"] == "1"]
    P_set = set(P)
    y0 = Y[0]
    ct = {r["year"]: float(r["min_corn_acres"]) for r in y_rows if r["is_planning"] == "1"}

    mc, ms, bf, dr = par["margin_corn"], par["margin_soy"], par["rotation_benefit"], par["dryer_capacity"]

    C = {(f, y): f"corn[{f},{y}]" for f in F for y in Y}
    R = {(f, y): f"rotated[{f},{y}]" for f in F for y in P}

    variables = [{"name": C[f, y], "type": "binary", "lb": 0, "ub": 1} for f in F for y in Y]
    variables += [{"name": R[f, y], "type": "binary", "lb": 0, "ub": 1} for f in F for y in P]

    obj = {}
    const = 0.0
    for f in F:
        for y in P:
            obj[C[f, y]] = ac[f] * (mc - ms)
            obj[R[f, y]] = ac[f] * bf
            const += ac[f] * ms

    constraints = []
    for f in F:
        constraints.append({"name": f"init[{f}]", "coefficients": {C[f, y0]: 1.0}, "sense": "=", "rhs": ic[f]})

    for y in P:
        constraints.append({"name": f"min_corn[{y}]", "coefficients": {C[f, y]: ac[f] for f in F}, "sense": ">=", "rhs": ct[y]})
        constraints.append({"name": f"max_corn[{y}]", "coefficients": {C[f, y]: ac[f] for f in F}, "sense": "<=", "rhs": dr})

    for idx, y in enumerate(Y):
        if y in P_set:
            yp = Y[idx - 1]
            for f in F:
                constraints.append({"name": f"xor1[{f},{y}]", "coefficients": {R[f, y]: 1.0, C[f, y]: -1.0, C[f, yp]: -1.0}, "sense": "<=", "rhs": 0.0})
                constraints.append({"name": f"xor2[{f},{y}]", "coefficients": {R[f, y]: 1.0, C[f, y]: -1.0, C[f, yp]: 1.0}, "sense": ">=", "rhs": 0.0})
                constraints.append({"name": f"xor3[{f},{y}]", "coefficients": {R[f, y]: 1.0, C[f, y]: 1.0, C[f, yp]: -1.0}, "sense": ">=", "rhs": 0.0})
                constraints.append({"name": f"xor4[{f},{y}]", "coefficients": {R[f, y]: 1.0, C[f, y]: 1.0, C[f, yp]: 1.0}, "sense": "<=", "rhs": 2.0})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": const}, "constraints": constraints}
