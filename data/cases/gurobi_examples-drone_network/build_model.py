def build_model():
    par_raw = {r["parameter"]: r["value"] for r in read_csv("data/parameters.csv")}
    start_date = par_raw["start_date"]
    end_date = par_raw["end_date"]
    n_days = float(par_raw["n_days"])
    n_drones = float(par_raw["n_drones"])
    speed = float(par_raw["speed_kmh"])
    maint = float(par_raw["maintenance_minutes"]) / 60.0

    sel_ids = set([r["ID_Base"] for r in read_csv("data/selected_stations.csv")])
    base_name = {}
    for r in read_csv("data/BaseStations.csv"):
        if r["ID_Base"] in sel_ids:
            base_name[r["ID_Base"]] = r["Street"] + " " + r["Type"]

    inc_loc = {}
    counts = {}
    for r in read_csv("data/OHCAs.csv"):
        if start_date <= r["ReceivedTime"] <= end_date:
            oid = r["ID_OHCA"]
            loc = r["Incident_Location"]
            inc_loc[oid] = loc
            counts[loc] = counts.get(loc, 0) + 1

    lam = {loc: round(cnt / (24.0 * n_days), 6) for loc, cnt in counts.items()}

    I, J, pairs = [], [], []
    seen_i, seen_j, seen_row, dist = {}, {}, {}, {}
    for bid, oid, d_str in read_csv_rows("data/Base_to_OHCA_distance.csv")[1:]:
        if bid in base_name and oid in inc_loc:
            i, j, d_val = inc_loc[oid], base_name[bid], float(d_str)
            key = (d_val, i, j)
            if key not in seen_row:
                seen_row[key] = 1
                if i not in seen_i:
                    seen_i[i] = 1
                    I.append(i)
                if j not in seen_j:
                    seen_j[j] = 1
                    J.append(j)
                pairs.append((i, j))
                dist[i, j] = d_val

    stime = {(i, j): maint + 2.0 * 0.001 * dist[i, j] / speed for (i, j) in pairs}
    vbar = 2.0 * sum(stime.values())
    L = sum(lam[i] for i in I)

    x = {j: f"x[{j}]" for j in J}
    y = {(i, j): f"y[{i},{j}]" for (i, j) in pairs}
    V = {j: f"V[{j}]" for j in J}
    nu = {(i, j): f"nu[{i},{j}]" for (i, j) in pairs}

    variables = [{"name": x[j], "type": "binary", "lb": 0, "ub": 1} for j in J]
    variables += [{"name": y[p], "type": "binary", "lb": 0, "ub": 1} for p in pairs]
    variables += [{"name": V[j], "type": "continuous", "lb": 0, "ub": vbar} for j in J]
    variables += [{"name": nu[p], "type": "continuous", "lb": 0, "ub": None} for p in pairs]

    obj = {}
    for (i, j) in pairs:
        obj[nu[i, j]] = 0.5 * lam[i] / L
        obj[y[i, j]] = (lam[i] * dist[i, j] / speed) / L

    cons = []
    for (i, j) in pairs:
        cons.append({"name": f"select[{i},{j}]", "coefficients": {y[i, j]: 1.0, x[j]: -1.0}, "sense": "<=", "rhs": 0.0})
    cons.append({"name": "drone_limit", "coefficients": {x[j]: 1.0 for j in J}, "sense": "<=", "rhs": n_drones})
    for i in I:
        cons.append({"name": f"ohca[{i}]", "coefficients": {y[i, j]: 1.0 for j in J if (i, j) in dist}, "sense": "=", "rhs": 1.0})
    for j in J:
        cons.append({"name": f"stability[{j}]", "coefficients": {y[i, j]: lam[i] * stime[i, j] for i in I if (i, j) in dist}, "sense": "<=", "rhs": 1.0})
        c_aux = {V[j]: 1.0}
        for i in I:
            if (i, j) in dist:
                c_aux[y[i, j]] = -lam[i] * (stime[i, j] ** 2)
                c_aux[nu[i, j]] = -lam[i] * stime[i, j]
        cons.append({"name": f"aux0[{j}]", "coefficients": c_aux, "sense": "=", "rhs": 0.0})
    for (i, j) in pairs:
        cons.append({"name": f"aux1[{i},{j}]", "coefficients": {nu[i, j]: 1.0, V[j]: -1.0}, "sense": "<=", "rhs": 0.0})
        cons.append({"name": f"aux2[{i},{j}]", "coefficients": {nu[i, j]: 1.0, y[i, j]: -vbar}, "sense": "<=", "rhs": 0.0})
        cons.append({"name": f"aux3[{i},{j}]", "coefficients": {nu[i, j]: 1.0, V[j]: -1.0, y[i, j]: -vbar}, "sense": ">=", "rhs": -vbar})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": cons}
