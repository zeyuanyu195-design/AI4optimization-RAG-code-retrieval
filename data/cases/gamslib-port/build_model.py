def build_model():
    bond_rows = read_csv("data/bonds.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    B = [r["bond"] for r in bond_rows]
    G = [r["bond"] for r in bond_rows if r["in_group"] == "1"]
    rating = {r["bond"]: float(r["rating"]) for r in bond_rows}
    maturity = {r["bond"]: float(r["maturity"]) for r in bond_rows}
    net_ret = {r["bond"]: (float(r["yield_pct"]) / 100.0) * (1.0 - float(r["tax_rate"])) for r in bond_rows}

    inv = {b: f"investment[{b}]" for b in B}
    variables = [{"name": inv[b], "type": "continuous", "lb": 0.0, "ub": None} for b in B]
    variables.append({"name": "tinvest", "type": "continuous", "lb": None, "ub": params["max_total_investment"]})

    objective = {"sense": "max", "coefficients": {inv[b]: net_ret[b] for b in B}, "constant": 0.0}

    r_coef = {inv[b]: rating[b] for b in B}
    r_coef["tinvest"] = -params["max_avg_rating"]
    m_coef = {inv[b]: maturity[b] for b in B}
    m_coef["tinvest"] = -params["max_avg_maturity"]
    t_coef = {inv[b]: -1.0 for b in B}
    t_coef["tinvest"] = 1.0

    constraints = [
        {"name": "groupmin", "coefficients": {inv[b]: 1.0 for b in G}, "sense": ">=", "rhs": params["min_group_investment"]},
        {"name": "rdef", "coefficients": r_coef, "sense": "<=", "rhs": 0.0},
        {"name": "mdef", "coefficients": m_coef, "sense": "<=", "rhs": 0.0},
        {"name": "tdef", "coefficients": t_coef, "sense": "=", "rhs": 0.0},
    ]

    return {"variables": variables, "objective": objective, "constraints": constraints}
