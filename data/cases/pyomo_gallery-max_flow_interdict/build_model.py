def build_model():
    arcs = read_csv("data/arcs.csv")
    nodes = read_csv("data/nodes.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    budget = params["attack_budget"]
    pen = params["interdiction_penalty_per_unit_flow"]
    N = [r["node"] for r in nodes]
    src = [r["node"] for r in nodes if r["role"] == "source"][0]
    snk = [r["node"] for r in nodes if r["role"] == "sink"][0]
    A = [(r["start_node"], r["end_node"]) for r in arcs]
    cap = {(r["start_node"], r["end_node"]): float(r["capacity"]) for r in arcs}
    att = {(r["start_node"], r["end_node"]): int(r["attackable"]) for r in arcs}
    rho = {n: f"rho[{n}]" for n in N}
    pi = {a: f"pi[{a[0]},{a[1]}]" for a in A}
    x = {a: f"x[{a[0]},{a[1]}]" for a in A}

    variables = [{"name": rho[n], "type": "continuous", "lb": None, "ub": None} for n in N]
    variables += [{"name": pi[a], "type": "continuous", "lb": 0, "ub": None} for a in A]
    variables += [{"name": x[a], "type": "binary", "lb": 0, "ub": 1} for a in A]
    objective = {"sense": "min", "coefficients": {pi[a]: cap[a] for a in A}, "constant": 0}
    constraints = []
    for (i, j) in A:
        coefs = {rho[j]: 1, rho[i]: -1, pi[(i, j)]: 1}
        if att[(i, j)] == 1:
            coefs[x[(i, j)]] = pen
        constraints.append({"name": f"dual_arc[{i},{j}]", "coefficients": coefs, "sense": ">=", "rhs": 0})
    constraints.append({"name": "flow_value", "coefficients": {rho[src]: 1, rho[snk]: -1}, "sense": "=", "rhs": 1})
    constraints.append({"name": "attack_budget", "coefficients": {x[a]: 1 for a in A}, "sense": "<=", "rhs": budget})
    return {"variables": variables, "objective": objective, "constraints": constraints}
