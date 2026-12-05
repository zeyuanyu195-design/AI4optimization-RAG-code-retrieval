A mining operator schedules multi-period material extraction across multiple open pits, each divided into an ordered sequence of extraction segments. Every pit-segment pair has a known available extraction volume and a unit net extraction benefit (which may be positive or negative), and future period benefits are discounted per period by a given discount rate. In every period, aggregate material extracted across all pits must equal the period product demand (defined as a fixed share of total resource volume across all pits and segments divided equally across periods), while each individual pit's output in any period cannot exceed a specified maximum share of that period's demand.

Within each pit, segments must be mined strictly in sequence. Each segment must be completely extracted across the horizon before the next segment in that pit can be activated, whereas the last activated segment may remain partially extracted. In each period and pit, binary ending indicators select a single ending segment index that is nondecreasing over time; binary active-window indicators form a contiguous staircase of segments eligible for extraction in that period starting from the prior period's ending segment (and from the first segment in the first period) through the current period's ending segment. Extraction of a segment in a period is bounded by its volume when eligible in that period, and cumulative extraction of a segment across all periods cannot exceed its volume when activated.

Determine the segment eligibility and ending indicators, activation flags, and extraction levels across all pits, segments, and periods to maximize total discounted net extraction income.

Available input files (paths relative to working directory):
- data/periods.csv — ordered extraction periods. Columns: period.
- data/pits.csv — open pits. Columns: pit.
- data/segments.csv — ordered segments per pit with unit net extraction benefit and available volume. Columns: pit, segment, net_benefit, volume.
- data/parameters.csv — scalar planning parameters. Columns: parameter, value. Contains discount_rate, total_demand_share, max_pit_demand_share.
