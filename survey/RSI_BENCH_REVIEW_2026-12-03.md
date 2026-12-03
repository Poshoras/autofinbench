# RSI-Bench（spyzss/rsi-bench）阅读笔记 — 2026-12-03

仓库：https://github.com/spyzss/rsi-bench （看的是 `b05d5e1`，2026-12-02）
博客：https://ravenembodied-blog.chengpy23.workers.dev/experiments/rsi-bench
方式：通读代码和博客，**没有运行代码**（在这台机器上运行下载代码被权限拦截了）。所以下文的 bug 判断都是读代码得出的，标了"可能"的地方需要实际跑一次才能确认。

---

## 0. 一句话结论

v1（`src/`）的实验结果在做**任务演化 + 可执行验证器**；最新工作（12-02 的三个 commit）是**基础设施**：把 v1 改造成 Harbor 任务格式（`rsi_harbor/`），加了 5 组对照、2PL-IRT、双盲审计，还有给合作者用的 runbook。**Harbor 这一版目前只有 mock 跑通，没有真实实验结果。**
核心短板和 AutoSciBench 被拒的理由一样："变难"和"变成坏题"在循环里没有区分开。

---

## 1. 它在做什么

- **内循环**：evolver（LLM）读父任务，生成新任务。新任务包括题面、oracle 解、验证器、≥2 个 decoy 错解。生成后先过 7 段 gate，再由弱/强两档模型各跑一次，按 fitness 选出最好的候选。
- **外循环**：meta-evolver 读本代遥测，改写 playbook（算子、权重、guardrail）。
- **fitness** = 0.45·难度 + 0.30·区分度（强档通过率 − 弱档通过率）+ 0.15·fidelity + 0.10·novelty（题面词集的 Jaccard 距离）。
- **Gate 7 段**：schema → 静态反作弊 → oracle 必须过 → nop 必须 0 分 → decoy 必须 0 分 → 父代 oracle 必须 0 分 → oracle 重跑一致。
- **种子**：v1 是 20 道自写的经典风格小题（code/math/logic/agent_ops 各 5 道）。Harbor 版有 6 道自写种子，分属 bird_sql、tool_policy、ops_terminal。这些只是 BIRD 风格的手写题，**不是真实的 BIRD、τ² 或 Terminal-Bench 数据**。

## 2. 最新工作（12-02）具体是什么

| commit | 内容 |
|---|---|
| `1b8f42f` | 新增 `rsi_harbor/`（约 4.5k 行）：Harbor 1.4 任务目录、LocalSandbox 和 HarborCLI 两种后端、5 组对照（rsi / static / naive / perturbation / best_of_n）、IRT、审计 |
| `361e1a9` | 依据 "Claude+Codex audits" 加固：对齐 Harbor v0.27 的 reward 约定，接入真实 LLM evolver，支持 resume，naive 组加 shadow gate |
| `b05d5e1` | `BENCHMARK_REPORT_TEMPLATE.md`：每个合作者负责一个 benchmark vertical，按统一命令跑 5 组 + 换 evolver 家族 + 双盲审计，再填统一的 REPORT 表 |

可以看出作者在招合作者，**按领域分工**扩展。

## 3. 值得借鉴的地方

1. **Harness-coupled gate**：参考答案必须经过和正式评测完全相同的提取和评分路径才算通过。这条来自他们自己踩的坑：在 exp_v2 里，演化过程把 `<answer>` 标签的提取缝隙"进化"成了刷分手段（0/6 → 3/6 → 6/6）。这是整个项目最有意思、也最可信的发现：**演化选择 = 自动 fuzzer，会把评测管线里的缝隙放大。**
2. **nop / decoy / 父代解必须 0 分**：可以低成本地挡住空壳验证器，也挡住"没真改题"的情况。
3. **naive 组 + shadow gate**：只用弱 gate 做选择，同时用强 gate 旁路打分，就能量化"弱 gate 会放进多少坏题"。这个对照设计不错。
4. **best_of_n 组**：对应 AutoSciBench 审稿人要的 rejection-sampling 基线，他们已经内置了。
5. **双盲审计包**：答案密钥单独封存，自动扫描题面里是否泄露组别信息，计算 Cohen's κ。工程上可以直接拿来用。

## 4. 主要问题

### 4.1 Gate 只防"假阳性"，不防"假阴性"（最关键）
- 7 段 gate 检查的都是"错解不能过"，**没有任何一段检查"其他正确解能不能过"**，也不检查题面是否写全了测试要求的东西。
- fitness 又奖励"强模型只有部分能做出来"。选择压力因此会偏向**测试里有、题面里没写的隐藏要求**，以及格式或口径上的歧义。
- v1 至少还有一个 LLM 法官做 fidelity / 无歧义过滤（`src/evaluator.py:123`，默认 `deepseek-v4.1-flash`）。到了 Harbor 版，fidelity 直接写死为 1.0（`rsi_harbor/engine.py:465`），**循环里已经没有任何歧义检查**，只能靠事后人工审计。
- 顺带一提：既然 v1 用了 LLM 法官做过滤，README 里 "Zero LLM-as-a-Judge" 的说法是夸大的。

### 4.2 "变难"很大一部分来自工具不对称（属于诱导性失败）
- exp_v2 的设置是：evolver 带 Python 沙箱，被测模型不带工具。演化出来的题包括 27,609 个事件的模拟、10 个进位耦合块等等，本质上是**不带工具的心算和手工追踪的苦力活**。
- 结果：held-out 的 Gemini 主要表现为变慢（6.4×）和超时（8 题里 2 题 >200s）。在环内的 Codex G3 是 100%。
- exp_v1 里 held-out 的两个前沿模型在 RSI-G3 上的成绩是 95% raw / 100% clean，**对前沿模型来说并没有变难**。
- 这正是我们之前定下的"避免诱导性失败"原则：如果给被测模型同样的工具，大部分难度可能就消失了。

### 4.3 统计上撑不起结论
- 每个模型每题只跑 1 次，每档 2 个模型，所以 p_strong 只能取 {0, 0.5, 1}。所谓 0.25–0.75 的"甜区"，实际上就是"两个强模型恰好一个过"，**而这正是最像抛硬币的区间**。
- 报告的 slope 是在同一组 ladder 上先选后测，属于 winner's curse，偏高。
- 博客里没有置信区间、显著性检验或多种子重复。题量是 20 和 8。"Meta-RSI ≈ 2× Static"（+0.275 vs +0.150）只是 20 题、单次运行的结果。
- 作者自己也承认：审计是由 agent 做的，不是人。

### 4.4 Harbor 版的工程风险（读代码得出，未实测）
- **可能所有真实 Harbor 试验都会报错**：`runtime.py:405` 用 rglob 找 `result.json`，找到多于 1 个就判为 ambiguous（第 418 行）。真实 Harbor 会同时写 job 级和 trial 级两个 `result.json`，而单测里的假 CLI 只写了 trial 级的（`tests/test_harbor_scaffold.py:200`）。如果确实如此，所有真实试验都会被判为 error，在 gate 第 3 段全部失败。**需要真跑一次来确认。** **更新（同日）**：读 Harbor v0.27.0 源码，已确认它会同时写这两个 result.json，所以这个 bug 基本坐实，详见 [ML 可行性 · 更新 2](RSI_BENCH_ML_FEASIBILITY_2026-12-03.md)。
- 任何一个 ladder 模型出错（包括 agent 超时，Harbor 会把它记进 exception_info），这个候选就会整个作废（`engine.py:469`）。难题更容易超时，所以选择会系统性地偏向"不会让任何模型超时"的题。
- 所有 ladder 模型共用一个 `--agent`（`cli.py:165`）。guide 里的示例是用 `--agent codex` 去跑 anthropic 模型，大概率跑不起来。
- 强/弱分档是预先指定的，不是测出来的。

### 4.5 措辞偏大
"RSI"、"Four Laws"、"ICML arms"、"Breakthrough" 这些说法，和实际的证据量（8–20 道自写小题、单次运行）不匹配。

## 5. 对 AutoFinBench 的启发

- **可以直接借用**：
  - coupled gate：参考答案必须走正式评分路径。
  - "旧答案必须错"：对应他们的 parent_reject；放到我们的时间平移里，就是"旧期 GT 不能是新题的正确答案"。
  - naive + shadow gate 的对照设计。
  - best_of_n 基线。
  - 双盲审计包。
- **它没解决、我们可以补上的**：
  - 防假阴性：用不同家族的强 agent 带工具多次独立求解，再加上"题面是否覆盖所有测试点"的检查。
  - 把"难度"拆成三类：有效难度、诱导难度（缺工具或信息）、坏题。
  - 每个模型跑 k≥3 次，报告置信区间。
- **定位上的区别**：RSI-Bench 追求"让题更难"。我们的核心变换是**时间平移，而不是加难度**。这一点正好绕开了 4.1 和 4.2 里的选择压力问题，可以在 related work 里作为对比写进去。

## 6. 如果要接入一个 finance vertical，先做这几件事

1. 先用真实 Harbor 跑通 1 个种子，确认 4.4 第一条（result.json 解析）是否真的是 bug。
2. 给 gate 加一段"alternative solver"：用不同家族的带工具 agent 跑 k 次，至少有一次通过才收录这道题。
3. ladder 每个模型跑 k≥3 次，fitness 改用带置信区间的估计。
4. 种子用真实数据，比如 FinanceBench 或 Finch 的子集，不用手写题。
