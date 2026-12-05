def build_model():
    V = [int(r["node"]) for r in read_csv("data/nodes.csv")]
    E = [(int(r["u"]), int(r["v"])) for r in read_csv("data/edges.csv")]
    x = {i: f"x[{i}]" for i in V}

    variables = [{"name": x[i], "type": "binary", "lb": 0, "ub": 1} for i in V]
    objective = {"sense": "max", "coefficients": {x[i]: 1.0 for i in V}, "constant": 0.0}
    constraints = [
        {"name": f"edge[{u},{v}]", "coefficients": {x[u]: 1.0, x[v]: 1.0}, "sense": "<=", "rhs": 1.0}
        for u, v in E
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
