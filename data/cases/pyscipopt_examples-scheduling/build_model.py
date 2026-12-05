def build_model():
    jrows = read_csv("data/jobs.csv")
    J = [int(r["job"]) for r in jrows]
    p = {int(r["job"]): float(r["processing_time"]) for r in jrows}
    rel = {int(r["job"]): float(r["release_time"]) for r in jrows}
    w = {int(r["job"]): float(r["weight"]) for r in jrows}
    M = max(rel.values()) + sum(p.values())

    s = {j: f"s[{j}]" for j in J}
    x = {(j, k): f"x[{j},{k}]" for j in J for k in J if j != k}

    V = [{"name": s[j], "type": "continuous", "lb": rel[j], "ub": None} for j in J]
    V += [{"name": x[j, k], "type": "binary", "lb": 0, "ub": 1} for j in J for k in J if j != k]

    C = []
    for j in J:
        for k in J:
            if j != k:
                C.append({"name": f"disj[{j},{k}]", "coefficients": {s[j]: 1.0, s[k]: -1.0, x[j, k]: M}, "sense": "<=", "rhs": M - p[j]})
            if j < k:
                C.append({"name": f"ord[{j},{k}]", "coefficients": {x[j, k]: 1.0, x[k, j]: 1.0}, "sense": "=", "rhs": 1.0})

    return {"variables": V, "objective": {"sense": "min", "coefficients": {s[j]: w[j] for j in J}, "constant": 0.0}, "constraints": C}
