def build_model():
    quarters = read_csv("data/quarters.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    T = [r["quarter"] for r in quarters]
    price = {r["quarter"]: float(r["price"]) for r in quarters}
    istock = {r["quarter"]: float(r["initial_stock"]) for r in quarters}
    storecost = params["storage_cost"]
    storecap = params["storage_capacity"]

    stock = {t: f"stock[{t}]" for t in T}
    sell = {t: f"sell[{t}]" for t in T}
    buy = {t: f"buy[{t}]" for t in T}

    variables = [{"name": stock[t], "type": "continuous", "lb": 0, "ub": storecap} for t in T]
    variables += [{"name": sell[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables += [{"name": buy[t], "type": "continuous", "lb": 0, "ub": None} for t in T]

    obj = {}
    for t in T:
        obj[stock[t]] = storecost
        obj[buy[t]] = price[t]
        obj[sell[t]] = -price[t]

    constraints = []
    for h, t in enumerate(T):
        coef = {stock[t]: 1.0, buy[t]: -1.0, sell[t]: 1.0}
        if h > 0:
            coef[stock[T[h - 1]]] = -1.0
        constraints.append({"name": f"sb[{t}]", "coefficients": coef, "sense": "=", "rhs": istock[t]})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
