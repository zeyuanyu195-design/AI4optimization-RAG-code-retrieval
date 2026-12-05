def build_model():
    periods = read_csv("data/periods.csv")
    p = {k: float(v) for k, v in read_csv("data/parameters.csv")[0].items()}
    T = [int(r["period"]) for r in periods]
    bal = {int(r["period"]): float(r["aircraft_balance"]) for r in periods}
    req = {int(r["period"]): float(r["min_flight_hours"]) for r in periods}

    S = {t: f"STM{t}" for t in T}
    A = {t: f"ANM{t}" for t in T}
    U = {t: f"UE{t}" for t in T}

    variables = []
    for t in T:
        if t == 1:
            variables.append({"name": S[t], "type": "continuous", "lb": 0, "ub": None})
        else:
            variables.append({"name": S[t], "type": "integer", "lb": p["min_standard_aircraft_period_2_6"], "ub": p["max_standard_aircraft_period_2_6"]})
        variables.append({"name": A[t], "type": "integer", "lb": 0, "ub": p["max_rental_aircraft"]})
        variables.append({"name": U[t], "type": "continuous", "lb": 0, "ub": None})

    obj = {}
    for t in T:
        obj[S[t]] = p["standard_aircraft_cost"]
        obj[A[t]] = p["rental_aircraft_cost"]
        obj[U[t]] = p["overtime_cost"]

    constraints = []
    for t in T:
        if t == 1:
            constraints.append({"name": f"ANZ{t}", "coefficients": {S[t]: 1.0}, "sense": "=", "rhs": bal[t]})
        else:
            constraints.append({"name": f"ANZ{t}", "coefficients": {S[t - 1]: p["aircraft_retention_rate"], A[t - 1]: 1.0, S[t]: -1.0}, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"STD{t}", "coefficients": {S[t]: p["standard_aircraft_hours"], A[t]: -p["rental_aircraft_hours"], U[t]: 1.0}, "sense": ">=", "rhs": req[t]})
        constraints.append({"name": f"UEB{t}", "coefficients": {U[t]: 1.0, S[t]: -20.0}, "sense": "<=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
