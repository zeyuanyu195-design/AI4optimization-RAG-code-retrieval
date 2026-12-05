def build_model():
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    n_select = int(round(params["N3"]))
    fixed_costs = {k: float(v) for k, v in read_csv_rows("data/cost1.csv")}
    dcs = list(fixed_costs.keys())
    capacities = {k: float(v) for k, v in read_csv_rows("data/facility_production.csv")}
    plants = list(capacities.keys())
    demands = {k: float(v) for k, v in read_csv_rows("data/q.csv")}
    customers = list(demands.keys())

    c2_rows = read_csv_rows("data/cost2.csv")
    c2_hdr = c2_rows[0][1:]
    tc1 = {}
    for row in c2_rows[1:]:
        p = row[0]
        for d, val in zip(c2_hdr, row[1:]):
            tc1[(p, d)] = float(val)

    c3_rows = read_csv_rows("data/cost3.csv")
    c3_hdr = c3_rows[0][1:]
    tc2 = {}
    for row in c3_rows[1:]:
        d = row[0]
        for c, val in zip(c3_hdr, row[1:]):
            tc2[(d, c)] = float(val)

    y = {j: f"y[{j}]" for j in dcs}
    x = {(i, j): f"x[{i},{j}]" for i in plants for j in dcs}
    z = {(j, k): f"z[{j},{k}]" for j in dcs for k in customers}

    variables = [{"name": y[j], "type": "binary", "lb": 0, "ub": 1} for j in dcs]
    variables += [{"name": x[i, j], "type": "integer", "lb": 0, "ub": None} for i in plants for j in dcs]
    variables += [{"name": z[j, k], "type": "integer", "lb": 0, "ub": None} for j in dcs for k in customers]

    obj_coeffs = {y[j]: fixed_costs[j] for j in dcs}
    obj_coeffs.update({x[i, j]: tc1[(i, j)] for i in plants for j in dcs})
    obj_coeffs.update({z[j, k]: tc2[(j, k)] for j in dcs for k in customers})
    objective = {"sense": "min", "coefficients": obj_coeffs, "constant": 0}

    M = sum(capacities.values())
    constraints = []
    for i in plants:
        constraints.append({"name": f"Cap[{i}]", "coefficients": {x[i, j]: 1 for j in dcs}, "sense": "<=", "rhs": capacities[i]})
    for k in customers:
        constraints.append({"name": f"Demand[{k}]", "coefficients": {z[j, k]: 1 for j in dcs}, "sense": ">=", "rhs": demands[k]})
    for j in dcs:
        coeffs = {x[i, j]: 1 for i in plants}
        coeffs.update({z[j, k]: -1 for k in customers})
        constraints.append({"name": f"Flow[{j}]", "coefficients": coeffs, "sense": "=", "rhs": 0})
    for j in dcs:
        coeffs = {x[i, j]: 1 for i in plants}
        coeffs[y[j]] = -M
        constraints.append({"name": f"Link[{j}]", "coefficients": coeffs, "sense": "<=", "rhs": 0})
    constraints.append({"name": "Select_DCs", "coefficients": {y[j]: 1 for j in dcs}, "sense": "=", "rhs": n_select})

    return {"variables": variables, "objective": objective, "constraints": constraints}
