# scoring_survey

Supporting files for `../BENCH_SCORING_AGGREGATION_2026-12-22.md`.

- `catalog.csv`: 55 benchmarks and datasets. Columns: granularity, item aggregation, benchmark/trial aggregation, judge, what is public, size, license, training restriction, links, tier (A/B/C/D/T). Built by `make_catalog.py`. Facts checked 2026-12-21/22.
- `fetch.sh DATA_DIR [--rubrichub]`: downloads the public rubric files from Hugging Face. No benchmark data is committed here, because several sets carry canary / do-not-train flags.
- `stats.py DATA_DIR`: criteria per item, share of penalty criteria, and "missTop%" (the score an item still gets if only its highest-weight criterion is missed). Needs `pyarrow`.
- `stats_out.txt`: output of the run used in the report.
