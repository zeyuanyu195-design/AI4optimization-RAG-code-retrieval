def build_model():
    st_rows = read_csv("data/top_stations.csv")
    fl_rows = read_csv("data/stations_flow.csv")
    p_raw = {r["parameter"]: r["value"] for r in read_csv("data/parameters.csv")}
    day = p_raw["target_date"]
    t0 = int(float(p_raw["start_hour"]))
    t_end = int(float(p_raw["end_hour"]))
    N = float(p_raw["num_bikes"])
    M = float(p_raw["transfer_big_m"])

    I = [r["station"] for r in st_rows]
    cap = {r["station"]: float(r["capacity"]) for r in st_rows}
    T = list(range(t0, t_end + 1))

    s = {}
    e = {}
    ST = []
    for r in fl_rows:
        parts = r["datetime"].split(" ")
        if parts[0] == day:
            hr = int(parts[1].split(":")[0])
            if t0 <= hr <= t_end:
                i = r["station"]
                ST.append((i, hr))
                s[(i, hr)] = float(r["start_forecast"])
                e[(i, hr)] = float(r["end_forecast"])

    V = []
    obj = {}
    for (i, t) in ST:
        for vn in ("y", "z", "q", "l"):
            V.append({"name": f"{vn}[{i},{t}]", "type": "continuous", "lb": 0, "ub": None})
        for vn in ("x", "w"):
            V.append({"name": f"{vn}[{i},{t}]", "type": "binary", "lb": 0, "ub": 1})
            obj[f"{vn}[{i},{t}]"] = 1
        obj[f"l[{i},{t}]"] = 1
        if t != t0:
            V.append({"name": f"a[{i},{t}]", "type": "continuous", "lb": None, "ub": None})
            V.append({"name": f"u[{i},{t}]", "type": "binary", "lb": 0, "ub": 1})

    R = []
    for i in I:
        R.append({"name": f"init[{i}]", "coefficients": {f"q[{i},{t0}]": 1}, "sense": "=", "rhs": 0})
    for (i, t) in ST:
        R.append({"name": f"ub_y[{i},{t}]", "coefficients": {f"y[{i},{t}]": 1}, "sense": "<=", "rhs": cap[i]})
        R.append({"name": f"lb_z[{i},{t}]", "coefficients": {f"z[{i},{t}]": 1}, "sense": ">=", "rhs": e[(i, t)] - s[(i, t)] - cap[i]})
        R.append({"name": f"ub_z[{i},{t}]", "coefficients": {f"z[{i},{t}]": 1}, "sense": "<=", "rhs": max(0.0, e[(i, t)] - s[(i, t)])})
        R.append({"name": f"ub_q[{i},{t}]", "coefficients": {f"q[{i},{t}]": 1}, "sense": "<=", "rhs": cap[i]})
        R.append({"name": f"loss[{i},{t}]", "coefficients": {f"l[{i},{t}]": 1, f"z[{i},{t}]": -1, f"y[{i},{t}]": 1, f"q[{i},{t}]": 1}, "sense": ">=", "rhs": s[(i, t)] - e[(i, t)]})
        R.append({"name": f"rel_yx[{i},{t}]", "coefficients": {f"y[{i},{t}]": 1, f"x[{i},{t}]": -M}, "sense": "<=", "rhs": 0})
        R.append({"name": f"rel_zw[{i},{t}]", "coefficients": {f"z[{i},{t}]": 1, f"w[{i},{t}]": -M}, "sense": "<=", "rhs": 0})
        if t != t0:
            tp = t - 1
            L = max(0.0, s[(i, tp)] - e[(i, tp)])
            R.append({"name": f"aux[{i},{t}]", "coefficients": {f"a[{i},{t}]": 1, f"y[{i},{tp}]": -1, f"q[{i},{tp}]": -1, f"z[{i},{tp}]": 1}, "sense": "=", "rhs": e[(i, tp)] - s[(i, tp)]})
            R.append({"name": f"inv_ge[{i},{t}]", "coefficients": {f"q[{i},{t}]": 1, f"a[{i},{t}]": -1}, "sense": ">=", "rhs": 0})
            R.append({"name": f"inv_u0[{i},{t}]", "coefficients": {f"q[{i},{t}]": 1, f"u[{i},{t}]": -cap[i]}, "sense": "<=", "rhs": 0})
            R.append({"name": f"inv_u1[{i},{t}]", "coefficients": {f"q[{i},{t}]": 1, f"a[{i},{t}]": -1, f"u[{i},{t}]": L}, "sense": "<=", "rhs": L})
    for t in T:
        R.append({"name": f"tot_bikes[{t}]", "coefficients": {f"y[{i},{t}]": 1 for (i, tt) in ST if tt == t}, "sense": "<=", "rhs": N})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": R}
