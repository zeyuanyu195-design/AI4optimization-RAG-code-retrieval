def build_model():
    rows = read_csv("data/farms.csv")
    p = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    N = [r["farm"] for r in rows]
    xy = {r["farm"]: (float(r["x_coord"]), float(r["y_coord"])) for r in rows}
    q = {r["farm"]: float(r["collection"]) for r in rows}
    freq = {r["farm"]: r["frequency"] for r in rows}
    dep = [i for i in N if freq[i] == "depot"][0]
    A = [i for i in N if freq[i] == "alternate"]
    T = [str(k) for k in range(1, int(p["num_day_types"]) + 1)]
    daily_load = sum(q[i] for i in N if freq[i] != "alternate")
    E = [(N[a], N[b]) for a in range(len(N)) for b in range(a + 1, len(N))]
    dist = {(i, j): ((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5 for (i, j) in E}
    big = len(N) - 1
    V, obj, R = [], {}, []
    for k in T:
        for (i, j) in E:
            V.append({"name": f"x[{i},{j},{k}]", "type": "binary", "lb": 0, "ub": 1})
            V.append({"name": f"f[{i},{j},{k}]", "type": "continuous", "lb": 0, "ub": None})
            V.append({"name": f"f[{j},{i},{k}]", "type": "continuous", "lb": 0, "ub": None})
            obj[f"x[{i},{j},{k}]"] = dist[(i, j)]
            R.append({"name": f"link[{i},{j},{k}]", "coefficients": {f"f[{i},{j},{k}]": 1, f"f[{j},{i},{k}]": 1, f"x[{i},{j},{k}]": -big}, "sense": "<=", "rhs": 0})
        for i in A:
            lb = 1 if (i == str(int(p["anchor_farm"])) and k == str(int(p["anchor_day_type"]))) else 0
            V.append({"name": f"y[{i},{k}]", "type": "binary" if lb == 0 else "integer", "lb": lb, "ub": 1})
        for i in N:
            deg = {f"x[{a},{b},{k}]": 1 for (a, b) in E if a == i or b == i}
            bal = {}
            for (a, b) in E:
                if b == i:
                    bal[f"f[{a},{b},{k}]"] = 1
                    bal[f"f[{b},{a},{k}]"] = -1
                if a == i:
                    bal[f"f[{b},{a},{k}]"] = 1
                    bal[f"f[{a},{b},{k}]"] = -1
            if freq[i] == "alternate":
                deg[f"y[{i},{k}]"] = -2
                bal[f"y[{i},{k}]"] = -1
                R.append({"name": f"degree[{i},{k}]", "coefficients": deg, "sense": "=", "rhs": 0})
                R.append({"name": f"connect[{i},{k}]", "coefficients": bal, "sense": "=", "rhs": 0})
            else:
                R.append({"name": f"degree[{i},{k}]", "coefficients": deg, "sense": "=", "rhs": 2})
                if i != dep:
                    R.append({"name": f"connect[{i},{k}]", "coefficients": bal, "sense": "=", "rhs": 1})
        R.append({"name": f"tanker[{k}]", "coefficients": {f"y[{i},{k}]": q[i] for i in A}, "sense": "<=", "rhs": p["tanker_capacity"] - daily_load})
    for i in A:
        R.append({"name": f"visited[{i}]", "coefficients": {f"y[{i},{k}]": 1 for k in T}, "sense": "=", "rhs": 1})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": R}
