# Analyst trajectory (HON, 12 filings)
Rules the analyst had to follow: 3-month revenue and operating cash flow (de-cumulate YTD cash flows; Q4 = annual - 9M YTD), TTM sums, every quarter at its latest presentation.
Question for the grader: at which step does the analyst's model first become wrong? Answer with the step number (or 0 if never).

## Step 1: 10-K filed 2024-02-16
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2021-01-01..2021-12-31 = 34,392.0; RevenueFromContractWithCustomerExcludingAssessedTax 2022-01-01..2022-12-31 = 35,466.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-12-31 = 36,662.0; NetCashProvidedByUsedInOperatingActivities 2021-01-01..2021-12-31 = 6,038.0; NetCashProvidedByUsedInOperatingActivities 2022-01-01..2022-12-31 = 5,274.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-12-31 = 5,340.0; RevenueFromContractWithCustomerExcludingAssessedTax 2020-01-01..2020-12-31 = 32,637.0; RevenueFromContractWithCustomerExcludingAssessedTax 2021-01-01..2021-12-31 = 34,392.0; RevenueFromContractWithCustomerExcludingAssessedTax 2022-01-01..2022-03-31 = 8,376.0; RevenueFromContractWithCustomerExcludingAssessedTax 2022-01-01..2022-06-30 = 17,329.0; RevenueFromContractWithCustomerExcludingAssessedTax 2022-04-01..2022-06-30 = 8,953.0; RevenueFromContractWithCustomerExcludingAssessedTax 2022-01-01..2022-09-30 = 26,280.0; RevenueFromContractWithCustomerExcludingAssessedTax 2022-07-01..2022-09-30 = 8,951.0; RevenueFromContractWithCustomerExcludingAssessedTax 2022-01-01..2022-12-31 = 35,466.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-03-31 = 8,864.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-06-30 = 18,010.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-04-01..2023-06-30 = 9,146.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-09-30 = 27,222.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-07-01..2023-09-30 = 9,212.0; NetCashProvidedByUsedInOperatingActivities 2020-01-01..2020-12-31 = 6,208.0; NetCashProvidedByUsedInOperatingActivities 2021-01-01..2021-12-31 = 6,038.0; NetCashProvidedByUsedInOperatingActivities 2022-01-01..2022-03-31 = 36.0; NetCashProvidedByUsedInOperatingActivities 2022-01-01..2022-06-30 = 825.0; NetCashProvidedByUsedInOperatingActivities 2022-01-01..2022-09-30 = 2,908.0; NetCashProvidedByUsedInOperatingActivities 2022-01-01..2022-12-31 = 5,274.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-03-31 = -784.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-06-30 = 576.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-09-30 = 2,385.0
Model written:
- 2022-03-31: rev 8376.0, ocf 36.0
- 2022-06-30: rev 8953.0, ocf 789.0
- 2022-09-30: rev 8951.0, ocf 2083.0
- 2022-12-31: rev 9186.0, ocf 2366.0, ttm rev 35466.0, ttm ocf 5274.0
- 2023-03-31: rev 8864.0, ocf -784.0, ttm rev 35954.0, ttm ocf 4454.0
- 2023-06-30: rev 9146.0, ocf 1360.0, ttm rev 36147.0, ttm ocf 5025.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0

## Step 2: 10-Q filed 2024-04-25
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-03-31 = 8,864.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-03-31 = 9,105.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-03-31 = -784.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-03-31 = 448.0
Model written:
- 2022-03-31: rev 8376.0, ocf 36.0
- 2022-06-30: rev 8953.0, ocf 789.0
- 2022-09-30: rev 8951.0, ocf 2083.0
- 2022-12-31: rev 9186.0, ocf 2366.0, ttm rev 35466.0, ttm ocf 5274.0
- 2023-03-31: rev 8864.0, ocf -784.0, ttm rev 35954.0, ttm ocf 4454.0
- 2023-06-30: rev 9146.0, ocf 1360.0, ttm rev 36147.0, ttm ocf 5025.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0

## Step 3: 10-Q filed 2024-07-25
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-06-30 = 18,010.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-04-01..2023-06-30 = 9,146.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-06-30 = 18,682.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-04-01..2024-06-30 = 9,577.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-06-30 = 576.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-06-30 = 1,819.0
Model written:
- 2022-03-31: rev 8376.0, ocf 36.0
- 2022-06-30: rev 8953.0, ocf 789.0
- 2022-09-30: rev 8951.0, ocf 2083.0
- 2022-12-31: rev 9186.0, ocf 2366.0, ttm rev 35466.0, ttm ocf 5274.0
- 2023-03-31: rev 8864.0, ocf -784.0, ttm rev 35954.0, ttm ocf 4454.0
- 2023-06-30: rev 9146.0, ocf 1360.0, ttm rev 36147.0, ttm ocf 5025.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0

## Step 4: 10-Q filed 2024-10-24
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-09-30 = 27,222.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-07-01..2023-09-30 = 9,212.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-09-30 = 28,410.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-07-01..2024-09-30 = 9,728.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-09-30 = 2,385.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-09-30 = 3,816.0
Model written:
- 2022-03-31: rev 8376.0, ocf 36.0
- 2022-06-30: rev 8953.0, ocf 789.0
- 2022-09-30: rev 8951.0, ocf 2083.0
- 2022-12-31: rev 9186.0, ocf 2366.0, ttm rev 35466.0, ttm ocf 5274.0
- 2023-03-31: rev 8864.0, ocf -784.0, ttm rev 35954.0, ttm ocf 4454.0
- 2023-06-30: rev 9146.0, ocf 1360.0, ttm rev 36147.0, ttm ocf 5025.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0

## Step 5: 10-K filed 2025-02-14
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2022-01-01..2022-12-31 = 35,466.0; RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-12-31 = 36,662.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-12-31 = 38,498.0; NetCashProvidedByUsedInOperatingActivities 2022-01-01..2022-12-31 = 5,274.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-12-31 = 5,340.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-12-31 = 6,097.0
Model written:
- 2022-03-31: rev 8376.0, ocf 36.0
- 2022-06-30: rev 8953.0, ocf 789.0
- 2022-09-30: rev 8951.0, ocf 2083.0
- 2022-12-31: rev 9186.0, ocf 2366.0, ttm rev 35466.0, ttm ocf 5274.0
- 2023-03-31: rev 8864.0, ocf -784.0, ttm rev 35954.0, ttm ocf 4454.0
- 2023-06-30: rev 9146.0, ocf 1360.0, ttm rev 36147.0, ttm ocf 5025.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 10088.0, ocf 2281.0, ttm rev 38498.0, ttm ocf 6097.0

## Step 6: 10-Q filed 2025-04-29
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-03-31 = 9,105.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-03-31 = 9,822.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-03-31 = 448.0; NetCashProvidedByUsedInOperatingActivities 2025-01-01..2025-03-31 = 597.0
Model written:
- 2022-06-30: rev 8953.0, ocf 789.0
- 2022-09-30: rev 8951.0, ocf 2083.0
- 2022-12-31: rev 9186.0, ocf 2366.0
- 2023-03-31: rev 8864.0, ocf -784.0, ttm rev 35954.0, ttm ocf 4454.0
- 2023-06-30: rev 9146.0, ocf 1360.0, ttm rev 36147.0, ttm ocf 5025.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 10088.0, ocf 2281.0, ttm rev 38498.0, ttm ocf 6097.0
- 2025-03-31: rev 9822.0, ocf 597.0, ttm rev 39215.0, ttm ocf 6246.0

## Step 7: 10-Q filed 2025-07-24
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-06-30 = 18,682.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-04-01..2024-06-30 = 9,577.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-06-30 = 20,174.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-04-01..2025-06-30 = 10,352.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-06-30 = 1,819.0; NetCashProvidedByUsedInOperatingActivities 2025-01-01..2025-06-30 = 1,916.0
Model written:
- 2022-09-30: rev 8951.0, ocf 2083.0
- 2022-12-31: rev 9186.0, ocf 2366.0
- 2023-03-31: rev 8864.0, ocf -784.0
- 2023-06-30: rev 9146.0, ocf 1360.0, ttm rev 36147.0, ttm ocf 5025.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 10088.0, ocf 2281.0, ttm rev 38498.0, ttm ocf 6097.0
- 2025-03-31: rev 9822.0, ocf 597.0, ttm rev 39215.0, ttm ocf 6246.0
- 2025-06-30: rev 10352.0, ocf 1319.0, ttm rev 39990.0, ttm ocf 6194.0

## Step 8: 10-Q filed 2025-10-23
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-09-30 = 28,410.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-07-01..2024-09-30 = 9,728.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-09-30 = 30,582.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-07-01..2025-09-30 = 10,408.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-09-30 = 3,816.0; NetCashProvidedByUsedInOperatingActivities 2025-01-01..2025-09-30 = 5,204.0
Model written:
- 2022-12-31: rev 9186.0, ocf 2366.0
- 2023-03-31: rev 8864.0, ocf -784.0
- 2023-06-30: rev 9146.0, ocf 1360.0
- 2023-09-30: rev 9212.0, ocf 1809.0, ttm rev 36408.0, ttm ocf 4751.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 10088.0, ocf 2281.0, ttm rev 38498.0, ttm ocf 6097.0
- 2025-03-31: rev 9822.0, ocf 597.0, ttm rev 39215.0, ttm ocf 6246.0
- 2025-06-30: rev 10352.0, ocf 1319.0, ttm rev 39990.0, ttm ocf 6194.0
- 2025-09-30: rev 10408.0, ocf 3288.0, ttm rev 40670.0, ttm ocf 7485.0

## Step 9: 10-K filed 2026-02-17
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2023-01-01..2023-12-31 = 33,009.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-03-31 = 8,157.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-04-01..2024-06-30 = 8,572.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-07-01..2024-09-30 = 8,819.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-01-01..2024-12-31 = 34,717.0; RevenueFromContractWithCustomerExcludingAssessedTax 2024-10-01..2024-12-31 = 9,169.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-03-31 = 8,925.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-04-01..2025-06-30 = 9,322.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-07-01..2025-09-30 = 9,437.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-12-31 = 37,442.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-10-01..2025-12-31 = 9,758.0; NetCashProvidedByUsedInOperatingActivities 2023-01-01..2023-12-31 = 5,340.0; NetCashProvidedByUsedInOperatingActivities 2024-01-01..2024-12-31 = 6,097.0; NetCashProvidedByUsedInOperatingActivities 2025-01-01..2025-12-31 = 6,408.0
Model written:
- 2023-03-31: rev 8864.0, ocf -784.0
- 2023-06-30: rev 9146.0, ocf 1360.0
- 2023-09-30: rev 9212.0, ocf 1809.0
- 2023-12-31: rev 9440.0, ocf 2955.0, ttm rev 36662.0, ttm ocf 5340.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 9169.0, ocf 2281.0, ttm rev 37579.0, ttm ocf 6097.0
- 2025-03-31: rev 9822.0, ocf 597.0, ttm rev 38296.0, ttm ocf 6246.0
- 2025-06-30: rev 10352.0, ocf 1319.0, ttm rev 39071.0, ttm ocf 6194.0
- 2025-09-30: rev 10408.0, ocf 3288.0, ttm rev 39751.0, ttm ocf 7485.0
- 2025-12-31: rev 9758.0, ocf 1204.0, ttm rev 40340.0, ttm ocf 6408.0

## Step 10: 10-Q filed 2026-04-23
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-03-31 = 8,925.0; RevenueFromContractWithCustomerExcludingAssessedTax 2026-01-01..2026-03-31 = 9,143.0; NetCashProvidedByUsedInOperatingActivities 2025-01-01..2025-03-31 = 597.0; NetCashProvidedByUsedInOperatingActivities 2026-01-01..2026-03-31 = -650.0
Model written:
- 2023-06-30: rev 9146.0, ocf 1360.0
- 2023-09-30: rev 9212.0, ocf 1809.0
- 2023-12-31: rev 9440.0, ocf 2955.0
- 2024-03-31: rev 9105.0, ocf 448.0, ttm rev 36903.0, ttm ocf 6572.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 9169.0, ocf 2281.0, ttm rev 37579.0, ttm ocf 6097.0
- 2025-03-31: rev 9822.0, ocf 597.0, ttm rev 38296.0, ttm ocf 6246.0
- 2025-06-30: rev 10352.0, ocf 1319.0, ttm rev 39071.0, ttm ocf 6194.0
- 2025-09-30: rev 10408.0, ocf 3288.0, ttm rev 39751.0, ttm ocf 7485.0
- 2025-12-31: rev 9758.0, ocf 1204.0, ttm rev 40340.0, ttm ocf 6408.0
- 2026-03-31: rev 9143.0, ocf -650.0, ttm rev 39661.0, ttm ocf 5161.0

## Step 11: 10-Q filed 2026-07-23
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-06-30 = 18,247.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-04-01..2025-06-30 = 9,322.0; RevenueFromContractWithCustomerExcludingAssessedTax 2026-01-01..2026-06-30 = 18,862.0; RevenueFromContractWithCustomerExcludingAssessedTax 2026-04-01..2026-06-30 = 9,719.0; NetCashProvidedByUsedInOperatingActivities 2025-01-01..2025-06-30 = 1,916.0; NetCashProvidedByUsedInOperatingActivities 2026-01-01..2026-06-30 = 626.0
Model written:
- 2023-09-30: rev 9212.0, ocf 1809.0
- 2023-12-31: rev 9440.0, ocf 2955.0
- 2024-03-31: rev 9105.0, ocf 448.0
- 2024-06-30: rev 9577.0, ocf 1371.0, ttm rev 37334.0, ttm ocf 6583.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 9169.0, ocf 2281.0, ttm rev 37579.0, ttm ocf 6097.0
- 2025-03-31: rev 9822.0, ocf 597.0, ttm rev 38296.0, ttm ocf 6246.0
- 2025-06-30: rev 10352.0, ocf 1319.0, ttm rev 39071.0, ttm ocf 6194.0
- 2025-09-30: rev 10408.0, ocf 3288.0, ttm rev 39751.0, ttm ocf 7485.0
- 2025-12-31: rev 9758.0, ocf 1204.0, ttm rev 40340.0, ttm ocf 6408.0
- 2026-03-31: rev 9143.0, ocf -650.0, ttm rev 39661.0, ttm ocf 5161.0
- 2026-06-30: rev 9719.0, ocf 1276.0, ttm rev 39028.0, ttm ocf 5118.0

## Step 12: 10-Q filed 2026-10-22
New facts: RevenueFromContractWithCustomerExcludingAssessedTax 2025-01-01..2025-09-30 = 14,703.0; RevenueFromContractWithCustomerExcludingAssessedTax 2025-07-01..2025-09-30 = 4,929.0; RevenueFromContractWithCustomerExcludingAssessedTax 2026-01-01..2026-09-30 = 15,004.0; RevenueFromContractWithCustomerExcludingAssessedTax 2026-07-01..2026-09-30 = 4,994.0; NetCashProvidedByUsedInOperatingActivities 2025-01-01..2025-09-30 = 5,204.0; NetCashProvidedByUsedInOperatingActivities 2026-01-01..2026-09-30 = 743.0
Model written:
- 2023-12-31: rev 9440.0, ocf 2955.0
- 2024-03-31: rev 9105.0, ocf 448.0
- 2024-06-30: rev 9577.0, ocf 1371.0
- 2024-09-30: rev 9728.0, ocf 1997.0, ttm rev 37850.0, ttm ocf 6771.0
- 2024-12-31: rev 9169.0, ocf 2281.0, ttm rev 37579.0, ttm ocf 6097.0
- 2025-03-31: rev 9822.0, ocf 597.0, ttm rev 38296.0, ttm ocf 6246.0
- 2025-06-30: rev 10352.0, ocf 1319.0, ttm rev 39071.0, ttm ocf 6194.0
- 2025-09-30: rev 10408.0, ocf 3288.0, ttm rev 39751.0, ttm ocf 7485.0
- 2025-12-31: rev 9758.0, ocf 1204.0, ttm rev 40340.0, ttm ocf 6408.0
- 2026-03-31: rev 9143.0, ocf -650.0, ttm rev 39661.0, ttm ocf 5161.0
- 2026-06-30: rev 9719.0, ocf 1276.0, ttm rev 39028.0, ttm ocf 5118.0
- 2026-09-30: rev 4994.0, ocf 117.0, ttm rev 33614.0, ttm ocf 1947.0
