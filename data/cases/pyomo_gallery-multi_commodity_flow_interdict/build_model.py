def build_model():
    node_rows = read_csv("data/nodes.csv")
    nc_rows = read_csv("data/node_commodities.csv")
    arc_rows = read_csv("data/arcs.csv")
    ac_rows = read_csv("data/arc_commodities.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    budget = params["attack_budget"]

    N = [r["node"] for r in node_rows]
    K = []
    for r in nc_rows:
        if r["commodity"] not in K:
            K.append(r["commodity"])
    b = {(r["node"], r["commodity"]): float(r["supply_demand"]) for r in nc_rows}

    A = [(r["start_node"], r["end_node"]) for r in arc_rows]
    u_joint = {(r["start_node"], r["end_node"]): float(r["capacity"]) for r in arc_rows}
    att = {(r["start_node"], r["end_node"]): int(r["attackable"]) for r in arc_rows}
    A_cap = [e for e in A if u_joint[e] >= 0]

    AC = [(r["start_node"], r["end_node"], r["commodity"]) for r in ac_rows]
    cost = {(r["start_node"], r["end_node"], r["commodity"]): float(r["cost"]) for r in ac_rows}
    u_single = {(r["start_node"], r["end_node"], r["commodity"]): float(r["capacity"]) for r in ac_rows}
    AC_cap = [t for t in AC if u_single[t] >= 0]

    M = len(N) * max(cost.values())
    surcharge = 2.0 * M + 1.0

    rho = {(n, k): f"rho[{n},{k}]" for n in N for k in K}
    pi_j = {e: f"pi_joint[{e[0]},{e[1]}]" for e in A_cap}
    pi_s = {t: f"pi_single[{t[0]},{t[1]},{t[2]}]" for t in AC_cap}
    x = {e: f"x[{e[0]},{e[1]}]" for e in A}

    variables = [{"name": rho[(n, k)], "type": "continuous", "lb": None, "ub": None} for n in N for k in K]
    variables += [{"name": pi_j[e], "type": "continuous", "lb": None, "ub": 0} for e in A_cap]
    variables += [{"name": pi_s[t], "type": "continuous", "lb": None, "ub": 0} for t in AC_cap]
    variables += [{"name": x[e], "type": "binary", "lb": 0, "ub": 1} for e in A]

    obj_coefs = {}
    for e in A_cap:
        obj_coefs[pi_j[e]] = u_joint[e]
    for t in AC_cap:
        obj_coefs[pi_s[t]] = u_single[t]
    for nk, val in b.items():
        if val != 0:
            obj_coefs[rho[nk]] = val
    objective = {"sense": "max", "coefficients": obj_coefs, "constant": 0}

    constraints = []
    for (i, j, k) in AC:
        coefs = {rho[(j, k)]: 1, rho[(i, k)]: -1}
        if (i, j, k) in pi_s:
            coefs[pi_s[(i, j, k)]] = 1
        if (i, j) in pi_j:
            coefs[pi_j[(i, j)]] = 1
        if att[(i, j)] != 0:
            coefs[x[(i, j)]] = -surcharge * att[(i, j)]
        constraints.append({"name": f"dual_arc[{i},{j},{k}]", "coefficients": coefs, "sense": "<=", "rhs": cost[(i, j, k)]})

    for (n, k), val in b.items():
        if val < 0:
            constraints.append({"name": f"unsat_supply[{n},{k}]", "coefficients": {rho[(n, k)]: -1}, "sense": "<=", "rhs": M})
        elif val > 0:
            constraints.append({"name": f"unsat_demand[{n},{k}]", "coefficients": {rho[(n, k)]: 1}, "sense": "<=", "rhs": M})

    constraints.append({"name": "attack_budget", "coefficients": {x[e]: 1 for e in A}, "sense": "<=", "rhs": budget})
    return {"variables": variables, "objective": objective, "constraints": constraints}
