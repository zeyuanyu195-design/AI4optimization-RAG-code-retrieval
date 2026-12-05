def build_model():
    worker_rows = read_csv("data/workers.csv")
    W = [r["worker"] for r in worker_rows]
    teams = {}
    for r in worker_rows:
        k = r["team"]
        if k not in teams:
            teams[k] = []
        teams[k].append(r["worker"])
    T = [r["task"] for r in read_csv("data/tasks.csv")]
    cost = {(r["worker"], r["task"]): float(r["cost"]) for r in read_csv("data/costs.csv")}
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    team_max = params["team_max"]

    x = {(w, t): f"x[{w},{t}]" for w in W for t in T}
    variables = [{"name": x[w, t], "type": "binary", "lb": 0, "ub": 1} for w in W for t in T]
    objective = {"sense": "min", "coefficients": {x[w, t]: cost[w, t] for w in W for t in T}, "constant": 0}
    constraints = []
    for w in W:
        constraints.append({"name": f"worker_cap[{w}]", "coefficients": {x[w, t]: 1 for t in T}, "sense": "<=", "rhs": 1})
    for t in T:
        constraints.append({"name": f"task_cover[{t}]", "coefficients": {x[w, t]: 1 for w in W}, "sense": "=", "rhs": 1})
    for k, members in teams.items():
        constraints.append({"name": f"team_cap[{k}]", "coefficients": {x[w, t]: 1 for w in members for t in T}, "sense": "<=", "rhs": team_max})

    return {"variables": variables, "objective": objective, "constraints": constraints}
