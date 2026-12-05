def build_model():
    I = [r["index"] for r in read_csv("data/board_indices.csv")]
    pos = {u: k for k, u in enumerate(I)}

    b = {(i, j): f"b[{i},{j}]" for i in I for j in I}
    w = {(i, j): f"w[{i},{j}]" for i in I for j in I}

    variables = [{"name": b[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    variables += [{"name": w[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    variables.append({"name": "tot", "type": "continuous", "lb": None, "ub": None})

    constraints = []
    for i in I:
        ri = pos[i]
        for j in I:
            cj = pos[j]
            bij = b[i, j]
            for ii in I:
                rii = pos[ii]
                dr = abs(ri - rii)
                for jj in I:
                    cjj = pos[jj]
                    if ri == rii or cj == cjj or dr == abs(cj - cjj):
                        constraints.append({
                            "name": f"eq1[{i},{j},{ii},{jj}]",
                            "coefficients": {bij: 1.0, w[ii, jj]: 1.0},
                            "sense": "<=",
                            "rhs": 1.0,
                        })

    b_coef = {b[i, j]: -1.0 for i in I for j in I}
    b_coef["tot"] = 1.0
    constraints.append({"name": "eq2", "coefficients": b_coef, "sense": "=", "rhs": 0.0})

    w_coef = {w[i, j]: -1.0 for i in I for j in I}
    w_coef["tot"] = 1.0
    constraints.append({"name": "eq3", "coefficients": w_coef, "sense": "=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": {"tot": 1.0}, "constant": 0},
        "constraints": constraints,
    }
