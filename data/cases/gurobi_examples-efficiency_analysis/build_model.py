def build_model():
    garages = read_csv("data/garages.csv")
    metrics = read_csv("data/metrics.csv")
    obs = read_csv("data/garage_data.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    H = [r["garage"] for r in garages]
    target = [r["garage"] for r in garages if r["is_target"] == "1"][0]
    I = [r["metric"] for r in metrics if r["category"] == "input"]
    R = [r["metric"] for r in metrics if r["category"] == "output"]
    val = {(r["garage"], r["metric"]): float(r["value"]) for r in obs}

    u = {r: f"u[{r}]" for r in R}
    v = {i: f"v[{i}]" for i in I}
    variables = [{"name": u[r], "type": "continuous", "lb": 0, "ub": None} for r in R]
    variables += [{"name": v[i], "type": "continuous", "lb": 0, "ub": None} for i in I]

    objective = {"sense": "max", "coefficients": {u[r]: val[target, r] for r in R}, "constant": 0}
    constraints = []
    for h in H:
        co = {u[r]: val[h, r] for r in R}
        co.update({v[i]: -val[h, i] for i in I})
        constraints.append({"name": f"ratio[{h}]", "coefficients": co, "sense": "<=", "rhs": 0})
    constraints.append({
        "name": f"norm[{target}]",
        "coefficients": {v[i]: val[target, i] for i in I},
        "sense": "=",
        "rhs": par["normalizing_constant"],
    })
    return {"variables": variables, "objective": objective, "constraints": constraints}
