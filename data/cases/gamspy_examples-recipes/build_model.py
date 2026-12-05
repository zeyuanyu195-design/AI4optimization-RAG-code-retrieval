def build_model():
    ings = read_csv("data/ingredients.csv")
    recs = read_csv("data/recipes.csv")
    ri_rows = read_csv("data/recipe_ingredients.csv")
    sizes = read_csv("data/package_sizes.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    B = params["budget"]
    min_rec = params["min_recipes"]
    min_ing = params["min_ingredients_per_recipe"]

    I = [r["ingredient"] for r in ings]
    R = [r["recipe_id"] for r in recs]
    S = [r["size_id"] for r in sizes]
    pr = {r["ingredient"]: float(r["price"]) for r in ings}
    pps = {r["size_id"]: float(r["price_scalar"]) for r in sizes}
    aps = {r["size_id"]: float(r["amount_scalar"]) for r in sizes}

    by_ing = {i: [] for i in I}
    deg = {r: 0.0 for r in R}
    for row in ri_rows:
        r, i, q, k = row["recipe_id"], row["ingredient"], float(row["quantity"]), float(row["contains"])
        if q != 0.0:
            by_ing[i].append((r, q))
        deg[r] += k

    z = {(s, i): f"z[{s},{i}]" for s in S for i in I}
    x = {r: f"x[{r}]" for r in R}
    lv = {i: f"l[{i}]" for i in I}
    mv = "m"

    variables = (
        [{"name": z[s, i], "type": "integer", "lb": 0, "ub": None} for s in S for i in I]
        + [{"name": x[r], "type": "binary", "lb": 0, "ub": 1} for r in R]
        + [{"name": lv[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
        + [{"name": mv, "type": "continuous", "lb": None, "ub": None}]
    )

    cost_co = {z[s, i]: pps[s] * pr[i] for s in S for i in I}
    constraints = [
        {"name": "budget", "coefficients": cost_co.copy(), "sense": "<=", "rhs": B}
    ]
    for i in I:
        co_suf = {z[s, i]: -aps[s] for s in S}
        co_wst = {lv[i]: 1.0, **{z[s, i]: -aps[s] for s in S}}
        for r, q in by_ing[i]:
            co_suf[x[r]] = q
            co_wst[x[r]] = q
        constraints.append({"name": f"ingredient_amounts[{i}]", "coefficients": co_suf, "sense": "<=", "rhs": 0.0})
        constraints.append({"name": f"waste[{i}]", "coefficients": co_wst, "sense": "=", "rhs": 0.0})

    constraints.append({"name": "tot_recipes", "coefficients": {x[r]: 1.0 for r in R}, "sense": ">=", "rhs": min_rec})
    for r in R:
        if deg[r] != min_ing:
            constraints.append({
                "name": f"contains_recipe[{r}]",
                "coefficients": {x[r]: deg[r] - min_ing},
                "sense": ">=",
                "rhs": 0.0,
            })

    co_m = {mv: 1.0, **{k: -v for k, v in cost_co.items()}}
    constraints.append({"name": "money_spent", "coefficients": co_m, "sense": "=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": {x[r]: 1.0 for r in R}, "constant": 0},
        "constraints": constraints,
    }
