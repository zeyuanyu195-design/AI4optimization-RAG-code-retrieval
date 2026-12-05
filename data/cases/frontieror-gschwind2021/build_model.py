def build_model():
    inst = read_json("data/instance.json")
    vertices = inst["graph"]["vertices"]
    edges = inst["graph"]["edges"]
    n = len(vertices)
    v_idx = {v: i for i, v in enumerate(vertices)}
    adj = {i: {} for i in range(n)}
    for u, v in edges:
        iu, iv = v_idx[u], v_idx[v]
        adj[iu][iv] = 1
        adj[iv][iu] = 1

    settings = inst["problem_settings"]
    s = int(settings.get("parameter_s", 2))
    partitioning = settings["decomposition_type"] == "partitioning"
    conn_req = settings.get("connectivity_required", False)

    columns = []
    frontier = [([], {}, list(range(n)))]
    for _ in range(n):
        if not frontier:
            break
        next_frontier = []
        for chosen, counts, cands in frontier:
            for idx_c, v in enumerate(cands):
                misses = [u for u in chosen if u not in adj[v]]
                if len(misses) <= s - 1 and all(counts[u] < s - 1 for u in misses):
                    nc = chosen + [v]
                    ncnt = counts.copy()
                    ncnt[v] = len(misses)
                    for u in misses:
                        ncnt[u] += 1
                    ok_conn = True
                    if conn_req and len(nc) > 1:
                        cset = {u: 1 for u in nc}
                        seen = {nc[0]: 1}
                        q = [nc[0]]
                        for qi in range(len(nc)):
                            if qi < len(q):
                                cur = q[qi]
                                for w in adj[cur]:
                                    if w in cset and w not in seen:
                                        seen[w] = 1
                                        q.append(w)
                        ok_conn = len(seen) == len(nc)
                    if ok_conn:
                        columns.append(nc)
                    rem = []
                    for cand in cands[idx_c + 1:]:
                        cm = [u for u in nc if u not in adj[cand]]
                        if len(cm) <= s - 1 and all(ncnt[u] < s - 1 for u in cm):
                            rem.append(cand)
                    if rem:
                        next_frontier.append((nc, ncnt, rem))
        frontier = next_frontier

    variables = [{"name": f"lam_{j}", "type": "binary", "lb": 0, "ub": 1} for j in range(len(columns))]
    obj = {f"lam_{j}": 1.0 for j in range(len(columns))}
    memberships = {i: [] for i in range(n)}
    for j, col in enumerate(columns):
        for i in col:
            memberships[i].append(j)

    sense_str = "=" if partitioning else ">="
    constraints = [
        {
            "name": f"vtx_{i}",
            "coefficients": {f"lam_{j}": 1.0 for j in memberships[i]},
            "sense": sense_str,
            "rhs": 1.0,
        }
        for i in range(n)
    ]

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
