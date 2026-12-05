def build_model():
    fac_rows = read_csv("data/factories.csv")
    dep_rows = read_csv("data/depots.csv")
    cus_rows = read_csv("data/customers.csv")
    arc_rows = read_csv("data/arcs.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    factories = [r["factory"] for r in fac_rows]
    supply = {r["factory"]: float(r["supply_tons"]) for r in fac_rows}
    depots = [r["depot"] for r in dep_rows]
    through = {r["depot"]: float(r["throughput_tons"]) for r in dep_rows}
    must_open = {r["depot"]: int(r["must_open"]) == 1 for r in dep_rows}
    open_cost = {r["depot"]: float(r["open_cost"]) for r in dep_rows}
    close_saving = {r["depot"]: float(r["close_saving"]) for r in dep_rows}
    exp_tons = {r["depot"]: float(r["expansion_tons"]) for r in dep_rows}
    exp_cost = {r["depot"]: float(r["expansion_cost"]) for r in dep_rows}
    customers = [r["customer"] for r in cus_rows]
    demand = {r["customer"]: float(r["demand_tons"]) for r in cus_rows}
    arcs = [(r["source"], r["destination"]) for r in arc_rows]
    cost = {(r["source"], r["destination"]): float(r["shipping_cost_per_ton"]) for r in arc_rows}
    max_open = params["max_open_depots"]

    variables = [{"name": f"flow[{u},{v}]", "type": "continuous", "lb": 0, "ub": None} for u, v in arcs]
    obj = {f"flow[{u},{v}]": cost[(u, v)] for u, v in arcs}
    for d in depots:
        variables.append({"name": f"open[{d}]", "type": "binary", "lb": 0, "ub": 1})
        obj[f"open[{d}]"] = open_cost[d] + close_saving[d]
        if exp_tons[d] > 0:
            variables.append({"name": f"expand[{d}]", "type": "binary", "lb": 0, "ub": 1})
            obj[f"expand[{d}]"] = exp_cost[d]
    obj_const = -sum(close_saving[d] for d in depots)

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
        cap = {f"flow[{u},{v}]": 1 for u, v in arcs if v == d}
        cap[f"open[{d}]"] = -through[d]
        if exp_tons[d] > 0:
            cap[f"expand[{d}]"] = -exp_tons[d]
        constraints.append({"name": f"depot_capacity[{d}]", "coefficients": cap, "sense": "<=", "rhs": 0})
        if must_open[d]:
            constraints.append({"name": f"must_open[{d}]", "coefficients": {f"open[{d}]": 1}, "sense": "=", "rhs": 1})
    constraints.append({
        "name": "max_open_depots",
        "coefficients": {f"open[{d}]": 1 for d in depots},
        "sense": "<=",
        "rhs": max_open,
    })

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": obj_const},
        "constraints": constraints,
    }
