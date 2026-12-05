def build_model():
    mine_rows = read_csv("data/mines.csv")
    year_rows = read_csv("data/years.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    M = [int(r["mine"]) for r in mine_rows]
    T = [int(r["year"]) for r in year_rows]
    royalties = {int(r["mine"]): float(r["royalties"]) for r in mine_rows}
    capacity = {int(r["mine"]): float(r["capacity"]) for r in mine_rows}
    quality = {int(r["mine"]): float(r["quality"]) for r in mine_rows}
    target = {int(r["year"]): float(r["quality_target"]) for r in year_rows}

    max_mines = params["max_mines"]
    price = params["selling_price"]
    rate = params["discount_rate"]
    disc = {t: (1.0 / (1.0 + rate)) ** (t - 1) for t in T}

    variables = [{"name": f"blend[{t}]", "type": "continuous", "lb": 0, "ub": None} for t in T]
    for t in T:
        for m in M:
            variables.append({"name": f"extract[{t},{m}]", "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f"working[{t},{m}]", "type": "binary", "lb": 0, "ub": 1})
            variables.append({"name": f"available[{t},{m}]", "type": "binary", "lb": 0, "ub": 1})

    obj_coefs = {f"blend[{t}]": price * disc[t] for t in T}
    for t in T:
        for m in M:
            obj_coefs[f"available[{t},{m}]"] = -royalties[m] * disc[t]
    objective = {"sense": "max", "coefficients": obj_coefs, "constant": 0}

    constraints = []
    for t in T:
        constraints.append({
            "name": f"operating_mines[{t}]",
            "coefficients": {f"working[{t},{m}]": 1 for m in M},
            "sense": "<=",
            "rhs": max_mines,
        })
        q_coef = {f"extract[{t},{m}]": quality[m] for m in M}
        q_coef[f"blend[{t}]"] = -target[t]
        constraints.append({"name": f"quality[{t}]", "coefficients": q_coef, "sense": "=", "rhs": 0})

        m_coef = {f"extract[{t},{m}]": 1 for m in M}
        m_coef[f"blend[{t}]"] = -1
        constraints.append({"name": f"mass_conservation[{t}]", "coefficients": m_coef, "sense": "=", "rhs": 0})

        for m in M:
            constraints.append({
                "name": f"capacity[{t},{m}]",
                "coefficients": {f"extract[{t},{m}]": 1, f"working[{t},{m}]": -capacity[m]},
                "sense": "<=",
                "rhs": 0,
            })
            constraints.append({
                "name": f"open_to_operate[{t},{m}]",
                "coefficients": {f"working[{t},{m}]": 1, f"available[{t},{m}]": -1},
                "sense": "<=",
                "rhs": 0,
            })

    for t, t_next in zip(T[:-1], T[1:]):
        for m in M:
            constraints.append({
                "name": f"shutdown[{t},{m}]",
                "coefficients": {f"available[{t_next},{m}]": 1, f"available[{t},{m}]": -1},
                "sense": "<=",
                "rhs": 0,
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
