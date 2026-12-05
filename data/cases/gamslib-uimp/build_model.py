def build_model():
    periods = read_csv("data/periods.csv")
    modes = read_csv("data/modes.csv")
    machines = read_csv("data/machines.csv")
    products = read_csv("data/products.csv")
    mp_rows = read_csv("data/machine_products.csv")
    pm_rows = read_csv("data/period_modes.csv")
    av_rows = read_csv("data/machine_availability.csv")
    ovr_rows = read_csv("data/machine_hour_overrides.csv")
    pp_rows = read_csv("data/period_products.csv")

    I = [r["period"] for r in periods]
    avail_add = {r["period"]: float(r["availability_add"]) for r in periods}
    J = [r["mode"] for r in modes]
    L = [r["machine"] for r in machines]
    K = [r["product"] for r in products]
    s_cost = {r["product"]: float(r["storage_cost"]) for r in products}
    h_cap = {r["product"]: float(r["storage_capacity"]) for r in products}

    LK = [(r["machine"], r["product"]) for r in mp_rows]
    mh = {(r["machine"], r["product"]): float(r["base_hours_per_unit"]) for r in mp_rows}
    tc = {(r["machine"], r["product"]): float(r["base_cost"]) for r in mp_rows}

    mh_add = {(r["period"], r["mode"]): float(r["mh_add"]) for r in pm_rows}
    tc_add = {(r["period"], r["mode"]): float(r["cost_add"]) for r in pm_rows}
    av = {(r["machine"], r["mode"]): float(r["base_hours"]) for r in av_rows}
    ovr = {(r["period"], r["mode"], r["product"], r["machine"]): float(r["hours_per_unit"]) for r in ovr_rows}

    price = {(r["period"], r["product"]): float(r["selling_price"]) for r in pp_rows}
    demand = {(r["period"], r["product"]): float(r["demand"]) for r in pp_rows}

    t_req = {}
    c_prod = {}
    for i in I:
        for j in J:
            for l, k in LK:
                t_req[i, j, k, l] = ovr.get((i, j, k, l), mh[l, k] + mh_add[i, j])
                c_prod[i, j, k, l] = tc[l, k] + tc_add[i, j]

    a_avail = {(i, j, l): av[l, j] + avail_add[i] for i in I for j in J for l in L}

    x = {(i, j, k, l): f"x[{i},{j},{k},{l}]" for i in I for j in J for l, k in LK}
    y = {(i, k): f"y[{i},{k}]" for i in I for k in K}
    z = {(i, k): f"z[{i},{k}]" for i in I for k in K}

    variables = []
    for i in I:
        for j in J:
            for l, k in LK:
                variables.append({"name": x[i, j, k, l], "type": "continuous", "lb": 0, "ub": None})
    for i in I:
        for k in K:
            variables.append({"name": y[i, k], "type": "continuous", "lb": 0, "ub": h_cap[k]})
            variables.append({"name": z[i, k], "type": "continuous", "lb": demand[i, k], "ub": None})

    obj_coeff = {}
    for i in I:
        for k in K:
            obj_coeff[z[i, k]] = price[i, k]
            obj_coeff[y[i, k]] = -s_cost[k]
        for j in J:
            for l, k in LK:
                obj_coeff[x[i, j, k, l]] = -c_prod[i, j, k, l]

    constraints = []
    for i in I:
        for j in J:
            for l in L:
                coeffs = {x[i, j, k, l]: t_req[i, j, k, l] for ll, k in LK if ll == l}
                constraints.append({"name": f"ma[{i},{j},{l}]", "coefficients": coeffs, "sense": "<=", "rhs": a_avail[i, j, l]})

    for idx, i in enumerate(I):
        for k in K:
            coeffs = {x[i, j, k, l]: 1.0 for j in J for l, kk in LK if kk == k}
            coeffs[y[i, k]] = -1.0
            coeffs[z[i, k]] = -1.0
            if idx > 0:
                coeffs[y[I[idx - 1], k]] = 1.0
            constraints.append({"name": f"ib[{i},{k}]", "coefficients": coeffs, "sense": "=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
