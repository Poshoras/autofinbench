# A1 · token-of-pass on step3 (real usage logs)

Token-of-pass on step3 q001-q025 (inline setting, no tools) for the 3-model set, from real codex usage logs.
token-of-pass_m = (total tokens over all items) / (number of items fully passed)   [Cost-of-Pass, Erol et al. 2025, with tokens instead of dollars]
Prices are NOT assumed: cost-of-pass_m = p_in_m*U + p_cache_m*C + p_out_m*O  per pass, with U/C/O reported below.
Assumption: output_tokens already includes reasoning_output_tokens (reported separately as a breakdown).

| model | items passed (strict) | uncached input / item | cached input / item | output / item (of which reasoning) | **tokens per pass** (uncached / cached / output) |
|---|---|---|---|---|---|
| gpt-6-astra | 25/25 | 16,307 | 13,655 | 738 (345) | 16,307 / 13,655 / 738 |
| gpt-6-luna | 19/25 | 20,995 | 8,340 | 1,020 (785) | 27,625 / 10,974 / 1,342 |
| gpt-5.6-luna | 20/25 | 20,528 | 7,060 | 1,627 (1,372) | 25,660 / 8,826 / 2,033 |

- gpt-6-luna vs gpt-6-astra, output tokens per pass: 1.82×; uncached input per pass: 1.69×. So gpt-6-luna is cheaper per correct item only if its per-token prices are below roughly these ratios of gpt-6-astra's (exact break-even depends on the price mix).
- gpt-5.6-luna vs gpt-6-astra, output tokens per pass: 2.76×; uncached input per pass: 1.57×. So gpt-5.6-luna is cheaper per correct item only if its per-token prices are below roughly these ratios of gpt-6-astra's (exact break-even depends on the price mix).

- Same prompt, three runs (gpt-6-astra, 25 items): the uncached share of input varies by a median of 14% of the prompt (max 70%), purely from cache hits. Token counts alone therefore do not determine billed cost (cf. "Token Reduction Is Not Cost Reduction").

| family | output tokens per pass: astra / 6-luna / 5.6-luna |
|---|---|
| F1 | 332 / 476 / 740 |
| F11 | 588 / 741 / 894 |
| F12 | 1,033 / 1,357 / 2,282 |
| F2 | 309 / 847 / 936 |
| F3 | 552 / 773 / 1,073 |
| F4 | 2,396 / ∞ (0 passes) / 23,414 |
| F7 | 386 / 539 / 480 |
| F7P | 361 / 960 / 1,008 |
| F8 | 485 / 720 / 688 |
