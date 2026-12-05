def build_model():
    techs = read_csv("data/technicians.csv")
    jobs = read_csv("data/job_types.csv")
    quals = read_csv("data/qualifications.csv")
    custs = read_csv("data/customers.csv")
    tt = read_csv("data/travel_times.csv")
    p = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    H, PEN, FR = p["time_horizon_min"], p["unfilled_job_penalty"], p["time_window_penalty_fraction"]
    K = [r["technician"] for r in techs]
    cap = {r["technician"]: float(r["capacity_min"]) for r in techs}
    depot = {r["technician"]: r["depot"] for r in techs}
    D = sorted(set(depot.values()))
    prio = {r["job_type"]: float(r["priority"]) for r in jobs}
    jdur = {r["job_type"]: float(r["duration_min"]) for r in jobs}
    C = [r["customer"] for r in custs]
    loc = {r["customer"]: r["location"] for r in custs}
    dur = {r["customer"]: jdur[r["job_type"]] for r in custs}
    pr = {r["customer"]: prio[r["job_type"]] for r in custs}
    ts = {r["customer"]: float(r["window_start"]) for r in custs}
    te = {r["customer"]: float(r["window_end"]) for r in custs}
    due = {r["customer"]: float(r["due_time"]) for r in custs}
    can = {(r["technician"], r["job_type"]): 1 for r in quals}
    jt = {r["customer"]: r["job_type"] for r in custs}
    dist = {}
    for r in tt:
        dist[(r["location_a"], r["location_b"])] = float(r["travel_min"])
        dist[(r["location_b"], r["location_a"])] = float(r["travel_min"])
    L = sorted(set([a for (a, b) in dist.keys()]) | set(D) | set(loc.values()))
    for l in L:
        dist[(l, l)] = 0.0
    J = [loc[c] for c in C]
    V = []
    for c in C:
        V.append({"name": f"g[{c}]", "type": "binary", "lb": 0, "ub": 1})
        for v in ["z", "xa", "xb"]:
            V.append({"name": f"{v}[{c}]", "type": "continuous", "lb": 0, "ub": None})
        for k in K:
            V.append({"name": f"x[{c},{k}]", "type": "binary", "lb": 0, "ub": 1})
    for k in K:
        V.append({"name": f"u[{k}]", "type": "binary", "lb": 0, "ub": 1})
        for i in L:
            for j in L:
                bad = (i in D and i != depot[k]) or (j in D and j != depot[k])
                V.append({"name": f"y[{i},{j},{k}]", "type": "integer" if bad else "binary", "lb": 0, "ub": 0 if bad else 1})
    for l in L:
        V.append({"name": f"t[{l}]", "type": "continuous", "lb": 0, "ub": H})
    obj = {}
    for c in C:
        obj[f"z[{c}]"] = pr[c]
        obj[f"xa[{c}]"] = FR * PEN * pr[c]
        obj[f"xb[{c}]"] = FR * PEN * pr[c]
        obj[f"g[{c}]"] = PEN * pr[c]
    R = []
    for c in C:
        a = {f"x[{c},{k}]": 1 for k in K if can.get((k, jt[c]), 0) == 1}
        a[f"g[{c}]"] = 1
        R.append({"name": f"assignToJob[{c}]", "coefficients": a, "sense": "=", "rhs": 1})
        R.append({"name": f"assignOne[{c}]", "coefficients": {f"x[{c},{k}]": 1 for k in K}, "sense": "<=", "rhs": 1})
    for k in K:
        a = {f"x[{c},{k}]": dur[c] for c in C}
        for i in L:
            for j in L:
                a[f"y[{i},{j},{k}]"] = dist[(i, j)]
        a[f"u[{k}]"] = -cap[k]
        R.append({"name": f"techCapacity[{k}]", "coefficients": a, "sense": "<=", "rhs": 0})
        for c in C:
            a = {f"y[{i},{loc[c]},{k}]": 1 for i in L}
            a[f"x[{c},{k}]"] = -1
            R.append({"name": f"techTour1[{k},{c}]", "coefficients": a, "sense": "=", "rhs": 0})
            a = {f"y[{loc[c]},{j},{k}]": 1 for j in L}
            a[f"x[{c},{k}]"] = -1
            R.append({"name": f"techTour2[{k},{c}]", "coefficients": a, "sense": "=", "rhs": 0})
        a = {f"y[{j},{depot[k]},{k}]": 1 for j in J}
        a[f"u[{k}]"] = -1
        R.append({"name": f"sameDepot1[{k}]", "coefficients": a, "sense": "=", "rhs": 0})
        a = {f"y[{depot[k]},{j},{k}]": 1 for j in J}
        a[f"u[{k}]"] = -1
        R.append({"name": f"sameDepot2[{k}]", "coefficients": a, "sense": "=", "rhs": 0})
    for i in C:
        for j in C:
            M = H + dur[i] + dist[(loc[i], loc[j])]
            a = {f"y[{loc[i]},{loc[j]},{k}]": -M for k in K}
            if loc[i] != loc[j]:
                a[f"t[{loc[j]}]"] = 1
                a[f"t[{loc[i]}]"] = -1
            R.append({"name": f"tempoCustomer[{i},{j}]", "coefficients": a, "sense": ">=", "rhs": dur[i] + dist[(loc[i], loc[j])] - M})
    for d in D:
        for j in C:
            M = H + dist[(d, loc[j])]
            a = {f"y[{d},{loc[j]},{k}]": -M for k in K}
            a[f"t[{loc[j]}]"] = 1
            a[f"t[{d}]"] = -1
            R.append({"name": f"tempoDepot[{d},{j}]", "coefficients": a, "sense": ">=", "rhs": dist[(d, loc[j])] - M})
    for c in C:
        R.append({"name": f"timeWinA[{c}]", "coefficients": {f"t[{loc[c]}]": 1, f"xa[{c}]": 1}, "sense": ">=", "rhs": ts[c]})
        R.append({"name": f"timeWinB[{c}]", "coefficients": {f"t[{loc[c]}]": 1, f"xb[{c}]": -1}, "sense": "<=", "rhs": te[c]})
        R.append({"name": f"lateness[{c}]", "coefficients": {f"z[{c}]": 1, f"t[{loc[c]}]": -1}, "sense": ">=", "rhs": dur[c] - due[c]})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": R}
