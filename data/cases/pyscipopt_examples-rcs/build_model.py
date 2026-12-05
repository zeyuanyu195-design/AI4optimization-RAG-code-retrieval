def build_model():
    job_rows = read_csv("data/jobs.csv")
    prec_rows = read_csv("data/precedences.csv")
    params = {r["parameter"]: int(r["value"]) for r in read_csv("data/parameters.csv")}
    use_rows = read_csv("data/resource_usage.csv")
    lim_rows = read_csv("data/resource_limits.csv")

    T = params["horizon_periods"]
    J = [int(r["job"]) for r in job_rows]
    p = {int(r["job"]): int(r["processing_time"]) for r in job_rows}
    P = [(int(r["predecessor"]), int(r["successor"])) for r in prec_rows]
    a = {(int(r["job"]), int(r["resource"]), int(r["offset"])): float(r["usage"]) for r in use_rows}
    RUB = {(int(r["resource"]), int(r["period"])): float(r["upper_bound"]) for r in lim_rows}
    R = sorted({r_id for r_id, _ in RUB})

    s = {j: f"s[{j}]" for j in J}
    x = {(j, t): f"x[{j},{t}]" for j in J for t in range(1, T - p[j] + 2)}
    c = {(j, t): float(t - 1 + p[j]) for j, t in x}

    variables = [{"name": s[j], "type": "continuous", "lb": 0, "ub": None} for j in J]
    variables.extend([{"name": x[j, t], "type": "binary", "lb": 0, "ub": 1} for j, t in x])
    objective = {"sense": "min", "coefficients": {x[jt]: c[jt] for jt in x}, "constant": 0}

    constraints = []
    for j in J:
        constraints.append(
            {
                "name": f"exec[{j}]",
                "coefficients": {x[j, t]: 1 for t in range(1, T - p[j] + 2)},
                "sense": "=",
                "rhs": 1,
            }
        )
        co = {x[j, t]: float(t - 1) for t in range(2, T - p[j] + 2)}
        co[s[j]] = -1
        constraints.append({"name": f"start[{j}]", "coefficients": co, "sense": "=", "rhs": 0})

    j_last = J[-1]
    for t in range(1, T - p[j_last] + 2):
        for r in R:
            co = {}
            for j in J:
                for t_ in range(max(t - p[j] + 1, 1), min(t + 1, T - p[j] + 2)):
                    val = a[j, r, t - t_]
                    if val != 0:
                        co[x[j, t_]] = val
            constraints.append({"name": f"res[{r},{t}]", "coefficients": co, "sense": "<=", "rhs": RUB[r, t]})

    for j, k in P:
        constraints.append({"name": f"prec[{j},{k}]", "coefficients": {s[k]: 1, s[j]: -1}, "sense": ">=", "rhs": float(p[j])})

    return {"variables": variables, "objective": objective, "constraints": constraints}
