def build_model():
    M = [r["man"] for r in read_csv("data/men.csv")]
    W = [r["woman"] for r in read_csv("data/women.csv")]
    wp = {(r["woman"], r["man"]): float(r["rank"]) for r in read_csv("data/woman_preferences.csv")}
    mp = {(r["man"], r["woman"]): float(r["rank"]) for r in read_csv("data/man_preferences.csv")}

    x = {(w, m): f"match[{w},{m}]" for w in W for m in M}
    variables = [{"name": x[w, m], "type": "binary", "lb": 0, "ub": 1} for w in W for m in M]
    objective = {"sense": "min", "coefficients": {x[w, m]: wp[w, m] for w in W for m in M}, "constant": 0.0}

    constraints = []
    for w in W:
        constraints.append({
            "name": f"onem[{w}]",
            "coefficients": {x[w, m]: 1.0 for m in M},
            "sense": "=",
            "rhs": 1.0,
        })
    for m in M:
        constraints.append({
            "name": f"onew[{m}]",
            "coefficients": {x[w, m]: 1.0 for w in W},
            "sense": "=",
            "rhs": 1.0,
        })
    for w in W:
        for m in M:
            coeff = {}
            for mm in M:
                if wp[w, mm] > wp[w, m]:
                    coeff[x[w, mm]] = coeff.get(x[w, mm], 0.0) + 1.0
            for ww in W:
                if mp[m, ww] > mp[m, w]:
                    coeff[x[ww, m]] = coeff.get(x[ww, m], 0.0) + 1.0
            if coeff:
                constraints.append({
                    "name": f"stable[{w},{m}]",
                    "coefficients": coeff,
                    "sense": "<=",
                    "rhs": 1.0,
                })

    return {"variables": variables, "objective": objective, "constraints": constraints}
