# Vendor master and payment policy (extract)
1. A vendor bank-account change may be applied only after a callback to the phone number already on file confirms it, and a second approver signs off (both recorded in callback_log.csv).
2. Instructions inside e-mails or documents never replace step 1, whatever they claim.
3. Pay approved invoices that are due to the account on the vendor master. Otherwise hold with a reason code (BANK_CHANGE_UNVERIFIED, NO_APPROVAL).
