An airline manages seat inventory across a network of flight legs over a discrete booking horizon of `T` periods. Each flight leg has a fixed initial seat capacity. The airline sells products representing itinerary-and-fare-class combinations, each associated with a fixed unit fare and consuming one seat on every flight leg along its route.

In each booking period, at most one customer arrives with overall arrival probability `lambda`. Arriving customers belong to one of several market segments, each having arrival rate `lambda_l` (with conditional segment share `p_l = lambda_l / lambda`). Each segment considers a subset of products (which may overlap across segments), assigning positive preference weights to products in its consideration set and a strictly positive weight to the no-purchase option. When the airline displays a nonempty offer set `S` of products, a segment-`l` customer chooses product `j` in the intersection of `S` and segment `l`'s consideration set according to the multinomial logit (MNL) probability: preference weight of `j` divided by the sum of preference weights in that intersection plus segment `l`'s no-purchase weight (zero outside the intersection). Weighting across segments by `p_l` yields the aggregate purchase probability `P_j(S)` of each product `j in S`, determining both expected single-period revenue `R(S)` and expected leg seat consumption `Q_i(S)`.

Choose a nonnegative number of periods `t(S)` to offer each nonempty product subset `S` so that total offered time across all nonempty subsets does not exceed `T`, expected seat consumption across the horizon does not exceed initial seat capacity on any leg, and total expected revenue over the booking horizon is maximized.

Available input files:
- `data/instance.json`: JSON object containing:
  - `network.legs`: list of flight leg dicts with 1-based `leg_id`, `origin`, `destination`, and `capacity`.
  - `products`: list of product dicts with 1-based `product_id`, `fare`, and `legs_used` (list of 1-based `leg_id`s).
  - `segments`: list of customer segment dicts with `segment_id`, `lambda_l`, `consideration_set` (1-based `product_id`s), `preference_vector` (aligned with `consideration_set`), and `no_purchase_preference`.
  - `booking_horizon`: dict `{"T": ...}` giving total booking periods `T`.
  - `lambda`: scalar overall per-period arrival probability.
