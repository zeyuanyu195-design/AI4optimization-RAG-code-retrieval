def build_model():
    I = [r["item"] for r in read_csv("data/items.csv")]
    by_stage = {int(r["stage"]): r["machine"] for r in read_csv("data/machines.csv")}
    M = [by_stage[st] for st in sorted(by_stage)]
    p = {(r["machine"], r["item"]): float(r["duration"]) for r in read_csv("data/processing_times.csv")}
    K = list(range(1, len(I) + 1))
    last_m, last_k = M[-1], K[-1]

    variables = [{"name": f"rank[{i},{k}]", "type": "binary", "lb": 0, "ub": 1} for i in I for k in K]
    for m in M:
        for k in K:
            variables.append({"name": f"start[{m},{k}]", "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f"comp[{m},{k}]", "type": "continuous", "lb": 0, "ub": None})
    variables.append({"name": "makespan", "type": "continuous", "lb": None, "ub": None})
    constraints = []
    for k in K:
        constraints.append({"name": f"oneInPosition[{k}]", "coefficients": {f"rank[{i},{k}]": 1 for i in I}, "sense": "=", "rhs": 1})
    for i in I:
        constraints.append({"name": f"oneRankPer[{i}]", "coefficients": {f"rank[{i},{k}]": 1 for k in K}, "sense": "=", "rhs": 1})
    for m in M:
        for k in K[:-1]:
            constraints.append({"name": f"onmachrel[{m},{k + 1}]", "coefficients": {f"start[{m},{k + 1}]": 1, f"comp[{m},{k}]": -1}, "sense": ">=", "rhs": 0})
    for j in range(len(M) - 1):
        for k in K:
            constraints.append({"name": f"permachrel[{M[j + 1]},{k}]", "coefficients": {f"start[{M[j + 1]},{k}]": 1, f"comp[{M[j]},{k}]": -1}, "sense": ">=", "rhs": 0})
    for m in M:
        for k in K:
            coef = {f"comp[{m},{k}]": 1, f"start[{m},{k}]": -1}
            for i in I:
                coef[f"rank[{i},{k}]"] = -p[(m, i)]
            constraints.append({"name": f"defcomp[{m},{k}]", "coefficients": coef, "sense": "=", "rhs": 0})
    constraints.append({"name": "defobj", "coefficients": {"makespan": 1, f"comp[{last_m},{last_k}]": -1}, "sense": ">=", "rhs": 0})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": {"makespan": 1}, "constant": 0}, "constraints": constraints}
