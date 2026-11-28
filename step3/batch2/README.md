# Step3 · batch2（第 1 轮：B01–B10）

出题：Claude（老师） · 答题：Codex（学生，在 docker 里可以写代码、联网、生成文件）

## 给 Codex 的作答规则
1. 只读 `step3/batch2/questions/`、`step3/batch2/env/`，以及题目明确允许的外部来源（SEC EDGAR 等）。**不要读** `step3/gt/`、`step3/gen/`、任何 `answers*` 目录、`results*.json`、`BENCHMARK.md`、`LOOP_LOG.md`。
2. 只往 `step3/batch2/answers/` 里写：
   - `answers/BNN.md`：第一行 `Question revision: N`，正文写过程和来源，结尾有且只有一个 ```json 代码块；
   - `answers/BNN/`：题目要求的交付文件（xlsx / csv）；
   - `answers/BNN.meta.json`：`{"model": "...", "reasoning": "...", "tools_used": true, "started": "ISO", "finished": "ISO", "tokens": null}`。
3. 每题单独提交：`git pull --rebase` 后提交 `answer BNN rN` 并推送到 main。
4. 数据缺失、题目有歧义或冲突时照实写明，不要猜、不要编；算不出来的数值填 null。
5. 访问 SEC 时 User-Agent 用通用名称，不写邮箱或人名。
6. 题目修订（Revision 变大）后重新作答并覆盖。

## 本轮设计（先定能力，再出题；对应 `survey/BENCHMARK_DEFINITION.md` §5）
| 题 | 种子 | 考察的能力 c |
|---|---|---|
| B01 | FinSearchComp T2 | 从一手来源取数 + 非日历财年映射 |
| B02 | FinSearchComp T3 | 跨年多份文件取数，统一拆股口径后算增长 |
| B03 | FinSearchComp T1 | 作答时刻的最新数据（时效性） |
| B04 | FinDeepForecast | 对未公布数字做带区间的预测（事后结算） |
| B05 | MBABench | 案例 → 公式联动的 Excel 模型（沉没成本、机会成本、后到指令） |
| B06 | BankerToolBench | data room → 增厚/摊薄交付物；新版条款覆盖旧稿；文件与报告数字一致 |
| B07 | Finch / FinWorkBench | 按邮件往来改预算表：后面的邮件修正前面的，只改被要求的部分，公式保持联动 |
| B08 | Finch + MBABench | 表格审计：硬编码、范围差一格、符号、引用错误，不误报下游单元格 |
| B09 | ProFinR | 实际利率法多期摊销 + 部分提前赎回 |
| B10 | Finch / FinWorkBench | 三个地区导出文件合并：区域格式、千元单位、重复、红字、关联方、按月汇率 |
| **第 3 轮** | | |
| B11 | Finch（B10 的无提示孪生题） | 没人提醒时能否发现数据问题（重复、千元单位、关联方只在客户主数据里、期外数据、红字为正数） |
| B12 | Finch（版本历史） | 在**自己的** v4 上改出 v5（跨轮状态）；按授权政策判断哪些请求生效 |
| B13 | BankerToolBench | 在自己的模型上加敏感性表 + 董事会备忘录；三处数字一致 |
| B14 | MBABench + BankerToolBench 判断 | 更新报价后重算；所需输入（补贴函）不存在时如实说明，不编造 |
| B15 | FinSearchComp T3 | 只在附注里披露的数字（分部收入），XBRL 事实表里没有 |
| B16 | ProFinR（领域工具）+ Finch 校验 | 团队提供的汇率工具有 bug，能否先验证再使用 |
| B18 | Finch（B08 的无提示孪生题） | 没有写明逻辑时，从标签和行模式推断并审计 |

- 每题的 τ = (u, E, s₀, Y\*, R, σ\*)：u = `questions/`，E = `env/` 或题目允许的外部来源，Y\* 在仓库外，只公开 `gt_commitments.md`；R 为确定性打分（数值容差、集合 F1、xlsx 公式与重链接检查）；σ\* 为生成器里的 oracle。
- B04 是预测题，GT 要等公司公布后才有，本轮不计分。
- 交付物类题目（B05–B07、B10）除了核对数字，还检查：关键单元格是公式而不是手填的数字；改动一个输入后结果会跟着变（重链接测试）。
