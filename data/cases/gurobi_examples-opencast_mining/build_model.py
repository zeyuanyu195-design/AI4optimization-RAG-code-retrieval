def build_model():
    block_rows = read_csv("data/blocks.csv")
    arc_rows = read_csv("data/arcs.csv")

    B = [r["block"] for r in block_rows]
    profit = {r["block"]: float(r["profit"]) for r in block_rows}
    arcs = [(r["block"], r["above_block"]) for r in arc_rows]

    variables = [{"name": f"extract[{b}]", "type": "continuous", "lb": 0, "ub": 1} for b in B]
    objective = {
        "sense": "max",
        "coefficients": {f"extract[{b}]": profit[b] for b in B},
        "constant": 0,
    }
    constraints = [
        {
            "name": f"precedence[{b},{b2}]",
            "coefficients": {f"extract[{b}]": 1, f"extract[{b2}]": -1},
            "sense": "<=",
            "rhs": 0,
        }
        for b, b2 in arcs
    ]

    return {"variables": variables, "objective": objective, "constraints": constraints}
