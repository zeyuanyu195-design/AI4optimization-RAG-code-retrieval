A consumer electronics company is selecting a portfolio of candidate products to launch next year subject to a total development budget. Launching a candidate product requires a product-specific development cost and earns a standalone baseline profit (both measured in millions of dollars).

In addition to standalone profits, certain ordered pairs of products interact whenever both products in the pair are launched together: complementary product pairs generate positive extra profit through cross-selling synergies, whereas substitute product pairs incur negative synergy due to sales cannibalization. Because pairwise interactions can be either positive or negative, an auxiliary binary co-launch indicator for every ordered pair of products must equal one if and only if both products in the pair are launched.

Determine which candidate products to launch so that total development spending does not exceed the available budget and total portfolio profit—the sum of standalone profits of launched products plus pairwise synergy adjustments of co-launched pairs—is maximized.

Available input files:
- data/products.csv — candidate products with development cost and standalone profit (millions of dollars). Columns: product, cost, profit.
- data/synergies.csv — nonzero pairwise profit interactions (millions of dollars) when both products are launched. Columns: product_i, product_j, synergy.
- data/parameters.csv — scalar budget parameter (millions of dollars). Columns: parameter, value (budget).
