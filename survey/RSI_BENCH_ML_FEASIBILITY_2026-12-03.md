# RSI-Bench 换成机器学习种子：可行性评估（2026-12-03）

本文基于 spyzss/rsi-bench `b05d5e1` 的代码阅读，没有实际运行。上一篇笔记见 [RSI_BENCH_REVIEW_2026-12-03.md](RSI_BENCH_REVIEW_2026-12-03.md)。

## 结论

**能不能跑，取决于是哪一类 ML 任务、走哪条管线。** 小规模、只用 CPU、能用确定性 0/1 判分的 ML 任务，走 Harbor 版（`rsi_harbor/`）可以跑。代价是要自己写一个 adapter（约 300–400 行），还要调好资源和超时配置，并且先用真实 Harbor 跑通一次。需要 GPU、大数据或大模型的任务（MLE-bench 那一类）基本跑不了。

## 按任务类型分

| 类型 | 例子 | v1（`src/`） | Harbor 版 | 判断 |
|---|---|---|---|---|
| A. ML 概念和手算题 | 反向传播梯度、注意力输出、贝叶斯概率 | 能跑，直接放进 math 轨 | 能跑 | 改动最小，但很容易演化成纯手算苦力题 |
| B. 用 numpy 实现算法 | k-means、softmax 回归、反向传播 | **不能跑**：沙箱只允许标准库，numpy 会被拒 | 能跑，Dockerfile 里预装 numpy 即可 | 适合做 pilot |
| C. 训练或调参到指定阈值 | 小表格数据分类，要求 AUC ≥ X | 不能跑 | 能跑，但问题最多（见下文） | 第二步再做 |
| D. ML 工程调试 | 修训练脚本的 bug、数据泄漏、shape 错误、指标写错 | 不能跑 | **最适合**：判分确定、成本低、容易演化 | **建议先做这一类** |
| E. 需要 GPU、大数据或大模型 | MLE-bench、微调 LLM | 不能跑 | 基本不行 | 不建议做 |

## 代码里的硬约束（Harbor 版）

1. **evolver 不能修改 Dockerfile**：子任务直接继承父任务的 Dockerfile（`engine.py`，`dockerfile=parent_spec.dockerfile`）。所以种子的 Dockerfile 必须一开始就装好所有依赖，并且固定版本，比如 numpy/pandas/scikit-learn，以及 CPU 版的 torch。
2. **默认资源太小**：agent 超时 120s，verifier 超时 30s，1 个 CPU，1GB 内存（`task_format.py:104-109`），而且子代会继承这些值。种子里要调大，比如 agent 设到 600–1800s、2–4 个 CPU、4–8GB 内存。task.toml 里也没有 GPU 字段。
3. **奖励只能是 0/1**：判通过要求 reward ≥ 1.0，decoy 必须**恰好**得 0.0。连续指标（准确率、AUC）必须在 test.sh 里转成阈值判定。
4. **确定性复检**：oracle 要跑两次且 reward 一致，所以随机种子必须固定，阈值也要和 oracle 的得分留出余量。
5. **evolver 单次输出上限 8192 token**（`EVOLUTION_TOKENS`）：题面、solve.sh、test.sh、decoy 和新增的工作区文件都要塞进一个 JSON。所以数据不能直接写在输出里，只能用固定种子的生成脚本产生。另外，evolver 只能看到每个工作区文件的前 1200 字符，二进制数据它完全看不到。
6. **隐藏测试数据**：`tests/` 目录在 agent 跑完之后才挂载，所以可以把测试标签放在那里。但父代 tests/ 里的二进制文件会原样继承，evolver 加不了新的二进制测试数据，只能让 test.sh 现场生成。

## 需要先修或先确认的地方

- **result.json 解析**：真实 Harbor 可能会被判成 ambiguous，导致每次试验都报错。这一点要用 1 个种子真跑一次来确认。
- **agent 超时现在被当成 error，整个候选会被丢掉**（`engine.py:469`）。ML 任务很容易超时，所以应该改成按 0 分处理，否则难题会被系统性地筛掉。
- **所有 ladder 模型共用同一个 `--agent`**（`cli.py:165`）。如果要用不同家族的模型，需要改成每个模型单独指定 agent。

## ML 特有的有效性风险

- **"抬阈值"是最省事的变难方式**：父代解必须在新任务上得 0 分，而最简单的办法就是把阈值调高。这样演化出来的是"阈值逼近 oracle 得分"的题，能不能过取决于训练随机性。
  - 建议加约束：阈值 ≤ oracle 多个随机种子得分的最小值减去余量；算子只允许改数据、改约束、改 bug，不允许只改阈值。
- **训练有随机性，而 ladder 每个模型只跑 1 次**：结果噪声会比原来的数学题大很多。至少要跑 k=3 次。
- **隐藏要求**（同上一篇 4.1）：比如测试要求特定的输出文件名或列名，但题面没写。gate 发现不了这类问题。

## 成本粗估（上限，假设没有提前停止）

- 每个种子每代：2 个候选 × 最多 2 次尝试 × 每次 gate 6 次运行（oracle×2、nop、decoy×2、父代解）= 24 次容器运行；再加上 4 个 ladder 模型 × 2 个候选 = 8 次 agent 运行。
- 8 个种子 × 3 代 × 5 组 = 120 个"种子·代"，合计约 2,900 次 gate 运行和约 960 次 agent 运行。
  - 如果 C 类任务每次训练 1–2 分钟，单是 gate 串行就要 50–100 小时。
  - D 类任务的 gate 运行一般只要几秒，成本低一个量级。

## 建议的 pilot

1. 选 2–3 个 D 类种子（比如一个有数据泄漏的训练脚本、一个指标算错的评估脚本），加 1 个 B 类种子。
2. 写 `adapters/ml_eng.py`，可以参照 `bird_sql.py`；Dockerfile 预装好依赖并固定版本。
3. 先只跑 `rsi` 一组、1 代、k=3，用来验证 Harbor 路径能通，以及 gate 的产出率。
4. 跑通以后再加 C 类任务和其余 4 组对照。

---

## 更新：按"非确定性选项"改设计之后（同日）

这里的设计改动指的是 [RSI_BENCH_NONDETERMINISTIC_OPTIONS_2026-12-03.md](RSI_BENCH_NONDETERMINISTIC_OPTIONS_2026-12-03.md) 里的选项 A 和 B。

### 结论
ML 任务大多本来就有连续指标（准确率、AUC、RMSE），所以**只需要选项 A（连续分 + 每个模型跑 k 次），不需要 LLM 法官**。改完之后，原来问题最多的 C 类任务（训练或调参）会从"勉强能跑"变成"可行"。剩下的主要障碍是**算力和成本**，不再是设计。

### 各类任务的变化
| 类型 | 改设计前 | 改设计后 |
|---|---|---|
| A. 概念和手算题 | 能跑 | 不变 |
| B. 用 numpy 实现算法 | 能跑（Harbor） | 不变；可以按测试点比例给部分分 |
| C. 训练或调参 | 只能用阈值 0/1 判分，容易被"抬阈值"刷出难度 | **可行**：用归一化分数打分，并用 k 次运行做分离检验 |
| D. ML 工程调试 | 最适合 | 不变；仍然建议从这类开始 |
| E. 需要 GPU 或大模型 | 不行 | 仍然不行：rsi_harbor 写 task.toml 时只写 cpus 和 memory_mb，Harbor 本身支不支持 GPU 字段要查文档 |
| F. 开放式 ML 研究（设计实验、写分析、提改进方案） | 不行 | 要用选项 B（LLM 法官），风险高，建议放到最后 |

### C 类具体怎么打分
- 分数按 baseline 和 oracle 两端归一化：`reward = clip((agent − baseline) / (oracle − baseline), 0, 1)`，baseline 可以是多数类预测或未调参的模型。这和 RE-Bench 的归一化打分思路一样。
- gate 的条件：
  - oracle 跑 k 次，最低分 ≥ τ_hi。
  - decoy（比如没调参的模型、有数据泄漏的模型）和父代解跑 k 次，最高分 ≤ τ_lo。
  - nop 得 0 分。
- "变难"只能通过改数据或改约束实现，比如分布偏移、类别不平衡、加噪声标签、限制训练时间或特征。不允许只抬阈值。

### 改完之后仍然存在的问题
1. **算力**：k=3 时，每次 gate 尝试要跑 13 次（oracle 3 次、nop 1 次、decoy 2×3 次、父代解 3 次），原来是 6 次；每个候选的 ladder 要跑 12 次（4 个模型 × 3）。
   - 全量（8 个种子 × 3 代 × 5 组）约 6,200 次 gate 运行和 2,900 次 agent 运行。按每次训练 1–2 分钟、每次 agent 运行 15 分钟估算，串行要几百小时，必须并行（Daytona 或 Modal）。
   - pilot（1 组、3 个种子、1 代）约 160 次 gate 运行和 70 次 agent 运行，8 路并行大概几个小时。
2. **合成数据的泄漏风险（ML 特有）**：evolver 只能用脚本生成数据。如果训练数据的生成器和种子留在 workspace 里，agent 可以反推出生成函数，直接算出测试标签。这样拿到的是满分，但测到的不是 ML 能力。
   - 对策：真实数据集预先打包进种子镜像，evolver 只能对它做变换；生成器和测试集的种子都只放在 tests/ 里。
3. **agent 超时目前会让整个候选作废**（`engine.py:469`）。改成连续分以后，超时应该按 0 分算或给部分分。
4. **选择噪声**：k=3 也只是缓解，不能消除。选出来的题需要用新的运行重新评估一遍，才能去掉 winner's curse。
5. **适用范围**：只用 CPU、数据量小，所以测到的是"小规模 ML 工程能力"，不能声称覆盖了深度学习训练。

### 建议的 pilot（替换上文的版本）
3 个种子：1 个 D 类（修训练脚本的数据泄漏）、1 个 B 类（numpy 实现）、1 个 C 类（小型表格分类，训练时间不超过 1 分钟）。只跑 `rsi` 一组、1 代、k=3。先实现选项 A 的连续分 gate，以及"超时按 0 分算"。

---

## 更新 2：有 GPU 的情况（同日）

本节依据 Harbor 源码（v0.27.0 和 HEAD `fc5ab8e`，2026-12-02）以及 rsi_harbor 的代码阅读，没有实际运行。

### 结论
- **Harbor 本身支持 GPU**：task.toml 的 `[environment]` 里有 `gpus` 和 `gpu_types` 两个字段（`models/task/config.py:452`）。本地 Docker 走 NVIDIA 驱动，Modal、Daytona 等云后端也支持。
- **rsi_harbor 会把 GPU 配置丢掉**：它写 task.toml 时只写 cpus 和 memory_mb（`task_format.py:193-196`），读回来时也只读这两项（`task_format.py:372-373`）。所以即使种子里写了 `gpus = 1`，演化出来的子任务也会丢掉这一项。修起来很简单，大约 20 行：给 HarborTaskSpec 加上 gpus 和 gpu_types，写入和读回都带上。
- 有了 GPU，上文 E 类任务里的一部分就能跑了，比如小模型训练和微调（CNN/CIFAR、GPT-2 small、≤3B 模型的 LoRA），以及 RE-Bench 那种 ML 工程优化题。**主要障碍变成了 GPU 小时数。**

### 先修：result.json 解析 bug 已经从 Harbor 源码确认
- Harbor 的目录结构：job 级结果在 `jobs_dir/<job_name>/result.json`（`job.py:730, 746`），每个 trial 的结果在 `jobs_dir/<job_name>/<trial_name>/result.json`（`job.py` 里 `trials_dir=self.job_dir`，`trial.py:184`，`trial/paths.py:298`）。
- rsi_harbor 用 rglob 会同时找到这两个文件，判定为 ambiguous，于是每一次真实运行都会报错，gate 全部卡在第 3 段（`runtime.py:405-418`）。
- 修法：只取 trial 级的那个 result.json。**不管跑 CPU 还是 GPU，都要先修这一处。**

### GPU 带来的新问题
1. **成本**：Harbor 会让每个容器在整个生命周期里独占 GPU。agent 跑任务时大部分时间在"想"，GPU 却一直被占着。
   - 粗估上限：按选项 A、k=3，每次训练 10 分钟、每次 agent 运行 45 分钟，每个"种子·代"大约需要 8 GPU 小时（gate）加 18 GPU 小时（ladder），合计约 26 GPU 小时。
   - 全量（120 个"种子·代"）约 3,000 GPU 小时；按约 2 美元/GPU 小时算，大约 6,000 美元，还不含模型 API 费用。
2. **GPU 上的不确定性**：即使固定随机种子，CUDA 里也有非确定性算子。选项 A 的"余量分离检验"可以兜住，另外尽量打开 `torch.use_deterministic_algorithms`。
3. **硬件差异**：如果题目带时间限制（比如"10 分钟内训练到 X"），换一种 GPU 难度就变了。需要用 `gpu_types` 固定型号，结果也只能在同型号上比较。
4. **镜像和权重**：evolver 改不了 Dockerfile，判分脚本也不能联网下载。CUDA、torch、数据集和模型权重都要预先打进镜像，最好用 `docker_image` 指定预构建镜像，否则一次构建就可能超过 600s 的 build 超时。
5. **超时**：agent 默认 120s 必须调大到 30 分钟以上，同时把"超时后整个候选作废"改成按 0 分算（`engine.py:469`）。
6. **"收紧算力预算"会成为最省事的变难方式**：和"抬阈值"一样需要限制，否则测到的主要是工程提速，而不是 ML 能力。

### 关于这台机器（朋友的 PC）
- `nvidia-smi` 显示有一张 **RTX 4070 SUPER（12GB）**，但 **docker 不在 PATH 里**。要在本机跑，需要先安装 Docker 和 nvidia-container-toolkit。
- 只有一张卡，所有容器只能一个接一个地跑。12GB 显存适合小 CNN、GPT-2 small 和 ≤1–3B 模型的 LoRA，7B 模型就比较勉强。
- 单卡 pilot 的建议：2 个种子、1 代、每次训练 ≤5 分钟、agent 超时 20 分钟、k=3，上限大约 24 GPU 小时；加上提前停止，实际大约 12–15 小时。
