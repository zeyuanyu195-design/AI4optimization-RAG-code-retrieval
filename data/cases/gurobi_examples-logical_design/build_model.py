def build_model():
    gate_rows = read_csv("data/gates.csv")
    arc_rows = read_csv("data/gate_arcs.csv")
    tt_rows = read_csv("data/truth_table.csv")

    G = [r["gate"] for r in gate_rows]
    is_out = {r["gate"]: int(r["is_output_gate"]) for r in gate_rows}
    E = [(r["child_gate"], r["parent_gate"]) for r in arc_rows]
    children = {i: [] for i in G}
    for c, p in E:
        children[p].append(c)

    R = [r["row"] for r in tt_rows]
    val_a = {r["row"]: int(r["value_a"]) for r in tt_rows}
    val_b = {r["row"]: int(r["value_b"]) for r in tt_rows}
    target = {r["row"]: int(r["target_output"]) for r in tt_rows}

    variables = []
    for i in G:
        variables.append({"name": f"NOR[{i}]", "type": "binary", "lb": 0, "ub": 1})
        variables.append({"name": f"inputA[{i}]", "type": "binary", "lb": 0, "ub": 1})
        variables.append({"name": f"inputB[{i}]", "type": "binary", "lb": 0, "ub": 1})
        for r in R:
            variables.append({"name": f"output[{i},{r}]", "type": "binary", "lb": 0, "ub": 1})

    objective = {"sense": "min", "coefficients": {f"NOR[{i}]": 1 for i in G}, "constant": 0}

    constraints = []
    for i in G:
        if is_out[i] == 1:
            constraints.append({"name": f"root_active[{i}]", "coefficients": {f"NOR[{i}]": 1}, "sense": ">=", "rhs": 1})
            for r in R:
                constraints.append({"name": f"target_out[{i},{r}]", "coefficients": {f"output[{i},{r}]": 1}, "sense": "=", "rhs": target[r]})
        constraints.append({"name": f"extA[{i}]", "coefficients": {f"NOR[{i}]": 1, f"inputA[{i}]": -1}, "sense": ">=", "rhs": 0})
        constraints.append({"name": f"extB[{i}]", "coefficients": {f"NOR[{i}]": 1, f"inputB[{i}]": -1}, "sense": ">=", "rhs": 0})
        if len(children[i]) > 0:
            fan = {f"NOR[{c}]": 1 for c in children[i]}
            fan[f"inputA[{i}]"] = 1
            fan[f"inputB[{i}]"] = 1
            constraints.append({"name": f"fanin[{i}]", "coefficients": fan, "sense": "<=", "rhs": 2})

    for c, p in E:
        for r in R:
            constraints.append({"name": f"child_nor[{c},{p},{r}]", "coefficients": {f"output[{c},{r}]": 1, f"output[{p},{r}]": 1}, "sense": "<=", "rhs": 1})

    for i in G:
        for r in R:
            ca = {f"output[{i},{r}]": 1}
            if val_a[r] != 0:
                ca[f"inputA[{i}]"] = val_a[r]
            constraints.append({"name": f"sigA[{i},{r}]", "coefficients": ca, "sense": "<=", "rhs": 1})

            cb = {f"output[{i},{r}]": 1}
            if val_b[r] != 0:
                cb[f"inputB[{i}]"] = val_b[r]
            constraints.append({"name": f"sigB[{i},{r}]", "coefficients": cb, "sense": "<=", "rhs": 1})

            cf = {f"output[{i},{r}]": 1, f"NOR[{i}]": -1}
            if val_a[r] != 0:
                cf[f"inputA[{i}]"] = val_a[r]
            if val_b[r] != 0:
                cf[f"inputB[{i}]"] = val_b[r]
            for c in children[i]:
                cf[f"output[{c},{r}]"] = 1
            constraints.append({"name": f"nor_low[{i},{r}]", "coefficients": cf, "sense": ">=", "rhs": 0})

            constraints.append({"name": f"active_out[{i},{r}]", "coefficients": {f"NOR[{i}]": 1, f"output[{i},{r}]": -1}, "sense": ">=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
