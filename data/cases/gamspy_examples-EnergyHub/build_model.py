def build_model():
    hr_rows = read_csv("data/hourly_data.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    T = [r["hour"] for r in hr_rows]
    Dh = {r["hour"]: float(r["Dh"]) for r in hr_rows}
    De = {r["hour"]: float(r["De"]) for r in hr_rows}
    Dc = {r["hour"]: float(r["Dc"]) for r in hr_rows}
    lam = {r["hour"]: float(r["lamda"]) for r in hr_rows}

    cb_max = par["CBmax"]
    eta_ee, eta_ghf, eta_hc = par["eta_ee"], par["eta_ghf"], par["eta_hc"]
    c_gas = par["gas_price"]

    E = {t: f"E[{t}]" for t in T}
    G = {t: f"G[{t}]" for t in T}
    H1 = {t: f"H1[{t}]" for t in T}
    H2 = {t: f"H2[{t}]" for t in T}

    variables = [{"name": E[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables += [{"name": G[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables += [{"name": H1[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables += [{"name": H2[t], "type": "continuous", "lb": 0, "ub": cb_max} for t in T]

    obj_coeff = {}
    constraints = []
    for t in T:
        obj_coeff[E[t]] = lam[t]
        obj_coeff[G[t]] = c_gas
        constraints.append({"name": f"eq2[{t}]", "coefficients": {E[t]: eta_ee}, "sense": "=", "rhs": De[t]})
        constraints.append({"name": f"eq3[{t}]", "coefficients": {H1[t]: 1.0}, "sense": "=", "rhs": Dh[t]})
        constraints.append({"name": f"eq4[{t}]", "coefficients": {G[t]: eta_ghf, H1[t]: -1.0, H2[t]: -1.0}, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"eq5[{t}]", "coefficients": {H2[t]: eta_hc}, "sense": "=", "rhs": Dc[t]})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
