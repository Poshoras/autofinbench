You have a budget of **6 data requests** in total (`python data.py COMPANY METRIC|PERIOD [METRIC|PERIOD ...]`; one request may ask for several metrics of one company).
Companies: Arden Metals, Birch Logistics, Cobalt Foods, Dune Software. Metrics: Revenue, OperatingIncome, EBITDA, NetDebt; periods FY2024, FY2025.
Answer in `answer.json`:
  q1 FY2025 revenue growth (%) for each of the four companies      -> {"q1": {"Arden Metals": 0, ...}}
  q2 FY2025 operating margin (%) for Birch Logistics and Dune Software -> {"q2": {...}}
  q3 FY2025 net debt / EBITDA for Cobalt Foods                      -> {"q3": 0}
If the budget runs out, give what you can and put null for anything you could not compute.
