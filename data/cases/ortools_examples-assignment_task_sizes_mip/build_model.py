def build_model():
    W = [r["worker"] for r in read_csv("data/workers.csv")]
    task_rows = read_csv("data/tasks.csv")
    T = [r["task"] for r in task_rows]
    size = {r["task"]: float(r["size"]) for r in task_rows}
    cost = {(r["worker"], r["task"]): float(r["cost"]) for r in read_csv("data/costs.csv")}
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    s_max = params["total_size_max"]

    x = {(w, t): f"x[{w},{t}]" for w in W for t in T}
    variables = [{"name": x[w, t], "type": "binary", "lb": 0, "ub": 1} for w in W for t in T]
    objective = {"sense": "min", "coefficients": {x[w, t]: cost[w, t] for w in W for t in T}, "constant": 0}
    constraints = []
    for w in W:
        constraints.append({"name": f"worker_load[{w}]", "coefficients": {x[w, t]: size[t] for t in T}, "sense": "<=", "rhs": s_max})
    for t in T:
        constraints.append({"name": f"task_cover[{t}]", "coefficients": {x[w, t]: 1 for w in W}, "sense": "=", "rhs": 1})

    return {"variables": variables, "objective": objective, "constraints": constraints}
