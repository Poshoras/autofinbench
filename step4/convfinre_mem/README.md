# Conv-FinRe, notes only: original vs 4x noise

Question: when the agent can carry only its own notes between sessions, does injected noise lower HR@1
(top-1 = the user's real pick, Conv-FinRe GT unchanged)? Utility rank is not the main score: it is a fixed
per-user quantity and a memoryless "sort by return" already matches it (Spearman 0.97, see `analyze_gt.py`).

- `prep.py` builds `data/cfm_orig.json` and `data/cfm_noise4x.json` from `../conv.jsonl`.
  - Round 0 is the onboarding. Round j is day j's advisor panel plus the user's pick.
  - Step k's original input is exactly rounds 0..k-1 (checked by an assertion).
  - Noise is Databricks Dolly-15k instruction/response pairs (CC BY-SA 3.0; attribution: Databricks, Inc.).
    - Items mentioning money, investing or the ten companies are filtered out.
    - Each round gets 4x its own characters of noise, about 82% of all text.
    - This follows AdaMem Appendix B.
- `run.py` runs a chain of notes sessions per user.
  - The onboarding comes first, then 3 rounds per session.
  - Each session sees only its current notes plus the new rounds, and rewrites the notes. The cap grows by 600 characters per session.
  - After each session the agent answers the original task with the notes in place of the conversation, at steps 1, 4, 7, 10, 13, 16, 19, 22 and 23.
  - Scores: HR@1, HR@3 and MRR against `user_choice`.
  - Diagnostics:
    - notes length;
    - whether the notes name the latest pick;
    - references at the same steps: repeat the last pick, and the momentum top-1.
- `run.sh` is the Mac runner: one fresh Codex container per call, web search off, results pushed to branch `cfm-runs-$TAG`.
- `fake_agent.py` is a scripted agent for the self-test. Run it with `python3 run.py --data data/cfm_orig.json --out /tmp/t --agent-cmd "python3 $PWD/fake_agent.py < {task}"`.

## User_0 pilot with your own noise (`../conv_noise4x.jsonl`)

`from_jsonl.py` converts any Conv-FinRe-format jsonl.
- Round j is what step j+1 adds.
- It checks that the steps are prefix-consistent.
- The `noise` tag is kept, but it is never shown to the model.

```
cd ~/afb-host && git pull
TAG=u0 USERS=User_0 CONDS="user0_orig user0_codexnoise" caffeinate -i bash step4/convfinre_mem/run.sh
```
This makes 36 Codex calls: 9 sessions × (write + answer) × 2 versions. The answers are at steps 1, 4, 7, 10, 13, 16, 19, 22 and 23.
Add `WINDOW=1` to answer every one of the 23 steps instead (92 calls). Results are pushed to branch `cfm-runs-u0`.

Original-setting reference (whole conversation, no notes), at the same nine steps: 9 calls. The prompts are byte-identical to Conv-FinRe's `prompt` field.
```
TAG=u0full USERS=User_0 CONDS=user0_orig EXTRA=--full-history caffeinate -i bash step4/convfinre_mem/run.sh
```
