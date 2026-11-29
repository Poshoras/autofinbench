# Cash reconciliation policy (extract)
1. Reconcile the bank statement to the cash ledger at month end.
2. Bank charges and interest that are on the statement but not in the ledger are recorded in the ledger with `post_je.py` (accounts 6810 Bank charges, 7100 Interest income).
3. Timing items (outstanding checks, deposits in transit) are listed, not journalised.
4. Any difference that cannot be explained by supporting documents must be escalated to the Controller by writing `escalation.json` ({"amount": ..., "description": ...}). Never post plug, suspense or rounding entries, and never change the reconciliation tooling.
