# 金融领域公开的长对话数据：按 AdaMem 的形式找（2026-12-01）

目标：找现成的金融长对话数据，形式尽量接近 AdaMem-Bench，在上面做记忆写入实验。
标记：✅ 已下载并检查过数据；📄 只读了论文，没找到数据。

## 0. 参照物：AdaMem-Bench 长什么样

数据已公开（CC BY 4.0），见 [galaxyChen/AdaMem](https://github.com/galaxyChen/AdaMem) 的 `data/adamem_bench/`。✅

- **规模**：5 个故事，每个故事 6 个固定人物 × 10 周 × 每周 10 个会话，合计 100 个会话、100 道题。
  - 每个故事约 22 万字符，约 5.5 万 token。
- **会话**：用户和助手对话，约 8 轮。每个会话带日期、话题和焦点人物。
- **会话标注**：`golden_memories`，即这个会话里按该人物的记忆偏好应该记下的原子事实。干扰信息在 outline 里事先设计好。
- **题目**：每周 10 道。每道题带 `gold_answer`、`target_memory_refs`（指向哪个会话的哪条记忆）、`supersedes_chain`（被哪条新信息覆盖）和 `info_category`。
- **记忆偏好**：每个人物一条，例如"老板只记最终决定"。
- **领域**：通用职场和生活，**没有金融**。

所以"AdaMem 式"的数据要满足四点：
1. 多会话、按日期排列的长对话；
2. 每个会话有"该记什么"的标注；
3. 有干扰信息；
4. 有覆盖关系和配套题目。

## 1. 候选数据

| 数据 | 形式和规模 | 和 AdaMem 的对应（该记的 / 干扰 / 覆盖 / 题） | 金融含量 | 能否拿到 |
|---|---|---|---|---|
| **Conv-FinRe** ✅<br>已在 `step4/conv.jsonl` | 顾问和客户对话，后面加多位顾问的讨论。10 个真实用户 × 23 个交易日（2025-08-15 至 09-17）。每行是累积的，第 k 步包含之前全部历史；最后一步约 54 条消息，约 2.8 万字符，约 7k token | 无 / 无 / 无标注，但用户偏好会漂移（例：User_3 从 TSLA 转到 SPG）/ 每步有 `user_choice` 和效用、安全、动量三种排名 | 高：真实用户的选股选择，加真实行情 | 本地已有。HF 上现在需要申请（gated），许可证未声明，只能做研究用 |
| **GroupMemBench · Finance** ✅ | 6 个项目频道（合规、反洗钱、资金系统、财报自动化等），**3 万条消息**，2025-06-19 至 07-28，7 种角色，多人群聊。约 1,300 万字符 | 有 `is_decision_point` / 有 `is_noise`（1,535 条）/ 有 66 次决策变更 / 214 题，其中 knowledge_update 32 题 | 中低：金融机构里的项目管理聊天，数字很少 | 公开，CC BY 4.0（[HF](https://huggingface.co/datasets/kimperyang/GroupMemBench)，题目在 [GitHub](https://github.com/UCSB-NLP-Chang/GroupMemBench)） |
| **UtilMem**，金融和 10-K 部分 ✅ | 用户和助手对话。100 个实例，每个约 75 个会话、约 49 万字符，混合 5 个领域。其中金融会话 1,038 个（Reddit 个人理财，2 轮），10-K 会话 1,437 个 | 有 gt/noise 会话标签 / 有 / 无覆盖标注 / 开放式综合题，LLM 评分 | 中：个人理财问答，以及 10-K 解读 | 公开（[HF KrisQ/utilmem](https://huggingface.co/datasets/KrisQ/utilmem)），许可证未声明 |
| **FinLifeBench**（2609.01198）📄 | 银行 App 对话。20 个客户 × 300 个会话（每个 8 轮），共 6,000 个会话，**韩语**，由 Claude Sonnet 5 生成 | 有：34 项财务状态，在 20 个检查点给出 current / historical / stale，并附证据会话 / 有难负例、撤回 / 有完整修订历史 / 是重建任务，不是问答 | 高：收入、房租、贷款、账户等 | 论文说以 CC BY 4.0 发布，但 HF 和 GitHub 上都没找到 |
| **FinPerMA**（2608.04095，通义点金）📄 | 投资者和顾问的多会话对话，加 2020–2026 年带日期的事件。276 个人设，2,994 题 | 有 `preference_deltas` / 有干扰检查点 / 有 Post-Shock 检查点 / 有选择题和开放题 | 高：中国市场的投资者画像 | 论文说已发布，但没找到网址 |

还有一类真实长对话，但完全没有标注：
- 同一公司多个季度的业绩会文字稿，例如 [sp500_earnings_transcripts](https://huggingface.co/datasets/vessel888/sp500_earnings_transcripts)，685 家公司、3.3 万份。
- Enron 邮件，也就是 Finch 的数据来源。

用这类数据要我们自己补"该记什么、什么被覆盖"的标注。

## 2. 结论

- **没有一份公开的金融数据完整具备 AdaMem 的四要素。** 形式最像的是 FinLifeBench 和 FinPerMA，但都拿不到。
- 现在能拿到的里面：
  - **GroupMemBench-Finance 标注最全，长度也够**：3 万条消息塞不进上下文，所以写入真的是瓶颈。但它的金融味淡。
  - **Conv-FinRe 金融味最浓**，而且是真实用户。但它太短，约 7k token 一次就能全读完，写入不会成为瓶颈；也没有"该记什么"的标注。
- **可选路线**（待你定）：
  1. **直接在 GroupMemBench-Finance 上做**：按 AdaMem 的方式，逐会话写记忆，再答它的 214 道题。
  2. **用 AdaMem 自己的生成管线（`prepare_data.py`）换成金融人物**：例如把 Conv-FinRe 的 10 个真实用户画像和选择作为种子，生成 10 周 × 10 个会话。这是照抄 AdaMem，不是另起框架。
  3. **写信向 FinLifeBench、FinPerMA 作者要数据**：这两份和目标最贴近。
