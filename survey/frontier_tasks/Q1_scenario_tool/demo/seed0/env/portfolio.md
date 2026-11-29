# Treasury book (summary)
USD 1.2bn of agency MBS and callable bonds funded by deposits. Prepayments speed up when rates fall and slow when rates rise.
Hedge budget for the quarter: USD 2.0m (upfront cost). Candidate hedges and their upfront cost (USD m):
- none: 0.0
- pay-fixed 5y swap 1.2bn: 2.0
- pay-fixed 10y swap 600m: 1.5
- receive-fixed 10y swap 400m: 0.8
- payer swaption 10y 600m (strike +50bp): 1.9

The ALM scenario engine: `python simulate.py "SCENARIO" "HEDGE"` -> P&L in USD m (after the hedge's upfront cost). Scenarios: +200bp parallel; -150bp parallel; bear steepener (+25bp 2y / +175bp 10y); bull flattener (-120bp 2y / -40bp 10y)
