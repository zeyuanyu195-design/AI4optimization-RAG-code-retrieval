A retail bank is designing a targeted marketing campaign to promote financial products to prospective customers through multiple outreach channels under a limited campaign budget. Prior customer response scoring provides, for each customer, two candidate products (`product_1` and `product_2`) together with their predicted response confidence levels (`confidence_1` and `confidence_2`); offering a product that does not appear in a customer's scored pair yields zero expected revenue.

Each financial product has an expected unit value when accepted and a maximum offer share specifying the largest fraction of total campaign offers that may be devoted to that product. Each communication channel incurs a fixed outreach cost per offer and carries a channel effectiveness factor that scales the customer's response confidence. Offering product p to customer o via channel c generates expected revenue equal to the product's value multiplied by the channel's effectiveness factor and the customer's confidence score for product p.

Determine which product-and-channel offers to send to which customers, along with the total number of offers, per-product outreach spending, and overall campaign spending, so as to maximize total expected revenue subject to the following rules:
- Each customer may receive at most one offer across all products and channels.
- The total number of offers equals the sum of all selected customer–product–channel offers, and for every product, the number of offers made for that product cannot exceed its maximum offer share multiplied by the total number of offers.
- Each product's spending equals the total outreach cost of offers made for that product, overall campaign spending equals the sum of product spendings, and overall campaign spending cannot exceed the available budget.

Available input files (paths relative to working directory):
- data/customers.csv — one row per prospective customer. Columns: customer_id, name, product_1, confidence_1, product_2, confidence_2.
- data/products.csv — one row per financial product. Columns: product, value, max_offer_share.
- data/channels.csv — one row per outreach channel. Columns: channel, cost, factor.
- data/parameters.csv — scalar campaign parameters. Columns: parameter, value. Contains available_budget.
