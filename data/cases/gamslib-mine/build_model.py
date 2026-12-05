def build_model():
    lvl_rows = read_csv("data/levels.csv")
    nbr_rows = read_csv("data/neighbors.csv")
    blk_rows = read_csv("data/blocks.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    L = [r["level"] for r in lvl_rows]
    N = len(L)
    pos = {lbl: idx for idx, lbl in enumerate(L)}
    cost = {r["level"]: float(r["extraction_cost"]) for r in lvl_rows}

    K = [r["direction"] for r in nbr_rows]
    li = {r["direction"]: int(r["row_offset"]) for r in nbr_rows}
    lj = {r["direction"]: int(r["col_offset"]) for r in nbr_rows}

    conc = {(r["level"], r["row"], r["col"]): float(r["ore_concentration_pct"]) for r in blk_rows}
    val_full = params["full_metal_block_value"]

    D = [(l, i, j) for l in L for i in L for j in L if pos[l] + pos[i] + 2 <= N + 1 and pos[l] + pos[j] + 2 <= N + 1]
    C = [(l, i, j) for l in L for i in L for j in L if pos[l] + pos[i] + 2 <= N and pos[l] + pos[j] + 2 <= N]

    x = {(l, i, j): f"x[{l},{i},{j}]" for l, i, j in D}
    variables = [{"name": x[l, i, j], "type": "continuous", "lb": 0.0, "ub": 1.0} for l, i, j in D]

    obj_coeff = {x[l, i, j]: conc.get((l, i, j), 0.0) * val_full / 100.0 - cost[l] for l, i, j in D}

    constraints = []
    for k in K:
        for l, i, j in C:
            l_next = L[pos[l] + 1]
            i_nbr = L[pos[i] + li[k]]
            j_nbr = L[pos[j] + lj[k]]
            constraints.append({
                "name": f"pr[{k},{l_next},{i},{j}]",
                "coefficients": {x[l, i_nbr, j_nbr]: 1.0, x[l_next, i, j]: -1.0},
                "sense": ">=",
                "rhs": 0.0,
            })

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
