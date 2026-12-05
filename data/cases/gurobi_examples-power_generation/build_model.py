def build_model():
    plants = read_csv("data/plants.csv")
    types = {r["plant_type"]: r for r in read_csv("data/plant_types.csv")}
    fuels = {r["fuel_type"]: r for r in read_csv("data/fuel_costs.csv")}
    demand_rows = read_csv("data/demand.csv")
    health_rows = read_csv("data/health_costs.csv")
    P = [r["plant"] for r in plants]
    H = sorted([int(r["hour"]) for r in demand_rows])
    dem = {int(r["hour"]): float(r["demand_mwh"]) for r in demand_rows}
    cap = {r["plant"]: float(r["capacity_mwh"]) for r in plants}
    ptype = {r["plant"]: r["plant_type"] for r in plants}
    fuel = {r["plant"]: fuels[r["fuel_type"]] for r in plants}
    fc = {i: float(fuel[i]["fuel_cost_per_mwh"]) for i in P}
    oc = {i: float(fuel[i]["operating_cost_per_hour_on"]) for i in P}
    sc = {i: float(fuel[i]["startup_cost"]) for i in P}  # shutdown cost assumed equal to startup cost
    mfrac = {i: float(types[ptype[i]]["min_output_fraction"]) for i in P}
    ramp = {i: float(types[ptype[i]]["ramp_fraction"]) for i in P}
    must = {i: int(types[ptype[i]]["must_run"]) == 1 for i in P}
    health = {(i, h): 0.0 for i in P for h in H}
    for r in health_rows:
        health[(r["plant"], int(r["hour"]))] = float(r["health_cost_per_mwh"])

    variables = []
    obj = {}
    for i in P:
        for h in H:
            variables.append({"name": f"z[{i},{h}]", "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": f"u[{i},{h}]", "type": "binary", "lb": 0, "ub": 1})
            variables.append({"name": f"v[{i},{h}]", "type": "binary", "lb": 0, "ub": 1})
            variables.append({"name": f"w[{i},{h}]", "type": "binary", "lb": 0, "ub": 1})
            obj[f"z[{i},{h}]"] = fc[i] + health[(i, h)]
            obj[f"u[{i},{h}]"] = oc[i]
            obj[f"v[{i},{h}]"] = sc[i]
            obj[f"w[{i},{h}]"] = sc[i]
    cons = []
    for h in H:
        cons.append({"name": f"demand[{h}]", "coefficients": {f"z[{i},{h}]": 1 for i in P}, "sense": "=", "rhs": dem[h]})
    for i in P:
        for k in range(len(H)):
            h = H[k]
            z = f"z[{i},{h}]"
            u = f"u[{i},{h}]"
            cons.append({"name": f"maxgen[{i},{h}]", "coefficients": {z: 1, u: -cap[i]}, "sense": "<=", "rhs": 0})
            cons.append({"name": f"mingen[{i},{h}]", "coefficients": {z: 1, u: -mfrac[i] * cap[i]}, "sense": ">=", "rhs": 0})
            if must[i]:
                cons.append({"name": f"mustrun[{i},{h}]", "coefficients": {z: 1}, "sense": ">=", "rhs": mfrac[i] * cap[i]})
            cons.append({"name": f"start_on[{i},{h}]", "coefficients": {f"v[{i},{h}]": 1, u: -1}, "sense": "<=", "rhs": 0})
            cons.append({"name": f"stop_off[{i},{h}]", "coefficients": {f"w[{i},{h}]": 1, u: 1}, "sense": "<=", "rhs": 1})
            if k > 0:
                g = H[k - 1]
                cons.append({"name": f"rampdown[{i},{h}]", "coefficients": {z: 1, f"z[{i},{g}]": -1}, "sense": ">=", "rhs": -ramp[i] * cap[i]})
                cons.append({"name": f"rampup[{i},{h}]", "coefficients": {z: 1, f"z[{i},{g}]": -1}, "sense": "<=", "rhs": ramp[i] * cap[i]})
                cons.append({"name": f"switch[{i},{h}]", "coefficients": {f"v[{i},{h}]": 1, f"w[{i},{h}]": -1, u: -1, f"u[{i},{g}]": 1}, "sense": "=", "rhs": 0})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": cons}
