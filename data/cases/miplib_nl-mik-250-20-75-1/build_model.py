def build_model():
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    st_rows = read_csv("data/stations.csv")
    pr_rows = read_csv("data/products.csv")
    gs_rows = read_csv("data/global_systems.csv")
    pc_rows = read_csv("data/production_consumption.csv")

    I = [int(float(r["id"])) for r in st_rows]
    J = [int(float(r["id"])) for r in pr_rows]
    L = [int(float(r["id"])) for r in gs_rows]

    lv = {int(float(r["id"])): float(r["lab_value"]) for r in st_rows}
    ll = {int(float(r["id"])): float(r["lab_load"]) for r in st_rows}
    bc = {int(float(r["id"])): float(r["base_capacity"]) for r in st_rows}
    uv = {int(float(r["id"])): float(r["unit_value"]) for r in pr_rows}
    mb = {int(float(r["id"])): float(r["max_batches"]) for r in pr_rows}
    gc = {int(float(r["id"])): float(r["cost"]) for r in gs_rows}
    ml = {int(float(r["id"])): float(r["max_level"]) for r in gs_rows}

    load = {(int(float(r["station_id"])), int(float(r["product_id"]))): float(r["load"]) for r in pc_rows}
    gen_cap, gen_cost, max_gen = par["generator_capacity"], par["generator_cost"], par["max_generators"]

    x = {i: f"x_{i}" for i in I}
    y = {j: f"y_{j}" for j in J}
    z = {l: f"z_{l}" for l in L}
    g = {i: f"g_{i}" for i in I}

    variables = (
        [{"name": x[i], "type": "binary", "lb": 0, "ub": 1} for i in I]
        + [{"name": y[j], "type": "integer", "lb": 0, "ub": mb[j]} for j in J]
        + [{"name": z[l], "type": "continuous", "lb": 0, "ub": ml[l]} for l in L]
        + [{"name": g[i], "type": "integer", "lb": 0, "ub": max_gen} for i in I]
    )

    obj = {**{x[i]: lv[i] for i in I}, **{y[j]: uv[j] for j in J}, **{z[l]: -gc[l] for l in L}, **{g[i]: -gen_cost for i in I}}

    constraints = []
    for i in I:
        co = {x[i]: ll[i], g[i]: -gen_cap, **{z[l]: -1.0 for l in L}}
        for j in J:
            v = load.get((i, j), 0.0)
            if v != 0.0:
                co[y[j]] = v
        constraints.append({"name": f"Cap_{i}", "coefficients": co, "sense": "<=", "rhs": bc[i]})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
