def build_model():
    S = [r["state"] for r in read_csv("data/reserve_states.csv")]
    ms = read_csv("data/market_states.csv")
    I = [r["market_state"] for r in ms]
    dis = {r["market_state"]: float(r["supply_disruption"]) for r in ms}
    disrupted = [r["market_state"] for r in ms if r["is_disrupted"] == "1"]
    pr = {(r["from_state"], r["to_state"]): float(r["probability"]) for r in read_csv("data/transitions.csv")}
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    b = par["discount_factor"]
    beta = par["initial_state_weight"]
    g = par["us_demand_share"]
    e = par["demand_elasticity"]
    q = par["world_supply"]
    d = par["demand_intercept"]
    k = par["demand_scale"]
    pn = par["normal_price"]
    h = par["storage_cost"]
    step = par["reserve_step"]

    ord_s = {s: idx + 1 for idx, s in enumerate(S)}
    lev = {s: step * idx for idx, s in enumerate(S)}

    variables = []
    obj = {}
    z = {}
    for s in S:
        for i in I:
            for spp in S:
                zn = f"z[{s},{i},{spp}]"
                z[(s, i, spp)] = zn
                variables.append({"name": zn, "type": "continuous", "lb": 0, "ub": None})
                delta = lev[spp] - lev[s]
                p = (k / (q - dis[i] - d - delta)) ** (1.0 / e)
                c = g * (d * (p - pn) + k * (p ** (1.0 - e) - pn ** (1.0 - e)) / (1.0 - e)) + p * delta + h * lev[spp]
                obj[zn] = c

    constraints = []
    for sp in S:
        for j in I:
            coef = {}
            for spp in S:
                coef[z[(sp, j, spp)]] = coef.get(z[(sp, j, spp)], 0.0) + 1.0
            for s in S:
                for i in I:
                    coef[z[(s, i, sp)]] = coef.get(z[(s, i, sp)], 0.0) - b * pr[(i, j)]
            constraints.append({"name": f"constr[{sp},{j}]", "coefficients": coef, "sense": "=", "rhs": beta})

    for i in disrupted:
        for s in S:
            for spp in S:
                diff = ord_s[spp] - ord_s[s]
                if diff != 0:
                    constraints.append({"name": f"equil[{i},{s},{spp}]", "coefficients": {z[(s, i, spp)]: float(diff)}, "sense": "<=", "rhs": 0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
