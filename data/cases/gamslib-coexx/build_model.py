def build_model():
    I = [r["index"] for r in read_csv("data/board_lines.csv")]
    S = [r["diagonal"] for r in read_csv("data/diagonals.csv")]
    fixed = read_csv("data/fixed_queens.csv")
    n = len(I)
    ord_i = {v: k + 1 for k, v in enumerate(I)}
    sh = {s: k + 1 - n + 1 for k, s in enumerate(S)}

    xw = {(i, j): f"xw[{i},{j}]" for i in I for j in I}
    xb = {(i, j): f"xb[{i},{j}]" for i in I for j in I}
    wa = {i: f"wa[{i}]" for i in I}
    wb = {j: f"wb[{j}]" for j in I}
    wc = {s: f"wc[{s}]" for s in S}
    wd = {s: f"wd[{s}]" for s in S}

    variables = [{"name": xw[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    variables += [{"name": xb[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    variables += [{"name": wa[i], "type": "binary", "lb": 0, "ub": 1} for i in I]
    variables += [{"name": wb[j], "type": "binary", "lb": 0, "ub": 1} for j in I]
    variables += [{"name": wc[s], "type": "binary", "lb": 0, "ub": 1} for s in S]
    variables += [{"name": wd[s], "type": "binary", "lb": 0, "ub": 1} for s in S]
    variables.append({"name": "tot", "type": "continuous", "lb": None, "ub": None})

    constraints = []
    for i in I:
        for j in I:
            constraints.append({"name": f"aw[{i},{j}]", "coefficients": {wa[i]: 1, xw[i, j]: -1}, "sense": ">=", "rhs": 0})
            constraints.append({"name": f"ab[{i},{j}]", "coefficients": {wa[i]: 1, xb[i, j]: 1}, "sense": "<=", "rhs": 1})
            constraints.append({"name": f"bw[{j},{i}]", "coefficients": {wb[j]: 1, xw[i, j]: -1}, "sense": ">=", "rhs": 0})
            constraints.append({"name": f"bb[{j},{i}]", "coefficients": {wb[j]: 1, xb[i, j]: 1}, "sense": "<=", "rhs": 1})

    for s in S:
        for i in I:
            for j in I:
                if ord_i[j] - ord_i[i] == sh[s]:
                    constraints.append({"name": f"cw[{s},{i}]", "coefficients": {wc[s]: 1, xw[i, j]: -1}, "sense": ">=", "rhs": 0})
                    constraints.append({"name": f"cb[{s},{i}]", "coefficients": {wc[s]: 1, xb[i, j]: 1}, "sense": "<=", "rhs": 1})
                if ord_i[i] + ord_i[j] == n + 1 + sh[s]:
                    constraints.append({"name": f"dw[{s},{i}]", "coefficients": {wd[s]: 1, xw[i, j]: -1}, "sense": ">=", "rhs": 0})
                    constraints.append({"name": f"db[{s},{i}]", "coefficients": {wd[s]: 1, xb[i, j]: 1}, "sense": "<=", "rhs": 1})

    ew_coef = {xw[i, j]: -1 for i in I for j in I}
    ew_coef["tot"] = 1
    constraints.append({"name": "ew", "coefficients": ew_coef, "sense": "=", "rhs": 0})

    eb_coef = {xb[i, j]: -1 for i in I for j in I}
    eb_coef["tot"] = 1
    constraints.append({"name": "eb", "coefficients": eb_coef, "sense": "=", "rhs": 0})

    for r in fixed:
        vname = xw[r["row"], r["col"]] if r["army"] == "white" else xb[r["row"], r["col"]]
        constraints.append({"name": f"fix[{r['army']},{r['row']},{r['col']}]", "coefficients": {vname: 1}, "sense": "=", "rhs": 1})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": {"tot": 1}, "constant": 0}, "constraints": constraints}
