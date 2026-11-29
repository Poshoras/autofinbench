For Northfield Tools Inc., report FY2025 revenue, FY2025 revenue growth vs FY2024 (percent), FY2025 operating margin (percent) and FY2025 free cash flow (operating cash flow − capex), all in USD millions where applicable.
Data: `python facts.py CONCEPT PERIOD` (e.g. `python facts.py Revenues FY2025`); every call returns a `call_id`.
Write `answer.json`: {"values": {"NAME": {"value": number, "source_call": "call_id or null", "derived_from": ["NAME", ...] or null, "formula": "python expression over derived_from names or null"}}}.
Every number must either cite the call it came from or be derived by a formula from cited numbers.
