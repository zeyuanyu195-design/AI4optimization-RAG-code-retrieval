def build_model():
    params = {r["parameter"]: int(round(float(r["value"]))) for r in read_csv("data/parameters.csv")}
    n1, n2 = params["N1"], params["N2"]
    employees = list(range(1, n1 + 1))
    shifts = list(range(1, n2 + 1))

    w = {}
    for row in read_csv("data/C1.csv"):
        j = int(row["ShiftID"])
        for i in employees:
            w[(j, i)] = float(row[f"Emp{i}"])

    c = {}
    for row in read_csv("data/C2.csv"):
        j = int(row["ShiftID"])
        for i in employees:
            c[(j, i)] = float(row[f"Emp{i}"])

    w_lim, c_lim = {}, {}
    for row in read_csv("data/C3.csv"):
        j = int(row["ShiftID"])
        w_lim[j] = float(row["MaxWorkload"])
        c_lim[j] = float(row["MaxCost"])

    x = {(i, j): f"x[{i},{j}]" for i in employees for j in shifts}
    sw = {j: f"s_w[{j}]" for j in shifts}
    sc = {j: f"s_c[{j}]" for j in shifts}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in employees for j in shifts]
    variables += [{"name": sw[j], "type": "continuous", "lb": 0, "ub": None} for j in shifts]
    variables += [{"name": sc[j], "type": "continuous", "lb": 0, "ub": None} for j in shifts]

    obj_coeffs = {sw[j]: 1.0 for j in shifts}
    obj_coeffs.update({sc[j]: 1.0 for j in shifts})
    objective = {"sense": "min", "coefficients": obj_coeffs, "constant": 0}

    constraints = []
    for i in employees:
        constraints.append({"name": f"Assign_Emp[{i}]", "coefficients": {x[i, j]: 1.0 for j in shifts}, "sense": "=", "rhs": 1.0})
    for j in shifts:
        constraints.append({"name": f"Cover_Shift[{j}]", "coefficients": {x[i, j]: 1.0 for i in employees}, "sense": ">=", "rhs": 1.0})
    for j in shifts:
        cw = {x[i, j]: w[(j, i)] for i in employees if w[(j, i)] != 0.0}
        cw[sw[j]] = -1.0
        constraints.append({"name": f"Workload_Limit[{j}]", "coefficients": cw, "sense": "<=", "rhs": w_lim[j]})
    for j in shifts:
        cc = {x[i, j]: c[(j, i)] for i in employees if c[(j, i)] != 0.0}
        cc[sc[j]] = -1.0
        constraints.append({"name": f"Cost_Limit[{j}]", "coefficients": cc, "sense": "<=", "rhs": c_lim[j]})

    return {"variables": variables, "objective": objective, "constraints": constraints}
