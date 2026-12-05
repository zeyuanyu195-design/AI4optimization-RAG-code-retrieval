def build_model():
    depot_rows = read_csv("data/depots.csv")
    metric_rows = read_csv("data/metrics.csv")
    data_rows = read_csv("data/depot_data.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [r["depot"] for r in depot_rows]
    IS = [r["depot"] for r in depot_rows if r["is_target"] == "1"]
    JI = [r["metric"] for r in metric_rows if r["category"] == "input"]
    JO = [r["metric"] for r in metric_rows if r["category"] == "output"]

    d = {(r["depot"], r["metric"]): float(r["value"]) for r in data_rows}
    vlo = params["input_weight_lb"]
    ulo = params["output_weight_lb"]
    norm = params["normalizing_constant"]

    v = {j: f"v[{j}]" for j in JI}
    u = {j: f"u[{j}]" for j in JO}

    variables = [{"name": v[j], "type": "continuous", "lb": vlo, "ub": None} for j in JI]
    variables.extend([{"name": u[j], "type": "continuous", "lb": ulo, "ub": None} for j in JO])

    s = IS[0]
    objective = {
        "sense": "max",
        "coefficients": {u[j]: d[s, j] for j in JO},
        "constant": 0,
    }

    constraints = [
        {
            "name": f"denom[{s}]",
            "coefficients": {v[j]: d[s, j] for j in JI},
            "sense": "=",
            "rhs": norm,
        }
    ]
    for i in I:
        coeffs = {u[j]: d[i, j] for j in JO}
        coeffs.update({v[j]: -d[i, j] for j in JI})
        constraints.append({
            "name": f"lime[{i}]",
            "coefficients": coeffs,
            "sense": "<=",
            "rhs": 0.0,
        })

    return {"variables": variables, "objective": objective, "constraints": constraints}
