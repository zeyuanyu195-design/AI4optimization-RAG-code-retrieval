def build_model():
    data = read_json("data/instance.json")
    b = float(data["b"])
    classes = data["classes"]

    variables, obj, cap_co, rows = [], {}, {}, []
    for cls in classes:
        i = int(cls["class_id"])
        yn = f"y[{i}]"
        variables.append({"name": yn, "type": "binary", "lb": 0, "ub": 1})
        obj[yn] = float(cls["f_i"])
        cap_co[yn] = float(cls["d_i"])
        for item in cls["items"]:
            j = int(item["item_id"])
            xn = f"x[{i},{j}]"
            variables.append({"name": xn, "type": "binary", "lb": 0, "ub": 1})
            obj[xn] = float(item["c_ij"])
            cap_co[xn] = float(item["a_ij"])
            rows.append(({xn: 1.0, yn: -1.0}, "<=", 0.0))

    constraints = [{"name": "capacity", "coefficients": cap_co, "sense": "<=", "rhs": b}]
    constraints += [{"name": f"link[{k}]", "coefficients": co, "sense": s, "rhs": rhs} for k, (co, s, rhs) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
