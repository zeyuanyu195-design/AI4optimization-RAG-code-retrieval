def build_model():
    j_rows = read_csv("data/jobs.csv")
    r_rows = read_csv("data/resources.csv")
    u_rows = read_csv("data/resource_usage.csv")
    s_rows = read_csv("data/precedences.csv")

    J = [int(r["job"]) for r in j_rows]
    p = {int(r["job"]): int(r["duration"]) for r in j_rows}
    R = [int(r["resource"]) for r in r_rows]
    cap = {int(r["resource"]): float(r["capacity"]) for r in r_rows}
    u = {(int(r["job"]), int(r["resource"])): float(r["usage"]) for r in u_rows}
    S = [(int(r["predecessor"]), int(r["successor"])) for r in s_rows]

    T = list(range(sum(p.values())))
    j_end = J[-1]

    x = {(j, t): f"x[{j},{t}]" for j in J for t in T}
    variables = [{"name": x[j, t], "type": "binary", "lb": 0, "ub": 1} for j in J for t in T]
    obj = {x[j_end, t]: float(t) for t in T if t != 0}

    rows = []
    for j in J:
        rows.append(({x[j, t]: 1.0 for t in T}, "=", 1.0))

    for r in R:
        for t in T:
            co = {}
            for j in J:
                ujr = u[j, r]
                if ujr != 0.0 and p[j] > 0:
                    lo = t - p[j] + 1 if t - p[j] + 1 > 0 else 0
                    for t2 in range(lo, t + 1):
                        co[x[j, t2]] = ujr
            rows.append((co, "<=", cap[r]))

    for j, s in S:
        co = {x[s, t]: float(t) for t in T if t != 0}
        for t in T:
            if t != 0:
                co[x[j, t]] = -float(t)
        rows.append((co, ">=", float(p[j])))

    constraints = [{"name": f"c{idx}", "coefficients": co, "sense": sn, "rhs": rh} for idx, (co, sn, rh) in enumerate(rows)]
    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
