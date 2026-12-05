def build_model():
    fac_rows = read_csv("data/factories.csv")
    dep_rows = read_csv("data/depots.csv")
    cus_rows = read_csv("data/customers.csv")
    arc_rows = read_csv("data/arcs.csv")

    factories = [r["factory"] for r in fac_rows]
    supply = {r["factory"]: float(r["supply_tons"]) for r in fac_rows}
    depots = [r["depot"] for r in dep_rows]
    through = {r["depot"]: float(r["throughput_tons"]) for r in dep_rows}
    customers = [r["customer"] for r in cus_rows]
    demand = {r["customer"]: float(r["demand_tons"]) for r in cus_rows}
    arcs = [(r["source"], r["destination"]) for r in arc_rows]
    cost = {(r["source"], r["destination"]): float(r["shipping_cost_per_ton"]) for r in arc_rows}

    variables = [{"name": f"flow[{u},{v}]", "type": "continuous", "lb": 0, "ub": None} for u, v in arcs]
    obj = {f"flow[{u},{v}]": cost[(u, v)] for u, v in arcs}

    constraints = []
    for f in factories:
        constraints.append({
            "name": f"factory[{f}]",
            "coefficients": {f"flow[{u},{v}]": 1 for u, v in arcs if u == f},
            "sense": "<=",
            "rhs": supply[f],
        })
    for c in customers:
        constraints.append({
            "name": f"customer[{c}]",
            "coefficients": {f"flow[{u},{v}]": 1 for u, v in arcs if v == c},
            "sense": "=",
            "rhs": demand[c],
        })
    for d in depots:
        bal = {f"flow[{u},{v}]": 1 for u, v in arcs if u == d}
        for u, v in arcs:
            if v == d:
                bal[f"flow[{u},{v}]"] = -1
        constraints.append({"name": f"depot_balance[{d}]", "coefficients": bal, "sense": "=", "rhs": 0})
        constraints.append({
            "name": f"depot_capacity[{d}]",
            "coefficients": {f"flow[{u},{v}]": 1 for u, v in arcs if v == d},
            "sense": "<=",
            "rhs": through[d],
        })

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": constraints,
    }
