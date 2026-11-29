#!/usr/bin/env bash
# Run frontier tasks with Codex: harness on THIS HOST, one fresh container per episode that sees only that episode's env/.
#   bash docker/run_round.sh smoke          # 3 Codex runs (D1 x2, J1 x1, k=1): checks image, login, service access, token logging
#   bash docker/run_round.sh                # the interactive set below, k=3 (about 60 Codex runs)
#   bash docker/run_round.sh G1 F1          # only these tasks
# Env (all optional): CODEX_CONTAINER (your logged-in Codex container, needed once to copy auth.json), K, SEED, SANDBOX, IMAGE, CODEX_VERSION
set -uo pipefail
cd "$(dirname "$0")/.."                                   # survey/frontier_tasks
[ -f /.dockerenv ] && { echo "Run this on the host, not inside a container."; exit 1; }
IMAGE=${IMAGE:-afb-codex}; K=${K:-3}; SANDBOX=${SANDBOX:-workspace-write}; BENCH_HOME=${BENCH_HOME:-$HOME/.afb-codex-home}
if [ "${1:-}" = smoke ]; then TASKS="D1 J1"; K=1; else TASKS=${*:-"G1 F1 F2 H1 N1 C1 B1 A2 Q1 J1"}; fi

# 1. clean image (built once)
docker image inspect "$IMAGE" >/dev/null 2>&1 || docker build -t "$IMAGE" --build-arg CODEX_VERSION="${CODEX_VERSION:-latest}" docker/ || exit 1

# 2. login: copy only auth.json (+ config.toml) out of your existing Codex container, never the rest of it
mkdir -p "$BENCH_HOME"; chmod 700 "$BENCH_HOME"
if [ ! -f "$BENCH_HOME/auth.json" ]; then
  [ -n "${CODEX_CONTAINER:-}" ] || { echo "Set CODEX_CONTAINER=<name of the container where Codex is logged in> (see: docker ps)"; exit 1; }
  CH=$(docker exec "$CODEX_CONTAINER" sh -c 'echo ${CODEX_HOME:-$HOME/.codex}')
  docker cp "$CODEX_CONTAINER:$CH/auth.json" "$BENCH_HOME/auth.json" || exit 1
  docker cp "$CODEX_CONTAINER:$CH/config.toml" "$BENCH_HOME/config.toml" 2>/dev/null || true
fi

# 3. how the container reaches the services the harness starts on this host
if [ "$(uname)" = Linux ]; then NET="--network host"; URLHOST=127.0.0.1; else NET=""; URLHOST=host.docker.internal; fi

SEED=${SEED:-$(python3 -c 'import secrets; print(secrets.randbelow(10**6))')}; mkdir -p runs; echo "$SEED" >> runs/.seeds
AGENT="docker run --rm -i $NET --user $(id -u):$(id -g) -e HOME=/codexhome -e CODEX_HOME=/codexhome \
 -e QUOTE_URL -e GL_URL -e A2_URL -e ASK_URL -e G1_URL -e J1_URL -e DESK_URL -e SIM_URL \
 -v $BENCH_HOME:/codexhome -v {env}:/work -w /work $IMAGE \
 codex exec --json --ephemeral --skip-git-repo-check -s $SANDBOX -c sandbox_workspace_write.network_access=true - < {task}"

for T in $TASKS; do
  echo "=== $T (k=$K)"; python3 harness.py "$T" --seed "$SEED" --k "$K" --url-host "$URLHOST" --agent-cmd "$AGENT" || echo "!!! $T failed, continuing"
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
