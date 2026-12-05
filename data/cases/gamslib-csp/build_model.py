def build_model():
    N = [r["string"] for r in read_csv("data/strings.csv")]
    M = [r["position"] for r in read_csv("data/positions.csv")]
    A = [(r["symbol"], int(r["code"])) for r in read_csv("data/alphabet.csv")]
    x = {(r["string"], r["position"]): int(r["code"]) for r in read_csv("data/string_characters.csv")}

    MA = [(m, a) for m in M for a, code in A if any(x[n, m] == code for n in N)]
    code_of = {a: code for a, code in A}
    v = {(m, a): f"v[{m},{a}]" for m, a in MA}

    variables = [{"name": "d", "type": "continuous", "lb": None, "ub": None}]
    variables.extend([{"name": v[m, a], "type": "binary", "lb": 0, "ub": 1} for m, a in MA])
    objective = {"sense": "min", "coefficients": {"d": 1.0}, "constant": 0.0}

    constraints = []
    for m in M:
        constraints.append({
            "name": f"select_one[{m}]",
            "coefficients": {v[m, a]: 1.0 for m2, a in MA if m2 == m},
            "sense": "=",
            "rhs": 1.0,
        })
    length = float(len(M))
    for n in N:
        coeff = {"d": 1.0}
        for m, a in MA:
            if x[n, m] == code_of[a]:
                coeff[v[m, a]] = 1.0
        constraints.append({
            "name": f"hamming_bound[{n}]",
            "coefficients": coeff,
            "sense": ">=",
            "rhs": length,
        })

    return {"variables": variables, "objective": objective, "constraints": constraints}
