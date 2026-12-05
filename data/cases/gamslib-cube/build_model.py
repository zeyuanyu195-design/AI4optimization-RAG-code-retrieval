def build_model():
    X = [r["label"] for r in read_csv("data/coordinates.csv")]
    D = [r["direction"] for r in read_csv("data/directions.csv")]
    bounds = read_csv("data/bounds.csv")

    n = len(X)
    inc, dec = D[0], D[1]
    n_black = (n ** 3) // 2

    LD = []
    for y in X:
        for z in X:
            LD.append((inc, y, z))
    for x in X:
        for z in X:
            LD.append((x, inc, z))
    for x in X:
        for y in X:
            LD.append((x, y, inc))
    for d in D:
        for z in X:
            LD.append((inc, d, z))
    for x in X:
        for d in D:
            LD.append((x, inc, d))
    for d in D:
        for y in X:
            LD.append((d, y, inc))
    for d in D:
        for dp in D:
            LD.append((inc, d, dp))

    core = {(x, y, z): f"core[{x},{y},{z}]" for x in X for y in X for z in X}
    ln = {l: f"line[{l[0]},{l[1]},{l[2]}]" for l in LD}

    variables = [{"name": core[x, y, z], "type": "binary", "lb": 0, "ub": 1} for x in X for y in X for z in X]
    variables += [{"name": ln[l], "type": "continuous", "lb": 0, "ub": None} for l in LD]

    objective = {"sense": "min", "coefficients": {ln[l]: 1.0 for l in LD}, "constant": 0}
    constraints = [{
        "name": "nbb",
        "coefficients": {core[x, y, z]: 1.0 for x in X for y in X for z in X},
        "sense": "=",
        "rhs": float(n_black),
    }]

    for l in LD:
        s1, s2, s3 = l
        cells = []
        for k in range(n):
            c1 = X[k] if s1 == inc else (X[n - 1 - k] if s1 == dec else s1)
            c2 = X[k] if s2 == inc else (X[n - 1 - k] if s2 == dec else s2)
            c3 = X[k] if s3 == inc else (X[n - 1 - k] if s3 == dec else s3)
            cells.append(core[c1, c2, c3])
        for r in bounds:
            bname, sgn, rhs = r["bound"], float(r["sign"]), float(r["rhs"])
            coef = {c: sgn for c in cells}
            coef[ln[l]] = -1.0
            constraints.append({
                "name": f"ldef[{s1},{s2},{s3},{bname}]",
                "coefficients": coef,
                "sense": "<=",
                "rhs": rhs,
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
