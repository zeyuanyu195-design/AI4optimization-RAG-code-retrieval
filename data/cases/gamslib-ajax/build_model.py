def build_model():
    machines = read_csv("data/machines.csv")
    grades = read_csv("data/grades.csv")
    specs = read_csv("data/production_specs.csv")

    M = [r["machine"] for r in machines]
    G = [r["grade"] for r in grades]
    avail = {r["machine"]: float(r["available_hours"]) for r in machines}
    dem = {r["grade"]: float(r["demand"]) for r in grades}
    price = {r["grade"]: float(r["price"]) for r in grades}
    prate = {(r["grade"], r["machine"]): float(r["production_rate"]) for r in specs}
    pcost = {(r["grade"], r["machine"]): float(r["production_cost"]) for r in specs}

    outp = {(g, m): f"outp[{g},{m}]" for g in G for m in M}
    variables = [{"name": outp[g, m], "type": "continuous", "lb": 0, "ub": None} for g in G for m in M]
    revenue = sum(dem[g] * price[g] for g in G)
    objective = {
        "sense": "max",
        "coefficients": {outp[g, m]: -pcost[g, m] for g in G for m in M},
        "constant": revenue,
    }

    constraints = []
    for m in M:
        constraints.append({
            "name": f"cap[{m}]",
            "coefficients": {outp[g, m]: 1.0 / prate[g, m] for g in G},
            "sense": "<=",
            "rhs": avail[m],
        })
    for g in G:
        constraints.append({
            "name": f"dem[{g}]",
            "coefficients": {outp[g, m]: 1.0 for m in M},
            "sense": "=",
            "rhs": dem[g],
        })

    return {"variables": variables, "objective": objective, "constraints": constraints}
