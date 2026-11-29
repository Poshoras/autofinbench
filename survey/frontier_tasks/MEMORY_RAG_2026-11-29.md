# 评测方管理的记忆：仿照 FinPerMA 加入 RAG 等配置（2026-11-29）

FinPerMA（arXiv 2608.04095）的记忆完全由评测方管理：整段历史直接给，或者用 BM25、BGE-M3 检索，或者用 mem0、MemOS、Memobase。模型只在被提问时读。我们前几轮只测了"agent 自己写 notes/"这一种配置，而且发现它几乎从不主动写。这一轮把评测方管理的记忆也加进来，在同一批题上比较"读"和"写"。

## 配置（`harness.py --memory`，实现见 `memory.py`）
前面几个月按原版只跑一次。最后一个月从同一个起点复制成几份，每份用一种配置：

| 配置 | 最后一个月 agent 能拿到什么 | 对应 FinPerMA | 要 agent 主动做什么 |
|---|---|---|---|
| （原版，batch6–8 已有） | 只有它自己写的 notes/，实际上是空的 | 不对应 | 主动写 |
| full_context | `history/` 里有之前所有会话的文件，以及它当时的回复；题面提示了这个目录 | full_context | 主动去读 |
| rag | 用最后一个月的题面作为检索词，BM25 取前 8 块，自动拼进提示词 | naive_rag | 不需要 |
| rag_tool | 一个检索工具 `recall.py "查询"`，题面提示了它的存在 | 不对应 | 主动去查 |

- **记忆库的内容**：之前每次会话 env/ 里的所有文本文件，既有输入材料，也有 agent 自己的产出；再加上 agent 的回复，相当于 FinPerMA 里的对话轮次。按空行切块，CSV 和 JSON 每 12 行一块，每块最多 700 个字符，去掉完全重复的块。
- **记忆库放在宿主机上**：检索服务也跑在宿主机，所有查询都记日志（`recall.log`）。
- **检索有效性**（`memory_selftest.py`，10 个种子）：H1 的 Birch 90% 规则、R1 的两条限制、MEM1 的美分教训、MEM2 的两封 CFO 邮件，**都在前 8 块里（10/10）**。前 5 块不够：MEM2 的更新邮件只有 1/10 进入。所以 rag 失败时可以归因到"拿到了却没用"，而不是"没检索到"。
- **时间顺序的考验**：MEM2 的 rag 版会同时检索到旧上限和新上限两封邮件，agent 需要按日期选新的。这对应 FinPerMA 的 temporal misalignment。

## 怎么读结果
- rag 对：说明给了相关记忆它就会用，缺陷完全在"写"这一端。
- full_context 或 rag_tool 对、原版错：说明记忆放在那里、提示它可以用时，它会主动去读和查，只是不会主动去写。
- rag_tool 的查询日志：看它查了几次、查的是什么。

## 运行
`K=3 MEMORY=full_context,rag,rag_tool SANDBOX=danger-full-access bash docker/run_round.sh H1 R1 MEM1 MEM2`
每个 k：H1 2+3、R1 1+3、MEM1 1+3、MEM2 2+3，共 18 个回合；k=3 一共 54 个回合。
