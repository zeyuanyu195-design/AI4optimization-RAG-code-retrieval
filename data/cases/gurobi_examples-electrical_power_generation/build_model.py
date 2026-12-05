def build_model():
    thermal = read_csv("data/thermal_types.csv")
    periods = read_csv("data/periods.csv")
    hydro_rows = read_csv("data/hydro_units.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    K = [r["type"] for r in thermal]
    T = [r["period"] for r in periods]
    U = [r["unit"] for r in hydro_rows]
    avail = {r["type"]: float(r["available_units"]) for r in thermal}
    pmin = {r["type"]: float(r["min_output_mw"]) for r in thermal}
    pmax = {r["type"]: float(r["max_output_mw"]) for r in thermal}
    base = {r["type"]: float(r["base_cost_per_hour"]) for r in thermal}
    mwc = {r["type"]: float(r["cost_per_mw_hour_above_min"]) for r in thermal}
    sc = {r["type"]: float(r["startup_cost"]) for r in thermal}
    hours = {r["period"]: float(r["hours"]) for r in periods}
    dem = {r["period"]: float(r["demand_mw"]) for r in periods}
    hout = {r["unit"]: float(r["output_mw"]) for r in hydro_rows}
    hcost = {r["unit"]: float(r["cost_per_hour"]) for r in hydro_rows}
    hred = {r["unit"]: float(r["height_reduction_m_per_hour"]) for r in hydro_rows}
    hsc = {r["unit"]: float(r["startup_cost"]) for r in hydro_rows}
    n0 = params["units_on_before_first_period"]
    reserve = params["reserve_factor"]
    mwh_per_m = params["pumping_mwh_per_meter"]
    prev = {T[p]: T[p - 1] for p in range(len(T))}  # cyclic predecessor (T[-1] for the first period)

    variables = []
    obj = {}
    for k in K:
        for t in T:
            variables.append({"name": f"n[{k},{t}]", "type": "integer", "lb": 0, "ub": None})
            variables.append({"name": f"s[{k},{t}]", "type": "integer", "lb": 0, "ub": None})
            variables.append({"name": f"p[{k},{t}]", "type": "continuous", "lb": 0, "ub": None})
            obj[f"n[{k},{t}]"] = hours[t] * (base[k] - mwc[k] * pmin[k])
            obj[f"s[{k},{t}]"] = sc[k]
            obj[f"p[{k},{t}]"] = hours[t] * mwc[k]
    for u in U:
        for t in T:
            variables.append({"name": f"h[{u},{t}]", "type": "binary", "lb": 0, "ub": 1})
            variables.append({"name": f"hs[{u},{t}]", "type": "binary", "lb": 0, "ub": 1})
            obj[f"h[{u},{t}]"] = hours[t] * hcost[u]
            obj[f"hs[{u},{t}]"] = hsc[u]
    for t in T:
        variables.append({"name": f"pump[{t}]", "type": "continuous", "lb": 0, "ub": None})
        variables.append({"name": f"level[{t}]", "type": "continuous", "lb": 0, "ub": None})

    cons = []
    for k in K:
        for t in T:
            cons.append({"name": f"avail[{k},{t}]", "coefficients": {f"n[{k},{t}]": 1}, "sense": "<=", "rhs": avail[k]})
            cons.append({"name": f"minout[{k},{t}]", "coefficients": {f"p[{k},{t}]": 1, f"n[{k},{t}]": -pmin[k]}, "sense": ">=", "rhs": 0})
            cons.append({"name": f"maxout[{k},{t}]", "coefficients": {f"p[{k},{t}]": 1, f"n[{k},{t}]": -pmax[k]}, "sense": "<=", "rhs": 0})
    for t in T:
        c = {f"p[{k},{t}]": 1 for k in K}
        c.update({f"h[{u},{t}]": hout[u] for u in U})
        c[f"pump[{t}]"] = -1
        cons.append({"name": f"demand[{t}]", "coefficients": c, "sense": ">=", "rhs": dem[t]})
        c = {f"level[{t}]": 1, f"level[{prev[t]}]": -1, f"pump[{t}]": -hours[t] / mwh_per_m}
        c.update({f"h[{u},{t}]": hred[u] * hours[t] for u in U})
        cons.append({"name": f"reservoir[{t}]", "coefficients": c, "sense": "=", "rhs": 0})
        cons.append({"name": f"reserve[{t}]", "coefficients": {f"n[{k},{t}]": pmax[k] for k in K}, "sense": ">=",
                     "rhs": reserve * dem[t] - sum(hout.values())})
    for p in range(len(T)):
        t = T[p]
        for k in K:
            if p == 0:
                cons.append({"name": f"startup[{k},{t}]", "coefficients": {f"n[{k},{t}]": 1, f"s[{k},{t}]": -1}, "sense": "<=", "rhs": n0})
            else:
                cons.append({"name": f"startup[{k},{t}]", "coefficients": {f"n[{k},{t}]": 1, f"n[{k},{T[p - 1]}]": -1, f"s[{k},{t}]": -1}, "sense": "<=", "rhs": 0})
        for u in U:
            if p == 0:
                cons.append({"name": f"hstartup[{u},{t}]", "coefficients": {f"h[{u},{t}]": 1, f"hs[{u},{t}]": -1}, "sense": "<=", "rhs": 0})
            else:
                cons.append({"name": f"hstartup[{u},{t}]", "coefficients": {f"h[{u},{t}]": 1, f"h[{u},{T[p - 1]}]": -1, f"hs[{u},{t}]": -1}, "sense": "<=", "rhs": 0})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": cons}
