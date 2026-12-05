def build_model():
    ports = read_csv("data/ports.csv")
    classes = read_csv("data/ship_classes.csv")
    voyages = read_csv("data/voyages.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    w1 = params["weight_ship_voyages"]
    w2 = params["weight_ship_distance"]
    w3 = params["weight_personnel_distance"]
    I = [r["port"] for r in ports]
    K = [r["ship_class"] for r in classes]
    J = [r["voyage"] for r in voyages]
    dem = {r["port"]: float(r["men_to_transport"]) for r in ports}
    cap = {r["ship_class"]: float(r["capacity_men"]) for r in classes}
    avail = {r["ship_class"]: float(r["ships_available"]) for r in classes}
    dist = {r["voyage"]: float(r["distance"]) for r in voyages}
    visits = {j: [] for j in J}
    for r in read_csv("data/voyage_ports.csv"):
        visits[r["voyage"]].append(r["port"])
    sc = set((r["port"], r["ship_class"]) for r in read_csv("data/port_ship_capability.csv"))
    VC = [(j, k) for j in J for k in K if all((i, k) in sc for i in visits[j])]

    variables = []
    obj = {}
    for (j, k) in VC:
        z = f"z[{j},{k}]"
        variables.append({"name": z, "type": "integer", "lb": 0, "ub": avail[k]})
        obj[z] = w1 + w2 * dist[j]
        for i in visits[j]:
            y = f"y[{j},{k},{i}]"
            variables.append({"name": y, "type": "continuous", "lb": 0, "ub": None})
            obj[y] = w3 * dist[j]
    constraints = []
    for i in I:
        constraints.append({"name": f"demand[{i}]", "coefficients": {f"y[{j},{k},{i}]": 1 for (j, k) in VC if i in visits[j]}, "sense": ">=", "rhs": dem[i]})
    for (j, k) in VC:
        coef = {f"y[{j},{k},{i}]": 1 for i in visits[j]}
        coef[f"z[{j},{k}]"] = -cap[k]
        constraints.append({"name": f"voycap[{j},{k}]", "coefficients": coef, "sense": "<=", "rhs": 0})
    for k in K:
        constraints.append({"name": f"shiplim[{k}]", "coefficients": {f"z[{j},{kk}]": 1 for (j, kk) in VC if kk == k}, "sense": "<=", "rhs": avail[k]})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
