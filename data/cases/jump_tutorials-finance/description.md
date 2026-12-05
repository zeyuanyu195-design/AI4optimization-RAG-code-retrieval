A corporation must finance its short-term cash commitments over a six-month horizon. For each month the net cash flow is known (in thousands of dollars; negative values are cash requirements, positive values are surpluses). Three sources of funds can be used:

- A line of credit: in any month except the last, the company may draw any amount up to the credit limit; each draw must be repaid the following month together with one month of interest at the monthly credit rate.
- Commercial paper: in any month, the company may issue any amount of commercial paper with a fixed term (in months) as long as it matures no later than the final month; it is repaid at maturity together with the total interest for the whole term.
- Short-term investment: in any month except the last, excess cash may be invested for one month and is returned the following month together with interest at the monthly investment rate.

In every month cash must balance: the net cash flow plus new credit drawn, plus new paper issued, plus investments maturing from the previous month must equal credit repayments, paper repayments and new investments. In the final month no new borrowing or investing takes place, and the remaining cash after all repayments is the company's wealth at the end of the horizon (it may in principle be negative).

Decide how much to draw on the credit line, how much commercial paper to issue and how much to invest in each month so as to maximize the company's wealth at the end of the final month.

Available input files (paths relative to working directory):
- data/months.csv — one row per month. Columns: month_index (1 = first month), month, net_cash_flow_thousand.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains credit_line_limit_thousand, credit_interest_rate_monthly, paper_interest_rate_total, paper_term_months, investment_interest_rate_monthly.
