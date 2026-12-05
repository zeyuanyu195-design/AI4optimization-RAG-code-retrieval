def build_model():
    rows = read_csv("data/locations.csv")
    p = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    N = [r["location"] for r in rows]
    xy = {r["location"]: (float(r["x_km"]), float(r["y_km"])) for r in rows}
    dep = [r["location"] for r in rows if r["is_depot"] == "1"][0]
    C = [i for i in N if i != dep]
    K = list(range(int(p["num_vans"])))
    kmpm = p["speed_km_per_hour"] / 60.0
    A = [(i, j) for i in N for j in N if i != j]
    tm = {(i, j): ((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5 / kmpm for (i, j) in A}
    W = p["van_count_weight"]
    nC = len(C)
    V = []
    for k in K:
        V.extend([{"name": f"x[{i},{j},{k}]", "type": "binary", "lb": 0, "ub": 1} for (i, j) in A])
        V.extend([{"name": f"y[{i},{k}]", "type": "binary", "lb": 0, "ub": 1} for i in N])
        V.append({"name": f"z[{k}]", "type": "binary", "lb": 0, "ub": 1})
        V.append({"name": f"t[{k}]", "type": "continuous", "lb": 0, "ub": p["max_route_minutes"]})
    V.append({"name": "s", "type": "continuous", "lb": 0, "ub": None})
    V.extend([{"name": f"o[{i}]", "type": "continuous", "lb": 1, "ub": nC} for i in C])
    obj = {f"z[{k}]": W for k in K}
    obj["s"] = 1
    R = []
    for k in K:
        for i in C:
            R.append({"name": f"visitCustomer[{i},{k}]", "coefficients": {f"y[{i},{k}]": 1, f"z[{k}]": -1}, "sense": "<=", "rhs": 0})
        a = {f"x[{i},{j},{k}]": tm[(i, j)] for (i, j) in A if j != dep}
        a[f"t[{k}]"] = -1
        R.append({"name": f"travelTime[{k}]", "coefficients": a, "sense": "=", "rhs": 0})
        R.append({"name": f"depot[{k}]", "coefficients": {f"y[{dep},{k}]": 1, f"z[{k}]": -1}, "sense": "=", "rhs": 0})
        for j in N:
            a = {f"x[{i},{j},{k}]": 1 for i in N if i != j}
            a[f"y[{j},{k}]"] = -1
            R.append({"name": f"arrive[{j},{k}]", "coefficients": a, "sense": "=", "rhs": 0})
            a = {f"x[{j},{i},{k}]": 1 for i in N if i != j}
            a[f"y[{j},{k}]"] = -1
            R.append({"name": f"leave[{j},{k}]", "coefficients": a, "sense": "=", "rhs": 0})
        if k > 0:
            a = {f"y[{i},{k - 1}]": 1 for i in N}
            for i in N:
                a[f"y[{i},{k}]"] = -1
            R.append({"name": f"breakSymm[{k}]", "coefficients": a, "sense": ">=", "rhs": 0})
        R.append({"name": f"maxTime[{k}]", "coefficients": {f"t[{k}]": 1, "s": -1}, "sense": "<=", "rhs": 0})
    for i in C:
        R.append({"name": f"visitAll[{i}]", "coefficients": {f"y[{i},{k}]": 1 for k in K}, "sense": "=", "rhs": 1})
    for (i, j) in A:
        if i != dep and j != dep:
            a = {f"x[{i},{j},{k}]": nC for k in K}
            a[f"o[{i}]"] = 1
            a[f"o[{j}]"] = -1
            R.append({"name": f"subtour[{i},{j}]", "coefficients": a, "sense": "<=", "rhs": nC - 1})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": R}
