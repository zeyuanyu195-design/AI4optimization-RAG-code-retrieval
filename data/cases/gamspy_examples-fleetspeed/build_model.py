def build_model():
    veh_rows = read_csv("data/vehicles.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [r["vehicle"] for r in veh_rows]
    price = {r["vehicle"]: float(r["price"]) for r in veh_rows}
    cap = {r["vehicle"]: float(r["capacity"]) for r in veh_rows}
    spd = {r["vehicle"]: float(r["speed"]) for r in veh_rows}

    B, D, w = par["budget"], par["parcels"], par["weight"]
    M = max(spd.values())

    buy = {i: f"buy[{i}]" for i in I}
    inf = {i: f"in_fleet[{i}]" for i in I}
    sel = {i: f"select[{i}]" for i in I}

    variables = [{"name": buy[i], "type": "integer", "lb": 0, "ub": None} for i in I]
    variables += [{"name": inf[i], "type": "binary", "lb": 0, "ub": 1} for i in I]
    variables += [{"name": sel[i], "type": "binary", "lb": 0, "ub": 1} for i in I]
    variables.append({"name": "topspeed", "type": "continuous", "lb": None, "ub": None})

    obj_coeff = {buy[i]: cap[i] * spd[i] / D for i in I}
    obj_coeff["topspeed"] = w

    constraints = [
        {"name": "spend", "coefficients": {buy[i]: price[i] for i in I}, "sense": "<=", "rhs": B},
        {"name": "deliver", "coefficients": {buy[i]: cap[i] for i in I}, "sense": ">=", "rhs": D},
        {"name": "pick_one", "coefficients": {sel[i]: 1.0 for i in I}, "sense": "=", "rhs": 1.0},
    ]
    for i in I:
        constraints.append({"name": f"is_in_fleet[{i}]", "coefficients": {inf[i]: 1.0, buy[i]: -1.0}, "sense": "<=", "rhs": 0.0})
        constraints.append({"name": f"max_lb[{i}]", "coefficients": {"topspeed": 1.0, inf[i]: -spd[i]}, "sense": ">=", "rhs": 0.0})
        constraints.append({"name": f"max_ub[{i}]", "coefficients": {"topspeed": 1.0, inf[i]: -spd[i], sel[i]: M}, "sense": "<=", "rhs": M})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
