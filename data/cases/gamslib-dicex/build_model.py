def build_model():
    D = [r["die"] for r in read_csv("data/dice.csv")]
    F = [r["face"] for r in read_csv("data/faces.csv")]
    nD, nF = len(D), len(F)
    big = nD * nF
    fnum = {(dp, fp): nF * i + (j + 1) for i, dp in enumerate(D) for j, fp in enumerate(F)}
    nxt = {D[i]: D[(i + 1) % nD] for i in range(nD)}

    wnx = "wnx"
    fval = {(d, f): f"fval[{d},{f}]" for d in D for f in F}
    comp = {(d, f, fp): f"comp[{d},{f},{fp}]" for d in D for f in F for fp in F}
    fmap = {(d, f, dp, fp): f"fmap[{d},{f},{dp},{fp}]" for d in D for f in F for dp in D for fp in F}

    variables = [{"name": wnx, "type": "continuous", "lb": None, "ub": None}]
    for i, d in enumerate(D):
        for j, f in enumerate(F):
            ub = 1 if (i == 0 and j == 0) else big
            variables.append({"name": fval[d, f], "type": "continuous", "lb": 1, "ub": ub})
    for d in D:
        for f in F:
            for fp in F:
                variables.append({"name": comp[d, f, fp], "type": "binary", "lb": 0, "ub": 1})
    for d in D:
        for f in F:
            for dp in D:
                for fp in F:
                    variables.append({"name": fmap[d, f, dp, fp], "type": "binary", "lb": 0, "ub": 1})

    constraints = []
    for d in D:
        coef = {comp[d, f, fp]: 1 for f in F for fp in F}
        coef[wnx] = -1
        constraints.append({"name": f"eq1[{d}]", "coefficients": coef, "sense": "=", "rhs": 0})

    for d in D:
        nd = nxt[d]
        for f in F:
            for fp in F:
                constraints.append({
                    "name": f"eq2[{d},{f},{fp}]",
                    "coefficients": {fval[d, f]: 1, fval[nd, fp]: -1, comp[d, f, fp]: -big},
                    "sense": ">=",
                    "rhs": 1 - big,
                })

    for d in D:
        for j in range(1, nF):
            constraints.append({
                "name": f"eq3[{d},{F[j - 1]}]",
                "coefficients": {fval[d, F[j - 1]]: 1, fval[d, F[j]]: -1},
                "sense": "<=",
                "rhs": -1,
            })

    for d in D:
        for f in F:
            coef = {fmap[d, f, dp, fp]: fnum[dp, fp] for dp in D for fp in F}
            coef[fval[d, f]] = -1
            constraints.append({"name": f"eq4[{d},{f}]", "coefficients": coef, "sense": "=", "rhs": 0})

    for dp in D:
        for fp in F:
            coef = {fmap[d, f, dp, fp]: 1 for d in D for f in F}
            constraints.append({"name": f"eq5[{dp},{fp}]", "coefficients": coef, "sense": "=", "rhs": 1})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": {wnx: 1}, "constant": 0},
        "constraints": constraints,
    }
