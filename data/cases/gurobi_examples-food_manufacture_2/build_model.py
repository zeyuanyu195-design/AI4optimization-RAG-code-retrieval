def build_model():
    months = [r["month"] for r in read_csv("data/months.csv")]
    cat_rows = read_csv("data/categories.csv")
    oil_rows = read_csv("data/oils.csv")
    price_rows = read_csv("data/oil_prices.csv")
    dep_rows = read_csv("data/dependencies.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    categories = [r["category"] for r in cat_rows]
    ref_cap = {r["category"]: float(r["refining_capacity"]) for r in cat_rows}
    oils = [r["oil"] for r in oil_rows]
    oil_cat = {r["oil"]: r["category"] for r in oil_rows}
    hardness = {r["oil"]: float(r["hardness"]) for r in oil_rows}
    cost = {(r["month"], r["oil"]): float(r["cost_per_ton"]) for r in price_rows}
    deps = [(r["if_oil"], r["then_oil"]) for r in dep_rows]

    price = params["price"]
    init_store = params["init_store"]
    target_store = params["target_store"]
    min_hardness = params["min_hardness"]
    max_hardness = params["max_hardness"]
    holding_cost = params["holding_cost"]
    min_consume = params["min_consume"]
    max_ingredients = params["max_ingredients"]

    variables = []
    obj = {}
    for t in months:
        variables.append({"name": f"produce[{t}]", "type": "continuous", "lb": 0, "ub": None})
        obj[f"produce[{t}]"] = price
        for o in oils:
            variables.append({"name": f"buy[{t},{o}]", "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f"consume[{t},{o}]", "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f"store[{t},{o}]", "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f"use[{t},{o}]", "type": "binary", "lb": 0, "ub": 1})
            obj[f"buy[{t},{o}]"] = -cost[(t, o)]
            obj[f"store[{t},{o}]"] = -holding_cost

    constraints = []
    t0 = months[0]
    for o in oils:
        constraints.append({
            "name": f"init_balance[{o}]",
            "coefficients": {f"buy[{t0},{o}]": 1, f"consume[{t0},{o}]": -1, f"store[{t0},{o}]": -1},
            "sense": "=",
            "rhs": -init_store,
        })
    for idx in range(1, len(months)):
        t_prev = months[idx - 1]
        t = months[idx]
        for o in oils:
            constraints.append({
                "name": f"balance[{t},{o}]",
                "coefficients": {f"store[{t_prev},{o}]": 1, f"buy[{t},{o}]": 1, f"consume[{t},{o}]": -1, f"store[{t},{o}]": -1},
                "sense": "=",
                "rhs": 0,
            })
    t_last = months[-1]
    for o in oils:
        constraints.append({
            "name": f"end_inventory[{o}]",
            "coefficients": {f"store[{t_last},{o}]": 1},
            "sense": "=",
            "rhs": target_store,
        })
    for t in months:
        for k in categories:
            constraints.append({
                "name": f"refining_cap[{t},{k}]",
                "coefficients": {f"consume[{t},{o}]": 1 for o in oils if oil_cat[o] == k},
                "sense": "<=",
                "rhs": ref_cap[k],
            })
        h_min = {f"consume[{t},{o}]": hardness[o] for o in oils}
        h_min[f"produce[{t}]"] = -min_hardness
        constraints.append({"name": f"hardness_min[{t}]", "coefficients": h_min, "sense": ">=", "rhs": 0})
        h_max = {f"consume[{t},{o}]": hardness[o] for o in oils}
        h_max[f"produce[{t}]"] = -max_hardness
        constraints.append({"name": f"hardness_max[{t}]", "coefficients": h_max, "sense": "<=", "rhs": 0})
        mass = {f"consume[{t},{o}]": 1 for o in oils}
        mass[f"produce[{t}]"] = -1
        constraints.append({"name": f"mass[{t}]", "coefficients": mass, "sense": "=", "rhs": 0})
        for o in oils:
            constraints.append({
                "name": f"min_use[{t},{o}]",
                "coefficients": {f"consume[{t},{o}]": 1, f"use[{t},{o}]": -min_consume},
                "sense": ">=",
                "rhs": 0,
            })
            constraints.append({
                "name": f"max_use[{t},{o}]",
                "coefficients": {f"consume[{t},{o}]": 1, f"use[{t},{o}]": -ref_cap[oil_cat[o]]},
                "sense": "<=",
                "rhs": 0,
            })
        constraints.append({
            "name": f"recipe[{t}]",
            "coefficients": {f"use[{t},{o}]": 1 for o in oils},
            "sense": "<=",
            "rhs": max_ingredients,
        })
        for o1, o2 in deps:
            constraints.append({
                "name": f"dep[{t},{o1},{o2}]",
                "coefficients": {f"use[{t},{o1}]": 1, f"use[{t},{o2}]": -1},
                "sense": "<=",
                "rhs": 0,
            })

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0},
        "constraints": constraints,
    }
