def build_model():
    data = read_json("data/instance.json")
    nodes = data["network"]["nodes"]
    arcs = data["network"]["arcs"]
    comms = data["commodities"]["commodity_list"]
    nA, nK = len(arcs), len(comms)

    variables = []
    obj = {}
    for k, comm in enumerate(comms):
        qk = float(comm["demand"])
        for a, arc in enumerate(arcs):
            xn = f"x_{k}_{a}"
            variables.append({"name": xn, "type": "binary", "lb": 0, "ub": 1})
            c_val = float(arc["cost"]) * qk
            if c_val:
                obj[xn] = c_val
    for k, comm in enumerate(comms):
        an = f"x_art_{k}"
        variables.append({"name": an, "type": "binary", "lb": 0, "ub": 1})
        c_art = float(comm["artificial_arc_cost"]) * float(comm["demand"])
        if c_art:
            obj[an] = c_art

    constraints = []
    for a, arc in enumerate(arcs):
        constraints.append({
            "name": f"cap_{a}",
            "coefficients": {f"x_{k}_{a}": float(comms[k]["demand"]) for k in range(nK)},
            "sense": "<=",
            "rhs": float(arc["capacity"]),
        })

    out_arcs = {node: [] for node in nodes}
    in_arcs = {node: [] for node in nodes}
    for a, arc in enumerate(arcs):
        out_arcs[arc["from_node"]].append(a)
        in_arcs[arc["to_node"]].append(a)

    for k, comm in enumerate(comms):
        orig, dest = comm["origin"], comm["destination"]
        for node in nodes:
            co = {}
            for a in out_arcs[node]:
                xn = f"x_{k}_{a}"
                co[xn] = co.get(xn, 0.0) + 1.0
            for a in in_arcs[node]:
                xn = f"x_{k}_{a}"
                co[xn] = co.get(xn, 0.0) - 1.0
            art_c = (1.0 if node == orig else 0.0) - (1.0 if node == dest else 0.0)
            if art_c:
                co[f"x_art_{k}"] = art_c
            rhs = 1.0 if node == orig else (-1.0 if node == dest else 0.0)
            constraints.append({
                "name": f"flow_{k}_{node}",
                "coefficients": {vn: val for vn, val in co.items() if val},
                "sense": "=",
                "rhs": rhs,
            })

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
