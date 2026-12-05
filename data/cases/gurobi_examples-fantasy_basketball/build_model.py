def build_model():
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    salary_cap = par["salary_cap"]

    pred = {r["Player"]: float(r["PredictedFantasyPoints"]) for r in read_csv("data/results_target_advanced.csv")}

    I = []
    pos_of = {}
    sal = {}
    pts = {}
    positions = []
    by_pos = {}
    for r in read_csv("data/target_games.csv"):
        pl = r["Player"]
        if pl in pred:
            I.append(pl)
            ps = r["Pos"]
            pos_of[pl] = ps
            sal[pl] = float(r["Salary"])
            pts[pl] = pred[pl]
            if ps not in by_pos:
                positions.append(ps)
                by_pos[ps] = []
            by_pos[ps].append(pl)

    y = {i: f"y[{i}]" for i in I}
    variables = [{"name": y[i], "type": "binary", "lb": 0, "ub": 1} for i in I]
    obj = {y[i]: pts[i] for i in I}

    cons = []
    for j in positions:
        cons.append({"name": f"pos[{j}]", "coefficients": {y[i]: 1.0 for i in by_pos[j]}, "sense": "=", "rhs": 1.0})
    cons.append({"name": "salary", "coefficients": {y[i]: sal[i] for i in I}, "sense": "<=", "rhs": salary_cap})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": cons}
