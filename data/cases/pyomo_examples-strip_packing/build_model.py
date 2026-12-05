def build_model():
    recs = read_csv("data/rectangles.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    R = [r["rectangle"] for r in recs]
    H = {r["rectangle"]: float(r["height"]) for r in recs}
    L = {r["rectangle"]: float(r["length"]) for r in recs}
    W = par["strip_width"]
    U = par.get("length_ub", sum(L.values()))
    dirs = ("LeftOf", "RightOf", "Above", "Below")
    pairs = [(R[a], R[b]) for a in range(len(R)) for b in range(a + 1, len(R))]

    x = {i: f"x[{i}]" for i in R}
    y = {i: f"y[{i}]" for i in R}
    z = {(i, j, d): f"z[{i},{j},{d}]" for i, j in pairs for d in dirs}

    variables = [{"name": "Lt", "type": "continuous", "lb": 0, "ub": None}]
    variables += [{"name": x[i], "type": "continuous", "lb": 0, "ub": U - L[i]} for i in R]
    variables += [{"name": y[i], "type": "continuous", "lb": H[i], "ub": W} for i in R]
    variables += [{"name": z[k], "type": "binary", "lb": 0, "ub": 1} for k in z]

    objective = {"sense": "min", "coefficients": {"Lt": 1}, "constant": 0}

    constraints = [
        {"name": f"len[{i}]", "coefficients": {"Lt": 1, x[i]: -1}, "sense": ">=", "rhs": L[i]}
        for i in R
    ]
    for i, j in pairs:
        constraints.append({"name": f"xor[{i},{j}]", "coefficients": {z[(i, j, d)]: 1 for d in dirs}, "sense": "=", "rhs": 1})
        constraints.append({"name": f"left[{i},{j}]", "coefficients": {x[i]: 1, x[j]: -1, z[(i, j, "LeftOf")]: U}, "sense": "<=", "rhs": U - L[i]})
        constraints.append({"name": f"right[{i},{j}]", "coefficients": {x[j]: 1, x[i]: -1, z[(i, j, "RightOf")]: U}, "sense": "<=", "rhs": U - L[j]})
        constraints.append({"name": f"above[{i},{j}]", "coefficients": {y[j]: 1, y[i]: -1, z[(i, j, "Above")]: W}, "sense": "<=", "rhs": W - H[i]})
        constraints.append({"name": f"below[{i},{j}]", "coefficients": {y[i]: 1, y[j]: -1, z[(i, j, "Below")]: W}, "sense": "<=", "rhs": W - H[j]})

    return {"variables": variables, "objective": objective, "constraints": constraints}
