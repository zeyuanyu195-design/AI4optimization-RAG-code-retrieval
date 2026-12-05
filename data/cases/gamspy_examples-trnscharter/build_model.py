def build_model():
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    f = par["freight_per_case_per_thousand_miles"]
    g0, g1 = par["charter_base_fee"], par["charter_rate_per_thousand_miles"]
    pl = read_csv_rows("data/plants.csv")[1:]
    mk = read_csv_rows("data/markets.csv")[1:]
    I = [i for i, _ in pl]
    J = [j for j, _ in mk]
    cap = {i: float(a) for i, a in pl}
    dem = {j: float(b) for j, b in mk}
    dist = {(i, j): float(d) for i, j, d in read_csv_rows("data/distances.csv")[1:]}

    vx = {(i, j): f"x[{i},{j}]" for i in I for j in J}
    vc = {(i, j): f"cost[{i},{j}]" for i in I for j in J}
    vy = {(i, j): f"y[{i},{j}]" for i in I for j in J}

    variables = (
        [{"name": vx[i, j], "type": "continuous", "lb": 0, "ub": None} for i in I for j in J]
        + [{"name": vc[i, j], "type": "continuous", "lb": 0, "ub": None} for i in I for j in J]
        + [{"name": vy[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in J]
    )

    constraints = []
    for i in I:
        constraints.append({"name": f"supply[{i}]", "coefficients": {vx[i, j]: 1.0 for j in J}, "sense": "<=", "rhs": cap[i]})
    for j in J:
        constraints.append({"name": f"demand[{j}]", "coefficients": {vx[i, j]: 1.0 for i in I}, "sense": ">=", "rhs": dem[j]})
    for i in I:
        for j in J:
            c_ij = f * dist[i, j] / 1000.0
            k_ij = g0 + g1 * dist[i, j]
            m_ij = c_ij * cap[i]
            constraints.append({"name": f"ub_parcel[{i},{j}]", "coefficients": {vc[i, j]: 1.0, vx[i, j]: -c_ij}, "sense": "<=", "rhs": 0.0})
            constraints.append({"name": f"ub_charter[{i},{j}]", "coefficients": {vc[i, j]: 1.0}, "sense": "<=", "rhs": k_ij})
            constraints.append({"name": f"lb_parcel[{i},{j}]", "coefficients": {vc[i, j]: 1.0, vx[i, j]: -c_ij, vy[i, j]: m_ij}, "sense": ">=", "rhs": 0.0})
            constraints.append({"name": f"lb_charter[{i},{j}]", "coefficients": {vc[i, j]: 1.0, vy[i, j]: -k_ij}, "sense": ">=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {vc[i, j]: 1.0 for i in I for j in J}, "constant": 0},
        "constraints": constraints,
    }
