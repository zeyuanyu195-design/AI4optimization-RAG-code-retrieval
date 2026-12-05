def build_model():
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    target_revenue = params["Y"]

    c1_rows = read_csv("data/C1.csv")
    capacity = {int(r["Subcontractor_ID"]): float(r["Capacity"]) for r in c1_rows}

    c2_raw = read_csv_rows("data/C2.csv")
    c3_raw = read_csv_rows("data/C3.csv")
    c4_raw = read_csv_rows("data/C4.csv")
    subcontractors = [int(col) for col in c2_raw[0][1:]]

    tasks = []
    profit = {}
    global_usage = {}
    local_usage = {}
    for r2, r3, r4 in zip(c2_raw[1:], c3_raw[1:], c4_raw[1:]):
        i = int(r2[0])
        tasks.append(i)
        for j, v2, v3, v4 in zip(subcontractors, r2[1:], r3[1:], r4[1:]):
            profit[(i, j)] = float(v2)
            global_usage[(i, j)] = float(v3)
            local_usage[(i, j)] = float(v4)

    c5_rows = read_csv("data/C5.csv")

    x = {(i, j): f"x[{i},{j}]" for i in tasks for j in subcontractors}
    u_var = "C0001"

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in tasks for j in subcontractors]
    variables.append({"name": u_var, "type": "continuous", "lb": 0, "ub": None})

    objective = {"sense": "min", "coefficients": {u_var: 1.0}, "constant": 0}

    constraints = []
    prof_coeffs = {x[i, j]: profit[(i, j)] for i in tasks for j in subcontractors if profit[(i, j)] != 0.0}
    prof_coeffs[u_var] = 1.0
    constraints.append({"name": "R0124_ProfitDefinition", "coefficients": prof_coeffs, "sense": "=", "rhs": target_revenue})

    for i in tasks:
        constraints.append({"name": f"AssignOnce[{i}]", "coefficients": {x[i, j]: 1.0 for j in subcontractors}, "sense": "<=", "rhs": 1.0})

    for j in subcontractors:
        constraints.append({"name": f"GlobalCapacity[{j}]", "coefficients": {x[i, j]: global_usage[(i, j)] for i in tasks if global_usage[(i, j)] != 0.0}, "sense": "<=", "rhs": capacity[j]})

    for row in c5_rows:
        zone_id = int(row["Zone_ID"])
        start_task = int(row["Start_Task_ID"])
        end_task = int(row["End_Task_ID"])
        limit = float(row["Local_Resource_Limit"])
        zone_tasks = [t for t in tasks if start_task <= t <= end_task]
        if zone_tasks:
            coeffs = {x[i, j]: local_usage[(i, j)] for i in zone_tasks for j in subcontractors if local_usage[(i, j)] != 0.0}
            constraints.append({"name": f"ZoneLimit[{zone_id}]", "coefficients": coeffs, "sense": "<=", "rhs": limit})

    return {"variables": variables, "objective": objective, "constraints": constraints}
