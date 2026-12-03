#!/usr/bin/env bash
# Notes-only Conv-FinRe, original vs 4x noise, with your Codex. Run on the Mac host from your clone:
#   cd ~/afb-host && git pull && caffeinate -i bash step4/convfinre_mem/run.sh
# Each agent call runs in a fresh container (same image/CLI/login as before, from ~/.afb-codex-home) that sees an empty
# folder; the prompt comes on stdin; web search is off. Resumable: rerun the same command after an interruption.
# At the end it prints the summary and pushes runs to branch cfm-runs-$TAG from inside your Codex container.
# Env (optional): TAG (default r1), WORKERS (parallel users, default 3; use 1 if you see login/auth errors),
#   BUDGET_STEP (notes cap growth per session, default 600 chars), WINDOW (rounds per session, default 3),
#   USERS (e.g. User_0,User_3), EXTRA (extra run.py flags, e.g. --full-history), CONDS (default "orig noise4x"), CODEX_ARGS, SANDBOX, CONTAINER, BENCH_HOME.
set -uo pipefail
cd "$(dirname "$0")"                                     # step4/convfinre_mem
[ -f /.dockerenv ] && { echo "Run this on the host, not inside a container."; exit 1; }
TAG=${TAG:-r1}; WORKERS=${WORKERS:-3}; WINDOW=${WINDOW:-3}; BUDGET_STEP=${BUDGET_STEP:-600}; CONDS=${CONDS:-"orig noise4x"}
SANDBOX=${SANDBOX:-danger-full-access}; C=${CONTAINER:-autofinbench-codex}; BENCH_HOME=${BENCH_HOME:-$HOME/.afb-codex-home}
CODEX_ARGS=${CODEX_ARGS:--c web_search=disabled}
mkdir -p "$BENCH_HOME/home"; chmod 700 "$BENCH_HOME"
if [ ! -f "$BENCH_HOME/codex.env" ]; then                # one-time setup (same as docker/run_round.sh)
  BASE=$(docker inspect -f '{{.Config.Image}}' "$C") || exit 1
  CH=$(docker exec "$C" sh -c 'echo ${CODEX_HOME:-$HOME/.codex}')
  docker cp "$C:$CH/auth.json" "$BENCH_HOME/home/auth.json" || { echo "No auth.json in $C:$CH"; exit 1; }
  docker cp "$C:$CH/config.toml" "$BENCH_HOME/home/config.toml" 2>/dev/null || true
  REAL=$(docker exec "$C" sh -c 'readlink -f "$(command -v codex)"') || exit 1
  case "$REAL" in
    */node_modules/@openai/*) PKG=${REAL%%/node_modules/@openai/*}/node_modules/@openai
       docker cp "$C:$PKG" "$BENCH_HOME/openai" || exit 1; MNT="-v $BENCH_HOME/openai:$PKG:ro"; RUN="node $REAL";;
    *) docker cp "$C:$REAL" "$BENCH_HOME/codex-bin" || exit 1; MNT="-v $BENCH_HOME/codex-bin:/opt/afb/codex:ro"; RUN="/opt/afb/codex";;
  esac
  printf 'BASE=%q\nMNT=%q\nRUN=%q\n' "$BASE" "$MNT" "$RUN" > "$BENCH_HOME/codex.env"
fi
. "$BENCH_HOME/codex.env"
AGENT="docker run --rm -i --user $(id -u):$(id -g) -e HOME=/codexhome -e CODEX_HOME=/codexhome -v $BENCH_HOME/home:/codexhome $MNT \
 -v {env}:/work -w /work $BASE $RUN exec --json --ephemeral --skip-git-repo-check -s $SANDBOX $CODEX_ARGS - < {task}"
mkdir -p runs; LOG=runs/cfm_$TAG.log
for c in $CONDS; do
  echo "=== $c ($(date +%H:%M))" | tee -a "$LOG"
  python3 run.py --data data/cfm_$c.json --out runs/$TAG/$c --agent-cmd "$AGENT" --workers "$WORKERS" --window "$WINDOW" \
    --budget-step "$BUDGET_STEP" ${USERS:+--users "$USERS"} ${EXTRA:-} 2>&1 | tee -a "$LOG"
done
python3 run.py --report $(for c in $CONDS; do printf 'runs/%s/%s ' "$TAG" "$c"; done) | tee -a "$LOG"
tar czf "$HOME/cfm_runs_$TAG.tgz" "runs/$TAG" "$LOG"
docker cp "$HOME/cfm_runs_$TAG.tgz" "$C:/tmp/cfm_push.tgz" && docker exec -e BR="cfm-runs-$TAG" "$C" sh -c '
  R=""; for g in $(find / -maxdepth 5 -type d -name .git 2>/dev/null); do d=${g%/.git}
    if git -C "$d" remote get-url origin 2>/dev/null | grep -qi autofinbench; then R=$d; break; fi; done
  [ -n "$R" ] || { echo "no autofinbench clone in the container"; exit 1; }
  cd "$R" && b=$(git hash-object -w /tmp/cfm_push.tgz) && t=$(printf "100644 blob %s\tcfm_runs.tgz\n" "$b" | git mktree) &&
  c=$(git -c user.name=afb-runner -c user.email=afb-runner@localhost commit-tree "$t" -m "$BR") && git push -q -f origin "$c:refs/heads/$BR"' \
  && echo "pushed to branch cfm-runs-$TAG" || echo "push failed; the pack is at $HOME/cfm_runs_$TAG.tgz"
