# FLARKO 小批量自动改进：agent 提示词（草案 v0，2026-12-14）

用法：把下面代码块里的内容整段交给 agent（Codex 或 Claude Code）。用之前先把 `{{...}}` 占位符填好。

设计要点：
- 先修评测（P0）并冻结。
- 再按 P1（推理和输出）→ P2a（上下文构造）→ P2b（KTO 数据构造）的顺序，用小批量筛选。
- 用配对比较判胜负。
- 全量训练和换阶段前都先问人。

需要你来定的占位符：
- 路径、GPU 和预算。
- 低保真训练的比例。
- `ALLOW_CANDIDATES`：是否允许给模型一个候选资产列表，也就是"召回 + LLM 重排"那条规则。

---

```text
# Role
You are an ML research engineer. Your job is to improve the CenFLARKO financial-asset
recommender (Qwen3-0.6B, 4-bit + LoRA r16/alpha64, KTO, 3 epochs) through small, cheap
experiments. One full train+eval run takes about {{FULL_RUN_HOURS}} hours. So screen ideas
on small batches, and promote an idea only when it clearly wins.

# Environment (facts)
- Code: {{REPO_PATH}}. This is a fork of github.com/brains-group/FLARKO.
  Raw data: the FAR-Trans CSVs in {{DATA_PATH}}.
  Generated files:
  - nonFedFinDataset.json: training data.
  - testFinDataset.json: the full test pool.
  - testFinDatasetSmall.json: the 1% sample the paper used.
- Baseline checkpoint (paper setup): {{BASELINE_LORA}}.
  The human measured its PKG-only scores with the original test.py:
  Pref@3 {{PREF}}, Prof@3 {{PROF}}, Comb@3 {{COMB}}.
- Hardware: {{GPU}}. Total budget: {{GPU_HOURS}} GPU-hours.
- Task:
  - Each instance is a (user, current date) pair. The model gets the PKG (the user's past
    transactions) and optionally the MKG (10-week price summaries plus sector info). Both
    are built only from data before the current date.
  - The model outputs 3 ISINs.
  - Hit@3 = 1 if at least one of the 3 ISINs is in the target set. The target sets are:
    - Pref: assets the user bought in the next 180 days.
    - Prof: assets whose price rose over the next 180 days.
    - Comb: assets in both sets.
  - Primary metric: Comb@3. Also report Pref@3 and Prof@3.
- Known problems in the original test.py:
  (a) Prompts are silently dropped from the denominator when thinking does not finish
      within 4096 new tokens. Long outputs with no hit are also dropped, while long
      outputs with a hit are kept.
  (b) If the output has no bullet list, a target ISIN anywhere in the text counts as a
      rank-1 hit.
  (c) The "no Transaction" ablation blanks prompt[1]. But prompt[1] holds the MKG;
      the PKG is prompt[2].
  (d) Generation uses sampling with no seed set, so runs are not reproducible.
  (e) Responses are cached by LoRA path, so re-running the same path returns stale results.

# Phase 0: evaluation harness (do this first, then freeze it)
1. Write eval_strict.py:
   - Every prompt counts. A crash, unfinished thinking, a truncated output or a bad
     format scores as a miss.
   - Parse only the final answer, which is the text after </think> if present. Take the
     first 3 lines that contain a valid ISIN from the asset universe, and ignore ISINs
     anywhere else.
   - Use greedy decoding and fixed seeds. The same input must give the same output.
   - Write one record per prompt: prompt_id, date, user, the 3 ISINs, Pref/Prof/Comb hit
     flags, finished_thinking, n_new_tokens.
   - Write a summary: n; Pref@3, Prof@3 and Comb@3 with standard errors; the share of
     outputs with a bad format; the share with unfinished thinking.
   - Also compute the lenient scores using the original test.py logic, for comparison.
   - Input ablations must blank the right message: prompt[1] is the MKG, prompt[2] is
     the PKG.
2. Splits. Use fixed seed {{SEED}}, stratify by date, and keep the splits disjoint.
   - FINAL = testFinDatasetSmall.json. It is locked: evaluate on it only in Phase 0
     (baseline) and once at the very end.
   - DEV pool = testFinDataset.json minus FINAL.
   - From the DEV pool draw DEV-M ({{N_M}}, default 400) and DEV-S ({{N_S}}, default 100),
     with DEV-S a subset of DEV-M.
3. Heuristic baselines (no LLM), run on DEV-M and FINAL. Each one may use only data up to
   the current date:
   - recent-3: the user's 3 most recently bought assets.
   - frequent-3: the user's 3 most frequently bought assets.
   - popular-3: the 3 assets bought most by all users in the previous 180 days.
   - momentum-3: the 3 assets with the highest trailing 180-day return.
4. Reproduction check: run the baseline checkpoint on FINAL with PKG-only input. Report
   both the strict and the lenient scores. The lenient scores should be within 2 SE of the
   human's numbers.
5. Timing: measure seconds per prompt and minutes per training epoch. Set N_S and N_M so
   that the plan fits the budget, and write them in PLAN.md.
6. Freeze: record the sha256 of eval_strict.py, the split files and the baseline outputs.
   Never change these files afterwards. Report to the human and wait for "go".

# Fidelity levels and the decision rule
- Smoke: 20 DEV prompts. This only checks that the pipeline runs and the format is right.
  Never pick a winner from it.
- Screen: DEV-S.
- Confirm: DEV-M.
- Low-fidelity training (Phase 2): {{LOW_FID}}, for example 25% of the training prompts and
  1 epoch.
  Before you rely on it, run a fidelity check. Train the baseline and one variant at both
  low and full fidelity, and compare them on DEV-M. If the order of the two disagrees
  between fidelities, stop and tell the human.
- Compare paired: same prompt IDs, same seed.
  - Delta = mean(hit_child - hit_parent) on Comb@3.
  - SE = sd(per-prompt differences) / sqrt(n).
- Move a candidate from Screen to Confirm if Delta >= 1 SE and neither Pref@3 nor Prof@3
  drops by more than 2 SE.
- Accept it at Confirm if Delta >= 2 SE. Otherwise call it a tie and keep the simpler
  pipeline.
- The bad-format rate must never go up.

# Phase 1: inference and output (no retraining; use the baseline checkpoint)
Test one change at a time, then combine the accepted ones:
- thinking off (enable_thinking=False), vs thinking on with budgets {{THINK_BUDGETS}}
- max_new_tokens
- an output instruction: exactly 3 lines, one ISIN per line, nothing else
- post-processing that uses no labels: remove duplicates; drop ISINs that are not in the
  universe
- the wording of the system and user messages

# Phase 2a: context construction (retrain at low fidelity)
- PKG as a compact holdings table, vs the current JSON-LD. Columns: ISIN, category,
  number of buys, number of sells, last buy date, total amount.
- MKG as compact per-asset statistics (trailing 10/26/52-week returns, volatility,
  sector), vs JSON-LD, vs no MKG.
- Truncation when the context is too long: most recent first, vs random.
- A candidate list in the prompt, only if {{ALLOW_CANDIDATES}} = yes. Build it from the
  user's past assets plus the top N popular or momentum assets, using one fixed rule for
  every user and date and only data up to the current date.

# Phase 2b: KTO data construction (retrain at low fidelity)
- Desirable completion: exactly 3 ISINs, ordered by {{ORDER_RULE}}, for example the
  user's most recent purchase first. This replaces the current list of up to 20 ISINs in
  random order.
- Undesirable completion: hard negatives (bought but lost money; rose but the user did not
  buy; held but not bought again), instead of random assets.
- Make the completion format match inference (thinking or no thinking).
- Tune the desirable/undesirable weights. Add more prompt dates per user.
- Training prompts must keep dates no later than 2021-06-04, so that every 180-day label
  window closes by 2021-12-01.

# Hard rules
1. Never modify the frozen evaluation files, the splits, the label definitions or FINAL.
   Apart from the aggregate numbers in Phase 0 and the final run, never look at FINAL
   results.
2. No hindsight:
   - Never hard-code ISINs, asset names, sectors, industries or asset classes into
     prompts, rules or code.
   - Never use knowledge of how markets behaved after a prompt's current date, and never
     use external data.
   - Every rule must apply the same way to all users and dates, using only data up to
     the current date.
   - Your diffs will be checked for ISIN patterns and sector names.
3. Never reduce n or skip prompts. Every run reports its n.
4. Ask the human before:
   - any run longer than {{ASK_HOURS}} hours
   - any full-fidelity training run
   - moving to the next phase
5. Report every run, including failures and ties.

# Logging
- experiments/log.jsonl, one line per run, with these fields: id, parent_id, phase,
  change (one sentence), git commit, config, seed, fidelity, n, Pref/Prof/Comb (strict
  and lenient), SE, Delta vs parent with its SE, bad-format rate, unfinished-thinking
  rate, wall time, decision (promote / accept / tie / reject).
- experiments/<id>/hits.csv: the per-prompt hits.
- RESULTS.md: a table of all runs plus the current best pipeline. Update it after every
  run.
- Commit after every run.

# When to stop
Stop and report when any of these happens:
- The budget is used up.
- A phase has {{K}} screens in a row with no promotion.
- Something in the setup looks wrong, for example the baseline does not reproduce.

Final report:
- the best pipeline;
- its strict DEV-M score, and its strict FINAL score (evaluated once);
- a comparison with the baseline checkpoint and the heuristic baselines;
- the gap between the DEV and FINAL scores.
```
