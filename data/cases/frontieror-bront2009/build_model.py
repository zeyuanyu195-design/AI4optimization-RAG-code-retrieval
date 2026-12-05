def build_model():
    data = read_json("data/instance.json")
    prods = data["products"]
    legs = data["network"]["legs"]
    segs = data["segments"]
    n, m = len(prods), len(legs)
    T = float(data["booking_horizon"]["T"])
    lam = float(data["lambda"])

    r = [float(p["fare"]) for p in prods]
    legs_used = [[lid - 1 for lid in p["legs_used"]] for p in prods]
    cap = {leg["leg_id"] - 1: float(leg["capacity"]) for leg in legs}

    seg_data = []
    for seg in segs:
        v_map = {pid - 1: float(seg["preference_vector"][k]) for k, pid in enumerate(seg["consideration_set"])}
        seg_data.append((float(seg["lambda_l"]) / lam, float(seg["no_purchase_preference"]), v_map))

    subsets = [[]]
    for j in range(n):
        subsets = subsets + [s + [j] for s in subsets]
    nonempty = subsets[1:]

    variables = []
    obj = {}
    cap_co = {i: {} for i in range(m)}
    time_co = {}

    for idx, S in enumerate(nonempty):
        vname = f"t_{idx}"
        variables.append({"name": vname, "type": "continuous", "lb": 0.0, "ub": None})
        time_co[vname] = 1.0

        P = {}
        for j in S:
            pj = 0.0
            for p_l, v0, v_map in seg_data:
                if j in v_map:
                    denom = v0 + sum(v_map[h] for h in S if h in v_map)
                    pj += p_l * (v_map[j] / denom)
            P[j] = pj

        rev = lam * sum(r[j] * P[j] for j in S)
        if rev:
            obj[vname] = rev
        for i in range(m):
            qi = lam * sum(P[j] for j in S if i in legs_used[j])
            if qi:
                cap_co[i][vname] = qi

    constraints = [
        {"name": f"cap_{i}", "coefficients": cap_co[i], "sense": "<=", "rhs": cap[i]}
        for i in range(m)
    ]
    constraints.append({"name": "time", "coefficients": time_co, "sense": "<=", "rhs": T})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
