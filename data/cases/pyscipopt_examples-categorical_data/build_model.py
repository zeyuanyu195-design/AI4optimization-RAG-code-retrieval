def build_model():
    E = [r["employee"] for r in read_csv("data/employees.csv")]
    S = [r["shift"] for r in read_csv("data/shifts.csv")]
    es_rows = read_csv("data/employee_shifts.csv")
    avail = {(r["employee"], r["shift"]): int(r["available"]) for r in es_rows}
    cost = {(r["employee"], r["shift"]): float(r["salary_cost"]) for r in es_rows}

    x = {(e, s): f"x[{e},{s}]" for e in E for s in S}
    variables = [{"name": x[e, s], "type": "binary", "lb": 0, "ub": 1} for e in E for s in S]
    objective = {"sense": "min", "coefficients": {x[e, s]: cost[e, s] for e in E for s in S}, "constant": 0}

    constraints = []
    for s in S:
        constraints.append({"name": f"shift[{s}]", "coefficients": {x[e, s]: 1 for e in E}, "sense": "=", "rhs": 1})
    for e in E:
        constraints.append({"name": f"emp[{e}]", "coefficients": {x[e, s]: 1 for s in S}, "sense": "=", "rhs": 1})
    for e in E:
        for s in S:
            if avail[e, s] == 0:
                constraints.append({"name": f"unavail[{e},{s}]", "coefficients": {x[e, s]: 1}, "sense": "=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
