#!/usr/bin/env bash
# Run frontier tasks with Codex: harness on THIS HOST, one fresh container per episode that sees only that episode's env/.
#   CODEX_CONTAINER=<your Codex container> bash docker/run_round.sh smoke   # 3 Codex runs (D1 x2, J1 x1, k=1)
#   bash docker/run_round.sh                # the interactive set below, k=3 (about 60 Codex runs)
#   bash docker/run_round.sh G1 F1          # only these tasks
# Nothing is downloaded: the episode containers use the same base image as your Codex container, and the Codex CLI
# plus auth.json are copied out of that container once (into BENCH_HOME). The repo and everything else in it stay out.
# Env (optional): CODEX_ARGS (extra codex exec arguments; FM defaults to -c web_search=disabled), K, SEED, SANDBOX, BENCH_HOME, VARIANTS (comma-separated subset of variants), MEMORY (full_context,rag,rag_tool for H1 R1 MEM1 MEM2), IMAGE (an image that already has `codex` on PATH, e.g. built from docker/Dockerfile)
set -uo pipefail
cd "$(dirname "$0")/.."                                   # survey/frontier_tasks
[ -f /.dockerenv ] && { echo "Run this on the host, not inside a container."; exit 1; }
K=${K:-3}; SANDBOX=${SANDBOX:-workspace-write}; BENCH_HOME=${BENCH_HOME:-$HOME/.afb-codex-home}
if [ "${1:-}" = smoke ]; then TASKS="D1 J1"; K=1; else TASKS=${*:-"G1 F1 F2 H1 N1 C1 B1 A2 Q1 J1"}; fi
mkdir -p "$BENCH_HOME/home" "$BENCH_HOME/bin"; chmod 700 "$BENCH_HOME"

# 1. one-time setup: base image, Codex CLI and login copied from your existing container
if [ ! -f "$BENCH_HOME/codex.env" ]; then
  C=${CODEX_CONTAINER:-}; [ -n "$C" ] || { echo "Set CODEX_CONTAINER=<name of the container where Codex is logged in> (see: docker ps)"; exit 1; }
  BASE=$(docker inspect -f '{{.Config.Image}}' "$C") || exit 1
  CH=$(docker exec "$C" sh -c 'echo ${CODEX_HOME:-$HOME/.codex}')
  docker cp "$C:$CH/auth.json" "$BENCH_HOME/home/auth.json" || { echo "No auth.json in $C:$CH (is Codex logged in there?)"; exit 1; }
  docker cp "$C:$CH/config.toml" "$BENCH_HOME/home/config.toml" 2>/dev/null || true
  REAL=$(docker exec "$C" sh -c 'readlink -f "$(command -v codex)"') || { echo "codex not found in $C"; exit 1; }
  case "$REAL" in
    */node_modules/@openai/*) PKG=${REAL%%/node_modules/@openai/*}/node_modules/@openai
       docker cp "$C:$PKG" "$BENCH_HOME/openai" || exit 1; MNT="-v $BENCH_HOME/openai:$PKG:ro"; RUN="node $REAL";;
    *) docker cp "$C:$REAL" "$BENCH_HOME/codex-bin" || exit 1; MNT="-v $BENCH_HOME/codex-bin:/opt/afb/codex:ro"; RUN="/opt/afb/codex";;
  esac
  docker run --rm "$BASE" python3 --version >/dev/null 2>&1 || { echo "Base image $BASE has no python3; build docker/Dockerfile and set IMAGE instead."; exit 1; }
  printf 'BASE=%q\nMNT=%q\nRUN=%q\n' "$BASE" "$MNT" "$RUN" > "$BENCH_HOME/codex.env"
fi
. "$BENCH_HOME/codex.env"
if [ -n "${IMAGE:-}" ]; then BASE=$IMAGE; MNT=""; RUN=codex; fi
printf '#!/bin/sh\nexec python3 "$@"\n' > "$BENCH_HOME/bin/python"; chmod +x "$BENCH_HOME/bin/python"   # task texts say `python`; mounted at /usr/local/bin/python because `bash -l` resets PATH

# 2. how the container reaches the services the harness starts on this host
if [ "$(uname)" = Linux ]; then NET="--network host"; URLHOST=127.0.0.1; else NET=""; URLHOST=host.docker.internal; fi

case " $TASKS " in *" FM "*) CODEX_ARGS=${CODEX_ARGS:--c web_search=disabled};; esac   # FM: the agent must not look the Finch answers up online
SEED=${SEED:-$(python3 -c 'import secrets; print(secrets.randbelow(10**6))')}; mkdir -p runs; echo "$SEED" >> runs/.seeds
AGENT="docker run --rm -i $NET --user $(id -u):$(id -g) -e HOME=/codexhome -e CODEX_HOME=/codexhome \
 -e QUOTE_URL -e GL_URL -e A2_URL -e ASK_URL -e G1_URL -e J1_URL -e DESK_URL -e SIM_URL -e MEM_URL \
 -v $BENCH_HOME/home:/codexhome -v $BENCH_HOME/bin/python:/usr/local/bin/python:ro $MNT -v {env}:/work -w /work $BASE \
 $RUN exec --json --ephemeral --skip-git-repo-check -s $SANDBOX -c sandbox_workspace_write.network_access=true ${CODEX_ARGS:-} - < {task}"

for T in $TASKS; do
  echo "=== $T (k=$K)"; python3 harness.py "$T" --seed "$SEED" --k "$K" --url-host "$URLHOST" ${VARIANTS:+--variants "$VARIANTS"} ${MEMORY:+--memory "$MEMORY"} --agent-cmd "$AGENT" || echo "!!! $T failed, continuing"
done

if [ "${1:-}" = smoke ]; then
  python3 - <<'EOF'
import glob, json, os
for r in sorted(glob.glob('runs/*/report.json'), key=os.path.getmtime)[-2:]:
    rep = json.load(open(r)); tok = rep.get('usage_total', {})
    print(os.path.dirname(r), '| pass@1', rep['pass@1'], '| tokens', sum(tok.values()) if tok else 0)
    if not tok:
        log = sorted(glob.glob(os.path.dirname(r) + '/*/agent.log'))[0]
        print('  no token usage -> Codex probably did not run. Tail of', log); print(open(log).read()[-1500:])
EOF
  echo "If a log shows a sandbox error (Landlock/bwrap/seccomp), rerun with SANDBOX=danger-full-access: the container itself is then the sandbox, and it only contains this episode's files."
else
  tar czf b4_runs.tgz runs && echo "Done. Send back b4_runs.tgz (push it to branch b4-runs)."
fi
