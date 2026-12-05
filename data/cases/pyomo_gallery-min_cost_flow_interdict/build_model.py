def build_model():
    node_rows = read_csv("data/nodes.csv")
    arc_rows = read_csv("data/arcs.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    budget = params["attack_budget"]

    N = [r["node"] for r in node_rows]
    b = {r["node"]: float(r["supply_demand"]) for r in node_rows}
    A = [(r["start_node"], r["end_node"]) for r in arc_rows]
    cap = {(r["start_node"], r["end_node"]): float(r["capacity"]) for r in arc_rows}
    cost = {(r["start_node"], r["end_node"]): float(r["cost"]) for r in arc_rows}
    att = {(r["start_node"], r["end_node"]): int(r["attackable"]) for r in arc_rows}
    A_cap = [e for e in A if cap[e] >= 0]

    M = len(N) * max(cost.values())
    surcharge = 2.0 * M + 1.0

    rho = {n: f"rho[{n}]" for n in N}
    pi = {e: f"pi[{e[0]},{e[1]}]" for e in A_cap}
    x = {e: f"x[{e[0]},{e[1]}]" for e in A}

    variables = [{"name": rho[n], "type": "continuous", "lb": None, "ub": None} for n in N]
    variables += [{"name": pi[e], "type": "continuous", "lb": None, "ub": 0} for e in A_cap]
    variables += [{"name": x[e], "type": "binary", "lb": 0, "ub": 1} for e in A]

    obj_coefs = {pi[e]: cap[e] for e in A_cap}
    for n in N:
        if b[n] != 0:
            obj_coefs[rho[n]] = b[n]
    objective = {"sense": "max", "coefficients": obj_coefs, "constant": 0}

    constraints = []
    for (i, j) in A:
        coefs = {rho[j]: 1, rho[i]: -1}
        if (i, j) in pi:
            coefs[pi[(i, j)]] = 1
        if att[(i, j)] != 0:
            coefs[x[(i, j)]] = -surcharge * att[(i, j)]
        constraints.append({"name": f"dual_arc[{i},{j}]", "coefficients": coefs, "sense": "<=", "rhs": cost[(i, j)]})

    for n in N:
        if b[n] < 0:
            constraints.append({"name": f"unsat_supply[{n}]", "coefficients": {rho[n]: -1}, "sense": "<=", "rhs": M})
        elif b[n] > 0:
            constraints.append({"name": f"unsat_demand[{n}]", "coefficients": {rho[n]: 1}, "sense": "<=", "rhs": M})

    constraints.append({"name": "attack_budget", "coefficients": {x[e]: 1 for e in A}, "sense": "<=", "rhs": budget})
    return {"variables": variables, "objective": objective, "constraints": constraints}
