def build_model():
    pr = {k: v for k, v in read_csv_rows("data/parameters.csv")[1:]}
    (n_act, q_end, s_end, n_chk, cpl, s1, lv1, lvs, lvl, dbs, dbsh, ap1, aps, apl, rp0, rps, n_tb, tb1, tbsz, tbst, cb0, cbc, cbsz, cbst, cbps, dt0, dt1) = [
        int(pr[k]) for k in (
            "N_ACTIONS", "QUANTITY_ACTION_END", "SHARE_ACTION_END", "N_PATH_CHECKPOINTS", "CHECKPOINTS_PER_LANE",
            "CHECKPOINT_SINGLETON_FIRST_ACTION_ID", "CHECKPOINT_LEAVE_WINDOW_FIRST_ACTION_ID", "CHECKPOINT_LEAVE_WINDOW_STEP",
            "CHECKPOINT_LEAVE_WINDOW_LENGTH", "DISABLED_BLOCK_SIZE", "DISABLED_BLOCK_SHIFT_PER_LANE",
            "CHECKPOINT_ENTER_AP_FIRST_ACTION_ID", "CHECKPOINT_ENTER_AP_STEP", "CHECKPOINT_ENTER_AP_LENGTH",
            "CHECKPOINT_ENTER_REPLACEMENT_BASE_ACTION_ID", "CHECKPOINT_ENTER_REPLACEMENT_STEP",
            "N_TIME_BLOCKS", "TIME_BLOCK_FIRST_ACTION_ID", "TIME_BLOCK_SIZE", "TIME_BLOCK_STEP",
            "TIME_WINDOW_COARSE_BASE_ACTION_ID", "TIME_WINDOW_COARSE_BLOCK_COUNT", "TIME_WINDOW_COARSE_BLOCK_SIZE",
            "TIME_WINDOW_COARSE_BLOCK_STRIDE", "TIME_WINDOW_COARSE_PLUS_STRIDE",
            "DISABLED_TAIL_START_ACTION_ID", "DISABLED_TAIL_END_ACTION_ID"
        )
    ]
    uw, cw, tw_rhs = [float(pr[k]) for k in ("UNIT_WEIGHT", "COARSE_WEIGHT", "TIME_WINDOW_RHS")]
    x = {i: f"x_{i}" for i in range(1, n_act + 1)}
    V = [{"name": x[i], "type": "continuous" if i <= s_end else "binary", "lb": 0, "ub": None if i <= q_end else 1} for i in range(1, n_act + 1)]
    obj = {x[int(i)]: float(w) for i, w in read_csv_rows("data/objective_terms.csv")[1:]}

    rows = []
    for fn in ("coverage_package_options", "configuration_package_options"):
        g = {}
        for k, i in read_csv_rows(f"data/{fn}.csv")[1:]:
            k_id = int(k)
            if k_id not in g:
                g[k_id] = []
            g[k_id].append(int(i))
        for k_id in sorted(g):
            co = {}
            for i in g[k_id]:
                co[x[i]] = co.get(x[i], 0) + 1
            rows.append((co, "=", 1))

    dis = set(range(dt0, dt1 + 1))
    for ci in range(n_chk):
        ln, of = ci // cpl, ci % cpl
        ls = lv1 + ci * lvs
        db = set(range(ls + ln * dbsh, ls + ln * dbsh + dbs))
        dis.update(db)
        co = {x[i]: 1 for i in range(ls, ls + lvl) if i not in db}
        ap = [ap1 + ci + aps * t for t in range(apl)]
        if ln:
            dr = set(ap[dbs * (ln - 1) : dbs * ln])
            ap = [i for i in ap if i not in dr] + [rp0 + dbs * (ln - 1) + of + rps * j for j in range(dbs)]
        for i in [s1 + ci] + ap:
            co[x[i]] = co.get(x[i], 0) - 1
        rows.append((co, "=", 0))

    for pb in range(n_tb):
        p0 = tb1 + pb * tbst
        for mb in range(n_tb):
            if pb != mb:
                m0, b0 = tb1 + mb * tbst, cb0 + mb * tbsz + pb * cbps
                co = {x[i]: uw for i in range(p0, p0 + tbsz)}
                for i in range(m0, m0 + tbsz):
                    co[x[i]] = co.get(x[i], 0) - uw
                for r in range(cbc):
                    for k in range(cbsz):
                        i = b0 + r * cbst + k
                        co[x[i]] = co.get(x[i], 0) + cw
                rows.append((co, "<=", tw_rhs))

    for i in sorted(dis):
        rows.append(({x[i]: 1}, "=", 0))

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)]}
