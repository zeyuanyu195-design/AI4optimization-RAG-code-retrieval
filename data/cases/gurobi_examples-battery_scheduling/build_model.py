def build_model():
    tariffs = read_csv("data/tariffs.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    dt_h = par["dt_h"]
    e_max = par["e_max_kwh"]
    p_max = par["p_max_kw"]
    eta_ch = par["eta_ch"]
    eta_dis = par["eta_dis"]
    soc0 = par["soc_initial_kwh"]
    soc_term = par["soc_terminal_kwh"]

    T = [r["period"] for r in tariffs]
    imp = {r["period"]: float(r["import_price"]) for r in tariffs}
    exp = {r["period"]: float(r["export_price"]) for r in tariffs}

    x_ch = {t: f"x_ch[{t}]" for t in T}
    x_dis = {t: f"x_dis[{t}]" for t in T}
    soc = {t: f"SoC[{t}]" for t in T}

    variables = [{"name": x_ch[t], "type": "continuous", "lb": 0.0, "ub": p_max} for t in T]
    variables += [{"name": x_dis[t], "type": "continuous", "lb": 0.0, "ub": p_max} for t in T]
    variables += [{"name": soc[t], "type": "continuous", "lb": 0.0, "ub": e_max} for t in T]

    obj = {}
    for t in T:
        obj[x_dis[t]] = exp[t] * dt_h
        obj[x_ch[t]] = -imp[t] * dt_h

    cons = []
    for k, t in enumerate(T):
        coef = {
            soc[t]: 1.0,
            x_ch[t]: -eta_ch * dt_h,
            x_dis[t]: dt_h / eta_dis,
        }
        if k == 0:
            cons.append({"name": f"soc_balance[{t}]", "coefficients": coef, "sense": "=", "rhs": soc0})
        else:
            coef[soc[T[k - 1]]] = -1.0
            cons.append({"name": f"soc_balance[{t}]", "coefficients": coef, "sense": "=", "rhs": 0.0})

    cons.append({"name": "terminal_soc", "coefficients": {soc[T[-1]]: 1.0}, "sense": ">=", "rhs": soc_term})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": cons}
