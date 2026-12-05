def build_model():
    D = [r["die"] for r in read_csv("data/dice.csv")]
    F = [r["face"] for r in read_csv("data/faces.csv")]
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    flo = params["lowest_face_value"]
    nD, nF = len(D), len(F)
    fup = float(nD * nF)
    bigM = fup - flo + 1.0
    nxt = {D[i]: D[(i + 1) % nD] for i in range(nD)}

    fval = {(d, f): f"fval[{d},{f}]" for d in D for f in F}
    comp = {(d, f, fp): f"comp[{d},{f},{fp}]" for d in D for f in F for fp in F}

    variables = [{"name": "wnx", "type": "continuous", "lb": None, "ub": None}]
    for i, d in enumerate(D):
        for j, f in enumerate(F):
            ub = flo if (i == 0 and j == 0) else fup
            variables.append({"name": fval[d, f], "type": "continuous", "lb": flo, "ub": ub})
    for d in D:
        for f in F:
            for fp in F:
                variables.append({"name": comp[d, f, fp], "type": "binary", "lb": 0, "ub": 1})

    constraints = []
    for d in D:
        coef = {comp[d, f, fp]: 1.0 for f in F for fp in F}
        coef["wnx"] = -1.0
        constraints.append({"name": f"eq1[{d}]", "coefficients": coef, "sense": "=", "rhs": 0.0})

    for d in D:
        nd = nxt[d]
        for f in F:
            for fp in F:
                constraints.append({
                    "name": f"eq3[{d},{f},{fp}]",
                    "coefficients": {fval[d, f]: 1.0, fval[nd, fp]: -1.0, comp[d, f, fp]: -bigM},
                    "sense": ">=",
                    "rhs": 1.0 - bigM,
                })

    for d in D:
        for j in range(1, nF):
            constraints.append({
                "name": f"eq4[{d},{F[j - 1]}]",
                "coefficients": {fval[d, F[j - 1]]: 1.0, fval[d, F[j]]: -1.0},
                "sense": "<=",
                "rhs": -1.0,
            })

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": {"wnx": 1.0}, "constant": 0},
        "constraints": constraints,
    }
