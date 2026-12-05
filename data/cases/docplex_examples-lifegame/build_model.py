def build_model():
    par = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    nb = [(int(r["dx"]), int(r["dy"])) for r in read_csv("data/neighbors.csv")]

    n = par["board_size"]
    amin, amax = par["min_live_neighbors_alive"], par["max_live_neighbors_alive"]
    birth, bedge, mnb = par["birth_neighbors"], par["max_boundary_triple_alive"], len(nb)

    G = list(range(n + 2))
    I = list(range(1, n + 1))
    n2 = (n + 1) // 2
    H1, H2 = list(range(1, n2 + 1)), list(range(n2 + 1, n))

    x = {(i, j): f"x[{i},{j}]" for i in G for j in G}
    y = {(i, j): f"y[{i},{j}]" for i in I for j in I}
    V = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in G for j in G]
    V += [{"name": y[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]

    obj = {x[i, j]: 1 for i in G for j in G}
    rows = []
    for i in G:
        for j in G:
            if i == 0 or i == n + 1 or j == 0 or j == n + 1:
                rows.append(({x[i, j]: 1}, "=", 0))

    for i in I:
        for j in I:
            s_neg = {x[i + dx, j + dy]: -1 for dx, dy in nb}
            s_neg[x[i, j]] = amin
            rows.append((s_neg, "<=", 0))

            s_pos = {x[i + dx, j + dy]: 1 for dx, dy in nb}
            s_pos[x[i, j]] = mnb - amax
            rows.append((s_pos, "<=", mnb))

            ub_br = {x[i + dx, j + dy]: 1 for dx, dy in nb}
            ub_br[x[i, j]] = -(amax - birth + 1)
            ub_br[y[i, j]] = -(mnb - birth + 1)
            rows.append((ub_br, "<=", birth - 1))

            lb_br = {x[i + dx, j + dy]: 1 for dx, dy in nb}
            lb_br[y[i, j]] = -(birth + 1)
            rows.append((lb_br, ">=", 0))

    for k in range(n):
        for d in (1, n):
            rows.append(({x[k, d]: 1, x[k + 1, d]: 1, x[k + 2, d]: 1}, "<=", bedge))
            rows.append(({x[d, k]: 1, x[d, k + 1]: 1, x[d, k + 2]: 1}, "<=", bedge))

    sym_r = {x[i, j]: 1 for i in H1 for j in I}
    sym_r.update({x[i, j]: -1 for i in H2 for j in I})
    rows.append((sym_r, ">=", 0))

    sym_c = {x[i, j]: 1 for i in I for j in H1}
    sym_c.update({x[i, j]: -1 for i in I for j in H2})
    rows.append((sym_c, ">=", 0))

    constraints = [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)]
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": constraints}
