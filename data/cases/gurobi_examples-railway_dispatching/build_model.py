def build_model():
    stations = read_csv("data/stations.csv")
    tracks = read_csv("data/tracks.csv")
    routes = {r["id"]: r["resources"].split("-") for r in read_csv("data/routes.csv")}
    train_rows = read_csv("data/trains.csv")
    dur = {r["id"]: float(r["duration"]) for r in stations + tracks}
    cap = {r["id"]: int(r["capacity"]) for r in stations + tracks}
    resources = [r["id"] for r in stations + tracks]
    trains = [r["id"] for r in train_rows]
    path = {}
    for r in train_rows:
        full = routes[r["route"]]
        first = [k for k in range(len(full)) if full[k] == r["start"]][0]
        path[r["id"]] = full[first:]
    M = sum(dur.values()) * len(trains)

    def_t = {}
    variables = []
    for tr in trains:
        p = path[tr]
        for k in range(len(p)):
            def_t[(tr, p[k])] = f"t[{tr},{p[k]}]"
            variables.append({"name": f"t[{tr},{p[k]}]", "type": "continuous", "lb": 0, "ub": 0 if k == 0 else None})
        variables.append({"name": f"tf[{tr}]", "type": "continuous", "lb": 0, "ub": None})
    nxt = {}
    for tr in trains:
        p = path[tr]
        for k in range(len(p)):
            nxt[(tr, p[k])] = def_t[(tr, p[k + 1])] if k < len(p) - 1 else f"tf[{tr}]"
    cons = []
    for tr in trains:
        p = path[tr]
        for k in range(len(p) - 1):
            cons.append({"name": f"prec[{tr},{p[k]}]", "coefficients": {def_t[(tr, p[k + 1])]: 1, def_t[(tr, p[k])]: -1}, "sense": ">=", "rhs": dur[p[k]]})
        cons.append({"name": f"finish[{tr}]", "coefficients": {f"tf[{tr}]": 1, def_t[(tr, p[-1])]: -1}, "sense": "=", "rhs": dur[p[-1]]})

    for r in resources:
        users = [tr for tr in trains if (tr, r) in def_t]
        n = len(users)
        xname = {}
        for a in range(n):
            for b in range(a + 1, n):
                i = users[a]
                j = users[b]
                tir = def_t[(i, r)]
                tjr = def_t[(j, r)]
                tiu = nxt[(i, r)]
                tjv = nxt[(j, r)]
                yab = f"y[{r},{i},{j}]"
                yba = f"y[{r},{j},{i}]"
                x = f"x[{r},{i},{j}]"
                xname[(i, j)] = x
                no_meet = n > cap[r] and cap[r] <= 1
                variables.append({"name": yab, "type": "binary", "lb": 0, "ub": 1})
                variables.append({"name": yba, "type": "binary", "lb": 0, "ub": 1})
                variables.append({"name": x, "type": "integer" if no_meet else "binary", "lb": 0, "ub": 0 if no_meet else 1})
                cons.append({"name": f"before[{r},{i},{j}]", "coefficients": {tjr: 1, tiu: -1, yab: -M}, "sense": ">=", "rhs": -M})
                cons.append({"name": f"before[{r},{j},{i}]", "coefficients": {tir: 1, tjv: -1, yba: -M}, "sense": ">=", "rhs": -M})
                cons.append({"name": f"meet1[{r},{i},{j}]", "coefficients": {tjv: 1, tir: -1, x: -M}, "sense": ">=", "rhs": -M})
                cons.append({"name": f"meet2[{r},{i},{j}]", "coefficients": {tiu: 1, tjr: -1, x: -M}, "sense": ">=", "rhs": -M})
                cons.append({"name": f"one_of[{r},{i},{j}]", "coefficients": {yab: 1, yba: 1, x: 1}, "sense": "=", "rhs": 1})
        if n > cap[r] and cap[r] > 1:
            k = cap[r] + 1
            for mask in range(2 ** n):
                members = [q for q in range(n) if (mask // (2 ** q)) % 2 == 1]
                if len(members) == k:
                    coef = {xname[(users[members[a]], users[members[b]])]: 1 for a in range(k) for b in range(a + 1, k)}
                    label = str([users[q] for q in members]).replace("'", "").replace(" ", "")
                    cons.append({"name": f"hotspot[{r},{label}]", "coefficients": coef, "sense": "<=", "rhs": k * (k - 1) / 2 - 1})

    min_total = sum(dur[res] for tr in trains for res in path[tr])
    objective = {"sense": "min", "coefficients": {f"tf[{tr}]": 1 for tr in trains}, "constant": -min_total}
    return {"variables": variables, "objective": objective, "constraints": cons}
