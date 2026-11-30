#!/usr/bin/env bash
# Automatic FM rounds. Run once on the Mac from your clone and keep the terminal open (Mac plugged in, lid open):
#   cd ~/afb-host && git pull && caffeinate -i bash step4/FM_finch_memory/mac_watch.sh
# Every POLL seconds (default 120) it fetches origin/main and reads step4/FM_finch_memory/round.json. When the round number is new it
# pulls, runs `run_round.sh FM` with K from round.json, packs only this round's FM run directories plus the log, and pushes the pack to
# branch fm-runs-r<round> from inside the Codex container (its clone has push rights), without touching that clone's working tree.
# It runs whatever is on origin/main: the harness (gen/grade) on this Mac, Codex in a fresh container per episode as before. Ctrl-C stops it.
# Env (optional): CONTAINER (default autofinbench-codex), POLL, SANDBOX (default danger-full-access).
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd); C=${CONTAINER:-autofinbench-codex}; POLL=${POLL:-120}; DONE=$HOME/.afb-fm-rounds-done
cd "$REPO" || exit 1
push() {   # $1 = pack, $2 = branch
  docker cp "$1" "$C:/tmp/fm_push.tgz" || return 1
  docker exec -e BR="$2" "$C" sh -c '
    R=""; for g in $(find / -maxdepth 5 -type d -name .git 2>/dev/null); do d=${g%/.git}
      if git -C "$d" remote get-url origin 2>/dev/null | grep -qi autofinbench; then R=$d; break; fi; done
    [ -n "$R" ] || { echo "no autofinbench clone with an origin remote in the container"; exit 1; }
    cd "$R" && b=$(git hash-object -w /tmp/fm_push.tgz) && t=$(printf "100644 blob %s\tfm_runs.tgz\n" "$b" | git mktree) &&
    c=$(git -c user.name=afb-runner -c user.email=afb-runner@localhost commit-tree "$t" -m "$BR") && git push -q -f origin "$c:refs/heads/$BR"'
}
echo "[$(date +%H:%M)] watching $REPO for new rounds every ${POLL}s (container $C). Ctrl-C to stop."
while true; do
  if git fetch -q origin main 2>/dev/null; then
    CFG=$(git show origin/main:step4/FM_finch_memory/round.json 2>/dev/null)
    R=$(printf '%s' "$CFG" | python3 -c 'import json,sys; print(json.load(sys.stdin)["round"])' 2>/dev/null)
    K=$(printf '%s' "$CFG" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("k", 1))' 2>/dev/null)
    if [ -n "$R" ] && ! grep -qx "$R" "$DONE" 2>/dev/null; then
      echo "[$(date +%H:%M)] round $R: pulling and running (K=$K) ..."
      git pull -q --ff-only origin main || { echo "git pull failed (local changes in $REPO?). Fix it and restart."; exit 1; }
      cd survey/frontier_tasks; mkdir -p runs/fm_archive; mv runs/FM_* runs/fm_archive/ 2>/dev/null
      SANDBOX=${SANDBOX:-danger-full-access} K=$K bash docker/run_round.sh FM > "runs/fm_round_$R.log" 2>&1
      tail -2 "runs/fm_round_$R.log"
      tar czf "$HOME/fm_runs_r$R.tgz" runs/FM_* "runs/fm_round_$R.log" 2>/dev/null
      if push "$HOME/fm_runs_r$R.tgz" "fm-runs-r$R"; then echo "[$(date +%H:%M)] round $R pushed to branch fm-runs-r$R"
      else echo "[$(date +%H:%M)] round $R: push failed; the pack is at $HOME/fm_runs_r$R.tgz (push it by hand)"; fi
      echo "$R" >> "$DONE"; cd "$REPO"
    fi
  fi
  sleep "$POLL"
done
