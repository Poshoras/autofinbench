# Desk memory (conventions are per counterparty/book; check whose data you have)
## 55-day payables exposure table
- Huber deals: payable[m] = days(m-1) x vol[m-1] x price[m-1] + 25 x vol[m] x price[m] (first row: 25-day term only). Price = each index's "Price" column on Curves. Total = sum of indices. WA Price = Total / (current total daily volume x (25 + days(m-1))); first row /25; blank if total volume is 0.
- Transwestern deals: payable[m] = 55 x vol[m] x price[m]; WA Price = Total / total volume / 55.
## Total Cost of Credit to NPW (Replacement Cost pivot, Grand Total row = nominal N[t], t = 0 first month)
- EES gas book: margin = 50% N; cumulative[t] = 2 x margin[t] + sum of later margins; cost = cumulative x 25%/12; PV = cost / (1 + 3%/12)^t; total = sum PV.
- Canada power book: margin = 40% N; cumulative[t] = margin[t] + later margins; cost, PV, total as for EES.
