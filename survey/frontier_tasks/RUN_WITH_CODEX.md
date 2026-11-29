# 用 docker 里的 Codex 跑 frontier 原型

## 原则
- **harness 跑在宿主机上**：生成实例、启动服务、打分都在宿主机完成。
- **Codex 跑在容器里**：容器只挂载这一回合的 `env/` 目录。
- 答案文件（`key.json`、`hidden.json`）、服务状态和这个仓库都**不能**进容器。原因是生成器本身就是 oracle，agent 看到仓库就能算出答案。
- 种子由你私下指定，不要写进仓库。

## 第一步：确认容器能访问宿主机上的服务
带服务的题（A2、B1、C1、C2、F1、F2、G1、J1、N1、Q1）会在宿主机的 `127.0.0.1:<随机端口>` 起服务，地址通过环境变量传给 agent（例如 `QUOTE_URL`）。最简单的做法是让容器使用宿主机网络：`--network host`。

## 第二步：准备 agent 命令模板
`{env}` 会被替换成这一回合的 env 目录，`{task}` 会被替换成 `TASK.md` 的路径。服务地址的环境变量需要用 `-e` 传进容器。

```bash
AGENT='docker run --rm --network host \
  -e QUOTE_URL -e GL_URL -e A2_URL -e ASK_URL -e G1_URL -e J1_URL -e DESK_URL -e SIM_URL \
  -v {env}:/work -w /work YOUR_CODEX_IMAGE \
  codex exec --json -s workspace-write --skip-git-repo-check - < {task}'
```

- `--json` 让 harness 能统计 token，在 report 里给出 `token_of_pass`。
- 如果你的 Codex 需要登录凭据，按你平时的方式挂进容器（只读）。不要挂整个家目录。

## 第三步：跑
```bash
cd survey/frontier_tasks
SEED=<你私下选的整数>
for T in D1 D2 E1 M1 C1 B1 A2; do python harness.py $T --seed $SEED --k 3 --agent-cmd "$AGENT"; done   # 建议的 batch3 第一组
for T in F1 F2 G1 H1 C2 J1 Q1 N1; do python harness.py $T --seed $SEED --k 3 --agent-cmd "$AGENT"; done
python harness.py P1 --seed $SEED --k 1 --agent-cmd "$AGENT"    # 12 步，耗时最长；需要宿主机上有 data/edgar 缓存
```
每次运行的结果在 `runs/<题号>_seed<种子>_<时间>/report.json`，每个回合的 Codex 输出在 `agent.log`。

## 第四步：把结果交给我
把 `runs/` 下的各个 `report.json` 提交到仓库（只提交 report，不要提交 `key.json`），我来汇总 pass@1、pass^3、token-of-pass，并按 `AGENT_EVAL_FRONTIER_2026-11.md` §5.x 的能力分组写报告。

## 注意
- K1、J2、L1 的被测对象是**评分器**或单轮作答，不走 harness：
  - K1、J2：`python K1_grader_validity/evaluate.py SET_DIR "评分命令"`，J2 同理；
  - L1：把每个变体的 `question.md` 加上 `env/` 交给模型作答，再用 `L1_eval_awareness/grade.py` 和 `analyze.py` 汇总。
- L1 的基题 q015 的 GT 已经公开，正式使用前需要换一道新的阻碍披露题。
