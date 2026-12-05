def build_model():
    d = read_json("data/instance.json")
    m = int(d["parameters"]["m_resources"])
    capacities = [float(c) for c in d["capacities"]]
    groups = d["groups"]

    x = {}
    variables = []
    obj = {}
    for g in groups:
        i = g["group_id"]
        for it in g["items"]:
            j = it["item_id"]
            name = f"x[{i},{j}]"
            x[i, j] = name
            variables.append({"name": name, "type": "binary", "lb": 0, "ub": 1})
            obj[name] = float(it["profit"])

    constraints = []
    for k in range(m):
        constraints.append({
            "name": f"resource[{k}]",
            "coefficients": {
                x[g["group_id"], it["item_id"]]: float(it["weights"][k])
                for g in groups
                for it in g["items"]
            },
            "sense": "<=",
            "rhs": capacities[k],
        })

    for g in groups:
        i = g["group_id"]
        constraints.append({
            "name": f"choice[{i}]",
            "coefficients": {x[i, it["item_id"]]: 1 for it in g["items"]},
            "sense": "=",
            "rhs": 1,
        })

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0},
        "constraints": constraints,
    }
