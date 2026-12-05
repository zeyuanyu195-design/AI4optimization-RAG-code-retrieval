def build_model():
    rows = read_csv("data/amino_acids.csv")
    A = [int(r["position"]) for r in rows]
    H = [int(r["position"]) for r in rows if int(r["is_hydrophobic"]) == 1]

    P = [(i, j) for i in H for j in H if j > i + 1]
    x = {(i, j): f"match[{i},{j}]" for (i, j) in P}
    y = {k: f"fold[{k}]" for k in A}

    variables = [{"name": x[p], "type": "binary", "lb": 0, "ub": 1} for p in P]
    variables += [{"name": y[k], "type": "binary", "lb": 0, "ub": 1} for k in A]

    obj = {}
    cons = []
    for (i, j) in P:
        for k in range(i, j):
            if 2 * k == i + j - 1:
                obj[x[(i, j)]] = 1
                cons.append({"name": f"C2[{i},{j},{k}]", "coefficients": {x[(i, j)]: 1, y[k]: -1}, "sense": "<=", "rhs": 0})
            else:
                cons.append({"name": f"C1[{i},{j},{k}]", "coefficients": {y[k]: 1, x[(i, j)]: 1}, "sense": "<=", "rhs": 1})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": cons}
