def build_model():
    rot = read_csv("data/flight_rotations_2006-07-01.csv")
    sp = {r["aircraft"]: r["airport"] for r in read_csv("data/starting_positions.csv")}
    ep = {r["aircraft"]: r["airport"] for r in read_csv("data/ending_positions.csv")}
    it = read_csv("data/flight_iterinaries.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    n_ap = int(par["n_airports"])
    alpha = par["alpha"]

    order = []
    deg = {}
    for r in rot:
        for ap in (r["ori"], r["des"]):
            if ap not in deg:
                deg[ap] = 0
                order.append(ap)
            deg[ap] += 1
    top = set([ap for _, _, ap in sorted([(-deg[ap], k, ap) for k, ap in enumerate(order)])[:n_ap]])
    N = [ap for ap in order if ap in top]

    A = []
    af = {}
    ori = {}
    des = {}
    t0 = {}
    t1 = {}
    for r in rot:
        if r["ori"] in top and r["des"] in top:
            f = str(int(r["flight"]))
            a = r["aircraft"]
            if a not in af:
                A.append(a)
                af[a] = []
            af[a].append(f)
            ori[f] = r["ori"]
            des[f] = r["des"]
            s = r["start_time"].split(":")
            e = r["end_time"].split(":")
            t0[f] = int(s[0]) * 60 + int(s[1])
            t1[f] = int(e[0]) * 60 + int(e[1])

    rev = {}
    for r in it:
        f = str(int(float(r["flight"])))
        rev[f] = rev.get(f, 0.0) + float(r["cost"]) * float(r["n_pass"])

    arcs = {}
    dp = {}
    dm = {}
    for a in A:
        src = f"source_{a}"
        snk = f"sink_{a}"
        af[a].extend([src, snk])
        for u in (src, snk):
            ori[u] = ep[a]
            des[u] = sp[a]
        t0[src] = 0
        t1[src] = 0
        t0[snk] = 1439
        t1[snk] = 1439
        arcs[a] = []
        dp[a] = {f: [] for f in af[a]}
        dm[a] = {f: [] for f in af[a]}
        for u in af[a]:
            for v in af[a]:
                if (u != v and t1[u] < t0[v] and des[u] == ori[v]) or (u == src and v == snk):
                    arcs[a].append((u, v))
                    dp[a][u].append(v)
                    dm[a][v].append(u)

    x = {(a, f): f"x[{a},{f}]" for a in A for f in af[a]}
    y = {(a, u, v): f"y[{a},{u},{v}]" for a in A for (u, v) in arcs[a]}
    variables = [{"name": x[k], "type": "binary", "lb": 0, "ub": 1} for k in x]
    variables += [{"name": y[k], "type": "binary", "lb": 0, "ub": 1} for k in y]
    objective = {
        "sense": "min",
        "coefficients": {x[a, f]: -rev[f] for a in A for f in af[a] if f in rev},
        "constant": sum(rev[f] for a in A for f in af[a] if f in rev),
    }

    cons = []
    for a in A:
        src = f"source_{a}"
        snk = f"sink_{a}"
        cons.append({"name": f"src[{a}]", "coefficients": {y[a, src, v]: 1 for v in dp[a][src]}, "sense": "=", "rhs": 1})
        cons.append({"name": f"snk[{a}]", "coefficients": {y[a, u, snk]: 1 for u in dm[a][snk]}, "sense": "=", "rhs": 1})
        for f in af[a]:
            if not f.startswith("s"):
                c = {y[a, f, v]: 1 for v in dp[a][f]}
                for u in dm[a][f]:
                    c[y[a, u, f]] = c.get(y[a, u, f], 0) - 1
                cons.append({"name": f"flow[{a},{f}]", "coefficients": c, "sense": "=", "rhs": 0})
            c2 = {y[a, f, v]: -1 for v in dp[a][f]}
            c2[x[a, f]] = 1
            cons.append({"name": f"link[{a},{f}]", "coefficients": c2, "sense": "<=", "rhs": 0})

    for i in N:
        dep = [(a, f) for a in A for f in af[a] if ori[f] == i]
        arr = [(a, f) for a in A for f in af[a] if des[f] == i]
        cons.append({"name": f"dep[{i}]", "coefficients": {x[a, f]: 1 for (a, f) in dep}, "sense": "<=", "rhs": alpha * len(dep)})
        cons.append({"name": f"arr[{i}]", "coefficients": {x[a, f]: 1 for (a, f) in arr}, "sense": "<=", "rhs": alpha * len(arr)})

    return {"variables": variables, "objective": objective, "constraints": cons}
