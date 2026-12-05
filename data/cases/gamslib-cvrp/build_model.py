def build_model():
    node_rows = read_csv("data/nodes.csv")
    veh_rows = read_csv("data/vehicles.csv")

    II = [r["node"] for r in node_rows]
    I = [r["node"] for r in node_rows if r["is_active"] == "1"]
    D = {r["node"]: 1 for r in node_rows if r["is_active"] == "1" and r["is_depot"] == "1"}
    cx = {r["node"]: float(r["cx"]) for r in node_rows}
    cy = {r["node"]: float(r["cy"]) for r in node_rows}
    dem = {r["node"]: float(r["demand"]) for r in node_rows}
    K = [r["vehicle"] for r in veh_rows if r["is_active"] == "1"]
    cap = {r["vehicle"]: float(r["capacity"]) for r in veh_rows}

    A = [(i, j) for i in I for j in I if i != j]
    dist = {(i, j): ((cx[i] - cx[j]) ** 2 + (cy[i] - cy[j]) ** 2) ** 0.5 for i, j in A}
    nI, p_up = len(I), float(len(II) - 1)

    X = {(i, j, k): f"X[{i},{j},{k}]" for i, j in A for k in K}
    P = {i: f"P[{i}]" for i in I}

    variables = [{"name": X[i, j, k], "type": "binary", "lb": 0, "ub": 1} for i, j in A for k in K]
    variables += [{"name": P[i], "type": "continuous", "lb": 0, "ub": 0.0 if i in D else p_up} for i in I]

    obj = {X[i, j, k]: dist[i, j] for i, j in A for k in K}
    constraints = []
    for j in I:
        for k in K:
            coef = {X[i, j, k]: 1.0 for i in I if i != j}
            for i in I:
                if i != j:
                    coef[X[j, i, k]] = -1.0
            constraints.append({"name": f"bal[{j},{k}]", "coefficients": coef, "sense": "=", "rhs": 0.0})
        if j not in D:
            constraints.append({"name": f"once[{j}]", "coefficients": {X[i, j, k]: 1.0 for i in I if i != j for k in K}, "sense": "=", "rhs": 1.0})
    for k in K:
        for i in I:
            if i in D:
                constraints.append({"name": f"dep[{k},{i}]", "coefficients": {X[i, j, k]: 1.0 for j in I if j != i and j not in D}, "sense": "=", "rhs": 1.0})
        constraints.append({"name": f"cap[{k}]", "coefficients": {X[i, j, k]: dem[j] for i, j in A if j not in D}, "sense": "<=", "rhs": cap[k]})
    for i, j in A:
        coef = {P[i]: 1.0, P[j]: -1.0}
        for k in K:
            coef[X[i, j, k]] = float(nI)
        rhs = float(nI - 1 + (nI if j in D else 0))
        constraints.append({"name": f"mtz[{i},{j}]", "coefficients": coef, "sense": "<=", "rhs": rhs})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
