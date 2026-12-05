def build_model():
    bat_rows = read_csv("data/batteries.csv")
    sol_rows = read_csv("data/pred_solar_values.csv")
    sch_rows = read_csv("data/schedule_demand.csv")
    bld_rows = read_csv("data/building_demand.csv")
    prc_rows = read_csv("data/expected_price.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    p_max = par["max_flow"]
    ndig = int(par["solar_round_decimals"])

    B = [r["battery"] for r in bat_rows]
    cap = {r["battery"]: float(r["capacity"]) for r in bat_rows}
    eta = {r["battery"]: float(r["p_loss"]) for r in bat_rows}
    init = {r["battery"]: float(r["initial"]) for r in bat_rows}

    T = list(range(len(sol_rows)))
    solar = [round(float(r["yhat"]), ndig) for r in sol_rows]
    dem = [float(sch_rows[t]["sched_demand"]) + float(bld_rows[t]["build_demand"]) for t in T]
    price = [float(r["price"]) for r in prc_rows]

    fin = {(b, t): f"flow_in[{b},{t}]" for b in B for t in T}
    fout = {(b, t): f"flow_out[{b},{t}]" for b in B for t in T}
    st = {(b, t): f"state[{b},{t}]" for b in B for t in T}
    zw = {(b, t): f"zwitch[{b},{t}]" for b in B for t in T}
    grid = {t: f"grid[{t}]" for t in T}
    gen = {t: f"gen[{t}]" for t in T}

    V = [{"name": fin[b, t], "type": "continuous", "lb": 0.0, "ub": None} for b in B for t in T]
    V += [{"name": fout[b, t], "type": "continuous", "lb": 0.0, "ub": None} for b in B for t in T]
    V += [{"name": grid[t], "type": "continuous", "lb": 0.0, "ub": None} for t in T]
    V += [{"name": st[b, t], "type": "continuous", "lb": 0.0, "ub": cap[b]} for b in B for t in T]
    V += [{"name": gen[t], "type": "continuous", "lb": 0.0, "ub": None} for t in T]
    V += [{"name": zw[b, t], "type": "binary", "lb": 0, "ub": 1} for b in B for t in T]

    obj = {grid[t]: price[t] for t in T}

    cons = []
    for t in T:
        pb = {gen[t]: 1.0, grid[t]: 1.0}
        sa = {gen[t]: 1.0}
        for b in B:
            pb[fout[b, t]] = 1.0
            pb[fin[b, t]] = -eta[b]
            sa[fin[b, t]] = 1.0
            cons.append({"name": f"to_charge[{b},{t}]", "coefficients": {fin[b, t]: 1.0, zw[b, t]: -p_max}, "sense": "<=", "rhs": 0.0})
            cons.append({"name": f"or_not_to_charge[{b},{t}]", "coefficients": {fout[b, t]: 1.0, zw[b, t]: p_max}, "sense": "<=", "rhs": p_max})
        cons.append({"name": f"power_balance[{t}]", "coefficients": pb, "sense": "=", "rhs": dem[t]})
        cons.append({"name": f"solar_avail[{t}]", "coefficients": sa, "sense": "<=", "rhs": solar[t]})

    for b in B:
        cons.append({
            "name": f"initial_state[{b}]",
            "coefficients": {st[b, 0]: 1.0, fin[b, 0]: -eta[b], fout[b, 0]: 1.0},
            "sense": "=",
            "rhs": init[b],
        })
        for t in T[1:]:
            cons.append({
                "name": f"subsequent_states[{b},{t}]",
                "coefficients": {st[b, t]: 1.0, st[b, t - 1]: -1.0, fin[b, t]: -eta[b], fout[b, t]: 1.0},
                "sense": "=",
                "rhs": 0.0,
            })

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": cons}
