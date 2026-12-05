def build_model():
    months = [r["month"] for r in read_csv("data/months.csv")]
    prod_rows = read_csv("data/products.csv")
    mach_rows = read_csv("data/machines.csv")
    time_rows = read_csv("data/machine_time.csv")
    down_rows = read_csv("data/maintenance.csv")
    sale_rows = read_csv("data/max_sales.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    products = [r["product"] for r in prod_rows]
    profit = {r["product"]: float(r["profit_per_unit"]) for r in prod_rows}
    machines = [r["machine"] for r in mach_rows]
    installed = {r["machine"]: float(r["installed"]) for r in mach_rows}
    time_req = {(r["machine"], r["product"]): float(r["hours_per_unit"]) for r in time_rows}
    down = {(r["month"], r["machine"]): float(r["machines_down"]) for r in down_rows}
    max_sales = {(r["month"], r["product"]): float(r["max_sales"]) for r in sale_rows}

    holding_cost = params["holding_cost"]
    max_inventory = params["max_inventory"]
    store_target = params["store_target"]
    hours_per_month = params["shifts_per_day"] * params["hours_per_shift"] * params["working_days_per_month"]

    variables = []
    obj = {}
    for t in months:
        for p in products:
            variables.append({"name": f"make[{t},{p}]", "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f"store[{t},{p}]", "type": "continuous", "lb": 0, "ub": max_inventory})
            variables.append({"name": f"sell[{t},{p}]", "type": "continuous", "lb": 0, "ub": max_sales[(t, p)]})
            obj[f"sell[{t},{p}]"] = profit[p]
            obj[f"store[{t},{p}]"] = -holding_cost

    constraints = []
    t0 = months[0]
    for p in products:
        constraints.append({
            "name": f"init_balance[{p}]",
            "coefficients": {f"make[{t0},{p}]": 1, f"sell[{t0},{p}]": -1, f"store[{t0},{p}]": -1},
            "sense": "=",
            "rhs": 0,
        })
    for k in range(1, len(months)):
        t_prev = months[k - 1]
        t = months[k]
        for p in products:
            constraints.append({
                "name": f"balance[{t},{p}]",
                "coefficients": {f"store[{t_prev},{p}]": 1, f"make[{t},{p}]": 1, f"sell[{t},{p}]": -1, f"store[{t},{p}]": -1},
                "sense": "=",
                "rhs": 0,
            })
    t_last = months[-1]
    for p in products:
        constraints.append({
            "name": f"end_inventory[{p}]",
            "coefficients": {f"store[{t_last},{p}]": 1},
            "sense": "=",
            "rhs": store_target,
        })
    for m in machines:
        for t in months:
            coeffs = {f"make[{t},{p}]": time_req[(m, p)] for p in products if (m, p) in time_req}
            rhs = hours_per_month * (installed[m] - down.get((t, m), 0.0))
            constraints.append({
                "name": f"capacity[{t},{m}]",
                "coefficients": coeffs,
                "sense": "<=",
                "rhs": rhs,
            })

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0},
        "constraints": constraints,
    }
