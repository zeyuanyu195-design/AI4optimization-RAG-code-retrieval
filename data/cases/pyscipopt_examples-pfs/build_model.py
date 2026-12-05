def build_model():
    params = {r["parameter"]: int(r["value"]) for r in read_csv("data/parameters.csv")}
    n = params["num_jobs"]
    m = params["num_machines"]
    p = {(int(r["machine"]), int(r["job"])): float(r["processing_time"]) for r in read_csv("data/processing_times.csv")}
    J = list(range(1, n + 1))
    K = list(range(1, n + 1))
    M = list(range(1, m + 1))

    x = {(j, k): f"x[{j},{k}]" for j in J for k in K}
    s = {(i, k): f"s[{i},{k}]" for i in M for k in K}
    f = {(i, k): f"f[{i},{k}]" for i in M for k in K}

    variables = [{"name": x[j, k], "type": "binary", "lb": 0, "ub": 1} for j in J for k in K]
    for i in M:
        for k in K:
            variables.append({"name": s[i, k], "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f[i, k], "type": "continuous", "lb": 0, "ub": None})

    objective = {"sense": "min", "coefficients": {f[m, n]: 1}, "constant": 0}
    constraints = []
    for j in J:
        constraints.append({"name": f"assign_job[{j}]", "coefficients": {x[j, k]: 1 for k in K}, "sense": "=", "rhs": 1})
    for k in K:
        constraints.append({"name": f"assign_pos[{k}]", "coefficients": {x[j, k]: 1 for j in J}, "sense": "=", "rhs": 1})
    for i in M:
        for k in K:
            if k != n:
                constraints.append({"name": f"seq[{i},{k}]", "coefficients": {f[i, k]: 1, s[i, k + 1]: -1}, "sense": "<=", "rhs": 0})
            if i != m:
                constraints.append({"name": f"route[{i},{k}]", "coefficients": {f[i, k]: 1, s[i + 1, k]: -1}, "sense": "<=", "rhs": 0})
            co = {x[j, k]: p[i, j] for j in J}
            co[s[i, k]] = 1
            co[f[i, k]] = -1
            constraints.append({"name": f"proc[{i},{k}]", "coefficients": co, "sense": "<=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
