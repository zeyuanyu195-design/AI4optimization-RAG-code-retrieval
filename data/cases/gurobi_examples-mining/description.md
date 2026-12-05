A mining company must create a multi-year operating and closure plan for a group of mines in a single region. In each year, at most a specified maximum number of mines may actively operate (extract ore). Even if a mine does not operate in a given year, the company must keep it open and pay its annual royalty (in USD) if it intends to operate that mine in a subsequent year; once a mine is permanently closed, it cannot be reopened in any later year, and no further royalties are owed for it.

Each operating mine can extract up to its annual production capacity (in tons), whereas a non-operating mine extracts nothing. Every mine produces ore of a fixed quality grade, and blending extracted ores yields a linear tonnage-weighted combination of their grades. All ore extracted across the mines in a given year is blended together into a single product whose average grade must equal that year's required quality target.

Blended ore is sold at a fixed selling price per ton (in USD). Both sales revenues and royalty payments in year t (starting from year 1 with discount factor 1) are discounted to present value at a fixed annual discount rate r using the factor 1 / (1 + r)^(t − 1). Decide which mines remain open and which mines actively operate each year, as well as the annual extraction and blended sales tonnages, to maximize total discounted net profit (in USD) over the planning horizon.

Available input files (paths relative to working directory):
- data/mines.csv — one row per mine. Columns: mine, royalties (annual royalty in USD when open), capacity (maximum annual extraction in tons), quality (ore grade).
- data/years.csv — one row per planning year in chronological order. Columns: year, quality_target (required blended ore grade).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_mines (maximum operating mines per year), selling_price (USD per ton of blended ore), discount_rate (annual discount rate).
