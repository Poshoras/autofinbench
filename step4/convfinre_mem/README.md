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
