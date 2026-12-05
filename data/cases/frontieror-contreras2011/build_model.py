def build_model():
    inst = read_json("data/instance.json")
    n = inst["n"]
    N = list(range(n))
    W = inst["flow_matrix"]
    d = inst["distance_matrix"]
    f_cost = inst["setup_costs"]
    b = inst["capacities"]
    O = inst["outgoing_flow"]
    D = float(inst["total_flow_D"])
    cp = inst["cost_parameters"]
    chi = float(cp["collection_cost_chi"])
    alpha = float(cp["transfer_cost_alpha"])
    delta = float(cp["distribution_cost_delta"])

    variables = []
    obj = {}
    for i in N:
        for k in N:
            zn = f"z_{i}_{k}"
            variables.append({"name": zn, "type": "binary", "lb": 0, "ub": 1})
            if i == k and f_cost[k]:
                obj[zn] = float(f_cost[k])

    for i in N:
        for j in N:
            wij = float(W[i][j])
            for k in N:
                dik = chi * float(d[i][k])
                for m in N:
                    xn = f"x_{i}_{j}_{k}_{m}"
                    variables.append({"name": xn, "type": "continuous", "lb": 0.0, "ub": None})
                    f_val = wij * (dik + alpha * float(d[k][m]) + delta * float(d[m][j]))
                    if f_val:
                        obj[xn] = f_val

    constraints = []
    for i in N:
        for j in N:
            constraints.append({
                "name": f"path_{i}_{j}",
                "coefficients": {f"x_{i}_{j}_{k}_{m}": 1.0 for k in N for m in N},
                "sense": "=",
                "rhs": 1.0,
            })

    for i in N:
        for k in N:
            co = {} if i == k else {f"z_{i}_{k}": 1.0, f"z_{k}_{k}": -1.0}
            constraints.append({"name": f"assign_{i}_{k}", "coefficients": co, "sense": "<=", "rhs": 0.0})

    for i in N:
        for j in N:
            for k in N:
                co = {f"x_{i}_{j}_{k}_{m}": 1.0 for m in N}
                co[f"z_{i}_{k}"] = -1.0
                constraints.append({"name": f"link_orig_{i}_{j}_{k}", "coefficients": co, "sense": "=", "rhs": 0.0})

    for i in N:
        for j in N:
            for m in N:
                co = {f"x_{i}_{j}_{k}_{m}": 1.0 for k in N}
                co[f"z_{j}_{m}"] = -1.0
                constraints.append({"name": f"link_dest_{i}_{j}_{m}", "coefficients": co, "sense": "=", "rhs": 0.0})

    for k in N:
        co = {f"z_{i}_{k}": float(O[i]) for i in N}
        co[f"z_{k}_{k}"] = co[f"z_{k}_{k}"] - float(b[k])
        constraints.append({"name": f"capacity_{k}", "coefficients": co, "sense": "<=", "rhs": 0.0})

    constraints.append({
        "name": "total_capacity",
        "coefficients": {f"z_{k}_{k}": float(b[k]) for k in N},
        "sense": ">=",
        "rhs": D,
    })

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
