def build_model():
    nodes = [r["node_id"].strip() for r in read_csv("data/nodes.csv")]
    comms = [r["commodity_id"].strip() for r in read_csv("data/commodities.csv")]
    arcs_rows = read_csv("data/arcs.csv")
    deg_rows = read_csv("data/degree_requirements.csv")
    dem_rows = read_csv("data/demands.csv")
    cap_rows = read_csv("data/capacity_multipliers.csv")

    arcs, af, at = [], {}, {}
    variables = [{"name": "z", "type": "continuous", "lb": 0.0, "ub": None}]
    for r in arcs_rows:
        a = r["arc_id"].strip()
        arcs.append(a)
        af[a], at[a] = r["from_node"].strip(), r["to_node"].strip()
        tp = "integer" if r["x_decision_type"].strip() == "integer" else "continuous"
        variables.append({"name": f"x[{a}]", "type": tp, "lb": float(r["x_lb"]), "ub": float(r["x_ub"])})
    for a in arcs:
        variables.append({"name": f"F[{a}]", "type": "continuous", "lb": 0.0, "ub": None})

    cap = {}
    for r in cap_rows:
        k, a, c = r["commodity_id"].strip(), r["arc_id"].strip(), float(r["capacity_multiplier"])
        cap[k, a] = c
        variables.append({"name": f"f[{k},{a}]", "type": "continuous", "lb": 0.0, "ub": None})

    req_out = {r["node_id"].strip(): float(r["required_outgoing"]) for r in deg_rows}
    req_in = {r["node_id"].strip(): float(r["required_incoming"]) for r in deg_rows}

    constraints = []
    for n in nodes:
        constraints.append({"name": f"out[{n}]", "coefficients": {f"x[{a}]": 1.0 for a in arcs if af[a] == n}, "sense": "=", "rhs": req_out[n]})
        constraints.append({"name": f"in[{n}]", "coefficients": {f"x[{a}]": 1.0 for a in arcs if at[a] == n}, "sense": "=", "rhs": req_in[n]})

    for a in arcs:
        co = {f"F[{a}]": 1.0, **{f"f[{k},{a}]": -1.0 for k in comms if (k, a) in cap}}
        constraints.append({"name": f"total[{a}]", "coefficients": co, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"z_ge_lane[{a}]", "coefficients": {f"F[{a}]": 1.0, "z": -1.0}, "sense": "<=", "rhs": 0.0})

    for (k, a), c in cap.items():
        constraints.append({"name": f"cap[{k},{a}]", "coefficients": {f"f[{k},{a}]": 1.0, f"x[{a}]": -c}, "sense": "<=", "rhs": 0.0})

    for r in dem_rows:
        k, n, rhs = r["commodity_id"].strip(), r["node_id"].strip(), float(r["net_inflow"])
        co = {**{f"f[{k},{a}]": 1.0 for a in arcs if at[a] == n and (k, a) in cap}, **{f"f[{k},{a}]": -1.0 for a in arcs if af[a] == n and (k, a) in cap}}
        constraints.append({"name": f"bal[{k},{n}]", "coefficients": co, "sense": "=", "rhs": rhs})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": {"z": 1.0}, "constant": 0.0}, "constraints": constraints}
