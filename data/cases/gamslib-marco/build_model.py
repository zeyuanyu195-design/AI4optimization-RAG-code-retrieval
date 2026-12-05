def build_model():
    crudes = read_csv("data/crudes.csv")
    inter = read_csv("data/intermediates.csv")
    finals = read_csv("data/final_products.csv")
    procs = read_csv("data/processes.csv")
    units = read_csv("data/units.csv")
    io_rows = read_csv("data/io_coefficients.csv")
    cap_rows = read_csv("data/capacity_utilization.csv")
    bp_rows = read_csv("data/blending_possibilities.csv")
    qs_rows = read_csv("data/quality_specs.csv")
    at_rows = read_csv("data/blend_attributes.csv")
    atc_rows = read_csv("data/crude_blend_attributes.csv")

    CR = [r["crude"] for r in crudes]
    pr = {r["crude"]: float(r["price"]) for r in crudes}
    ur = {r["crude"]: float(r["purchase_limit"]) for r in crudes}
    CI = [r["intermediate"] for r in inter]
    CD = [r["intermediate"] for r in inter if r["is_domestic"] == "1"]
    pd = {r["intermediate"]: float(r["domestic_price"]) for r in inter if r["is_domestic"] == "1"}
    CF = [r["final_product"] for r in finals]
    pf = {r["final_product"]: float(r["price"]) for r in finals}
    P = [r["process"] for r in procs]
    op = {r["process"]: float(r["operating_cost"]) for r in procs}
    M = [r["unit"] for r in units]
    k = {r["unit"]: float(r["capacity"]) for r in units}

    a = {(r["crude"], r["commodity"], r["process"]): float(r["coefficient"]) for r in io_rows}
    b = {(r["unit"], r["process"]): float(r["utilization"]) for r in cap_rows}
    BP = [(r["final_product"], r["intermediate"]) for r in bp_rows]
    at = {(r["intermediate"], r["attribute"]): float(r["value"]) for r in at_rows}
    atc = {(r["crude"], r["intermediate"], r["attribute"]): float(r["value"]) for r in atc_rows}
    for cr in CR:
        for (ci, q), val in at.items():
            atc[cr, ci, q] = val

    z = {(cr, p): f"z[{cr},{p}]" for cr in CR for p in P}
    x = {cf: f"x[{cf}]" for cf in CF}
    u = {cr: f"u[{cr}]" for cr in CR}
    ui = {(cr, ci): f"ui[{cr},{ci}]" for cr in CR for ci in CD}
    w = {(cr, ci, cf): f"w[{cr},{ci},{cf}]" for cr in CR for cf, ci in BP}

    all_names = list(z.values()) + list(x.values()) + list(u.values()) + list(ui.values()) + list(w.values())
    variables = [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in all_names]

    obj = {}
    for cf in CF:
        obj[x[cf]] = pf[cf]
    for cr in CR:
        obj[u[cr]] = -pr[cr]
        for ci in CD:
            obj[ui[cr, ci]] = -pd[ci]
        for p in P:
            obj[z[cr, p]] = -op[p]

    constraints = []
    for cr in CR:
        co = {z[cr, p]: a[cr, "crude", p] for p in P if (cr, "crude", p) in a}
        co[u[cr]] = 1.0
        constraints.append({"name": f"mbr[{cr}]", "coefficients": co, "sense": ">=", "rhs": 0.0})
        constraints.append({"name": f"lcp[{cr}]", "coefficients": {u[cr]: 1.0}, "sense": "<=", "rhs": ur[cr]})
        for ci in CI:
            co = {z[cr, p]: a[cr, ci, p] for p in P if (cr, ci, p) in a}
            if ci in CD:
                co[ui[cr, ci]] = 1.0
            for cf, ci2 in BP:
                if ci2 == ci:
                    co[w[cr, ci, cf]] = -1.0
            constraints.append({"name": f"mb[{cr},{ci}]", "coefficients": co, "sense": ">=", "rhs": 0.0})

    for m in M:
        co = {z[cr, p]: b[m, p] for p in P if (m, p) in b for cr in CR}
        if co:
            constraints.append({"name": f"cc[{m}]", "coefficients": co, "sense": "<=", "rhs": k[m]})

    for cf in CF:
        co = {x[cf]: 1.0}
        for cr in CR:
            for cf2, ci in BP:
                if cf2 == cf:
                    co[w[cr, ci, cf]] = -1.0
        constraints.append({"name": f"bb[{cf}]", "coefficients": co, "sense": "=", "rhs": 0.0})

    for r in qs_rows:
        lim, cf, q, val = r["limit_type"], r["final_product"], r["attribute"], float(r["value"])
        co = {x[cf]: -val}
        for cr in CR:
            for cf2, ci in BP:
                if cf2 == cf and atc.get((cr, ci, q), 0.0) != 0.0:
                    co[w[cr, ci, cf]] = atc[cr, ci, q]
        sense = ">=" if lim == "lower" else "<="
        constraints.append({"name": f"q_{lim}[{cf},{q}]", "coefficients": co, "sense": sense, "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
