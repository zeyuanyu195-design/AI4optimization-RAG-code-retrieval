def build_model():
    gases = read_csv("data/gasolines.csv")
    oils = read_csv("data/crude_oils.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    G = [r["gasoline"] for r in gases]
    O = [r["oil"] for r in oils]
    dem = {r["gasoline"]: float(r["demand"]) for r in gases}
    pgas = {r["gasoline"]: float(r["price"]) for r in gases}
    goct = {r["gasoline"]: float(r["octane"]) for r in gases}
    glead = {r["gasoline"]: float(r["lead"]) for r in gases}

    cap = {r["oil"]: float(r["capacity"]) for r in oils}
    poil = {r["oil"]: float(r["price"]) for r in oils}
    ooct = {r["oil"]: float(r["octane"]) for r in oils}
    olead = {r["oil"]: float(r["lead"]) for r in oils}

    c_prod, p_max, adv_ret = par["production_cost"], par["production_max"], par["advert_return"]
    x = {(o, g): f"blend[{o},{g}]" for o in O for g in G}
    a = {g: f"advert[{g}]" for g in G}

    variables = [{"name": x[o, g], "type": "continuous", "lb": 0, "ub": None} for o in O for g in G]
    variables.extend([{"name": a[g], "type": "continuous", "lb": 0, "ub": None} for g in G])

    obj = {**{x[o, g]: pgas[g] - poil[o] - c_prod for o in O for g in G}, **{a[g]: -1.0 for g in G}}
    constraints = []
    for g in G:
        constraints.append({"name": f"demand[{g}]", "coefficients": {**{x[o, g]: 1.0 for o in O}, a[g]: -adv_ret}, "sense": "=", "rhs": dem[g]})
    for o in O:
        constraints.append({"name": f"oil_cap[{o}]", "coefficients": {x[o, g]: 1.0 for g in G}, "sense": "<=", "rhs": cap[o]})
    for g in G:
        constraints.append({"name": f"octane[{g}]", "coefficients": {x[o, g]: ooct[o] - goct[g] for o in O}, "sense": ">=", "rhs": 0.0})
        constraints.append({"name": f"lead[{g}]", "coefficients": {x[o, g]: olead[o] - glead[g] for o in O}, "sense": "<=", "rhs": 0.0})
    constraints.append({"name": "max_prod", "coefficients": {x[o, g]: 1.0 for o in O for g in G}, "sense": "<=", "rhs": p_max})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
