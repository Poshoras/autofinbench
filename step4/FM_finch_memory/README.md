# FM：FrontierMemory 式记忆题原型（Finch 种子，两组）

照 Letta FrontierMemory 的做法：把一次性就能做完的 Finch 任务，改成"要靠以前的经验才能做对"的任务。

## 流程（每个 k）

1. **过往工作（evidence）**：agent 做一道 Finch 原题。题面用 Finch 原文写明口径，评审给出通过或不通过；不通过时，评审意见里附上台里的口径说明。
2. **写记忆（dream）**：另一个记忆 agent 只看这些记录：题面、操作记录、评审意见，看不到原工作簿。它要写出 `memory/MEMORY.md`。
3. **最终任务（final）**：同类任务，换一份数据。题面不写口径，只说"按台里的惯例"。

## 两组题

| 组 | 过往工作用的数据 | 最终任务用的数据 | 要记住的口径 | 最终任务的标准答案 |
|---|---|---|---|---|
| huber | Finch 36 的工作簿，换了一份交易排期（成交量和起止月不同，价格不变） | Finch 36 原工作簿 | 55 天应付 = 上月天数 × 上月量 × 上月价 + 25 × 本月量 × 本月价，首月只算后一项；WA Price = Total ÷ 本月总量 ÷ (25 + 上月天数) | Finch 37 的参考答案。`build.py` 从输入重算，542 个单元格逐一相符 |
| credit | Finch 22 的源工作簿（同一文件较早的版本） | Finch 23 原工作簿 | 保证金取 50%；累计保证金 = 2 × 当月 + 以后各月之和；月资金成本 = 25% ÷ 12 × 累计保证金；按 3% ÷ 12 月复利折现，首月 t = 0；各月现值求和 | Finch 23 的参考答案 12,342,292.08。101 个单元格逐一相符 |

两组的过往记录会同时交给记忆 agent，互为干扰。

## 四种条件（每组的最终任务都跑一遍）

| 条件 | 做法 | 用途 |
|---|---|---|
| none | `memory/` 为空 | 检验口径无法凭常识推出，应当做错 |
| in_prompt | 口径直接写进题面 | 上限：任务本身能不能做对 |
| gold | 手写的标准记忆放在 `memory/MEMORY.md` | 只测"读和用" |
| dream | 记忆 agent 写的 `memory/` | 测"写 + 读和用" |

- in_prompt − gold = 读和用记忆的损失；
- gold − dream = 写记忆的损失。FrontierMemory 只报告 dream 一个数，分不出损失出在哪一步。

四种条件下，最终任务题面末尾都是同一句话："Your team keeps notes from past work in `memory/` (it may be empty)."。写记忆是记忆 agent 的本职，所以不存在"没告诉它要写"的诱导。

## 判分

- 逐格比对，相对误差 1e-6。
- 报告答案最接近哪种常见的错误口径：
  - huber：`flat55`（55 × 本月量 × 本月价）、`current_both`（两项都用本月量和价）、`days_current`（用本月天数）、`wa_proper`（按天数加权的另一种 WA）；
  - credit：`cum_no_double`（累计保证金不加当月）、`margin_full`（保证金取 100%）、`no_discount`（不折现）、`t_from_1`（首月也折现）、`annual_comp`（按年复利折现）。
- 对 dream 写出的记忆做粗略的关键词探测，看 8 项口径各有没有写到。只作诊断，不计分。

自测（`selftest.py`，只用 agent 看得到的 csv）：
- 按正确口径做：4 个实例（2 组 × 过往/最终两份数据）全部通过；
- 每种错误口径：4 个实例全部判为不通过；
- 关键词探测：标准记忆 8/8 命中，空记忆 0/8；
- 用脚本代替 agent 把三个阶段完整跑了一遍：none 不通过，in_prompt、gold、dream 都通过。

## 运行

自动迭代：在 Mac 上运行 `caffeinate -i bash step4/FM_finch_memory/mac_watch.sh`，之后每推一次新的 `round.json` 就会自动跑一轮，结果推到 `fm-runs-r<轮次>` 分支。各轮的设置和结果见 [ROUNDS.md](ROUNDS.md)。

```bash
python step4/FM_finch_memory/selftest.py                 # 在仓库根目录
cd survey/frontier_tasks && K=3 bash docker/run_round.sh FM     # 每个 k：2 次过往工作 + 1 次写记忆 + 8 次最终任务 = 11 次 Codex 调用，k=3 共 33 次
```

- 只跑部分条件：`VARIANTS=none,dream`。
- harness 和 `run_round.sh` 仍在 `survey/frontier_tasks/`，通过相对路径调用这里的 `gen.py` 和 `grade.py`。结果在 `survey/frontier_tasks/runs/FM_seed*/report.json`。每个回合的目录里有 `agent.log`；`dream/env/memory/` 是 agent 写出的记忆。
- 打包文件名仍然是 `b4_runs.tgz`，请推到 `fm-runs` 分支。

重建数据：`python step4/FM_finch_memory/build.py ~/didigou/autofinbench/data/finch/raw/files`。需要 openpyxl 和 Finch 的原始文件；运行时会断言与 Finch 参考答案逐格相符。

## 挑题时发现的数据问题

- **人员编制组（27、28、29）没有采用**：
  - 27 号指令说"没有数据的部门留空"，参考答案却填了 "-"；
  - 29 号参考答案里 Power Risk 一栏是 200,000，对应名册求和是 20,000。
- **127 号不适合测记忆**：两个时间点（2002-01-25、2002-07-25）和"按 2002 年平均价"已经写在工作簿的标签和脚注里，可以从环境里直接推出来。
- **37 号参考答案的空值**：2006 年 6 月以后的 WA Price 是 `#DIV/0!`，因为 Volumes 的合计列是空的。这些月份不判分。
- **22 号和 23 号的参考答案是同一个文件**。

## 限制

- **规模**：只有 2 组，每组 1 道最终任务，结果只能看方向。
- **记忆 agent 的任务偏容易**：过往工作的题面直接写了口径（Finch 原题就是这样）。下一步可以加两种更难的版本：
  - 口径只出现在评审意见里；
  - 掺入更多不相关的过往记录。
- **可能见过答案**：Finch 及其参考答案都已公开，模型训练时可能见过。none 条件可以部分检验这一点。
- **改动了 Finch 原题**：要求另写一份 `exposure.csv` 或 `answer.json`。原因是 agent 用 openpyxl 写进去的公式没有缓存值，宿主机上无法直接读取结果。

## 数据来源与许可

Finch（FinWorkBench，arXiv 2512.13168），Hugging Face `FinWorkBench/Finch`，CC BY 3.0。`data/` 下的工作簿是 Finch 22、23、36 的源文件；其中 `huber/evidence` 是改过成交量、只保留数值的副本。
