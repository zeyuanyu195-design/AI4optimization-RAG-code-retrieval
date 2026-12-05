def build_model():
    data = read_json("data/instance.json")
    nodes = [data["depot"]] + list(data["customers"])
    n = len(data["customers"])
    Q = float(data["vehicle_capacity"])
    I, I0 = list(range(1, n + 1)), list(range(n + 1))

    q = [float(nd["demand"]) for nd in nodes]
    a = [float(nd["ready_time"]) for nd in nodes]
    b = [float(nd["due_date"]) for nd in nodes]
    sig = [float(nd["service_time"]) for nd in nodes]
    dist = data["distance_matrix"]
    fold = data.get("travel_time_includes_service_time", False)

    tau, A = {}, []
    for i in I0:
        for j in I0:
            if i != j:
                tv = float(dist[i][j]) + (0.0 if fold else sig[i])
                if a[j] - b[i] > tv:
                    tv = a[j] - b[i]
                tau[i, j] = tv
                if a[i] + tv <= b[j] and (i == 0 or j == 0 or q[i] + q[j] <= Q):
                    A.append((i, j))

    x = {(i, j): f"x[{i},{j}]" for i, j in A}
    t = {i: f"t[{i}]" for i in I}
    y = {i: f"y[{i}]" for i in I}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i, j in A]
    variables += [{"name": t[i], "type": "continuous", "lb": a[i], "ub": b[i]} for i in I]
    variables += [{"name": y[i], "type": "continuous", "lb": q[i], "ub": Q} for i in I]

    obj = {x[0, j]: 1.0 for j in I if (0, j) in x}
    rows = []
    for i in I:
        rows.append(({x[i, j]: 1.0 for j in I0 if (i, j) in x}, "=", 1.0))
    for i in I0:
        co = {x[i, j]: 1.0 for j in I0 if (i, j) in x}
        co.update({x[j, i]: -1.0 for j in I0 if (j, i) in x})
        rows.append((co, "=", 0.0))
    for i in I:
        for j in I:
            if i != j and (i, j) in x:
                Tij = b[i] - a[j]
                rows.append(({t[j]: 1.0, t[i]: -1.0, x[i, j]: -(tau[i, j] + Tij)}, ">=", -Tij))
    for i in I:
        for j in I:
            if i != j:
                co = {y[j]: 1.0, y[i]: -1.0}
                if (i, j) in x:
                    co[x[i, j]] = -Q
                rows.append((co, ">=", q[j] - Q))

    constraints = [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": rhs} for k, (co, s, rhs) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
