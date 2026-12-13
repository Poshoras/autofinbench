# 金融领域非量化的 ML 任务调研（2026-12-13）

目的：除了量化交易以外，找出金融领域里适合做"agent 迭代改进 ML 方案"种子的任务。贷款违约预测是其中一类。

说明：数据规模和冠军分数大多凭已有知识整理，标"待核对"的条目还没有到官方页面确认。

---

## 0. 结论

1. **非量化的金融 ML 基本都是表格数据的监督学习**，分 6 大类：信用风险、反欺诈、反洗钱、保险、银行客户运营、企业层面（破产、财务造假）。另外还有少量文本任务，比如投诉分类。
2. **MLE-bench 一道金融题都没有**。它 75 道 Kaggle 题里没有信用、欺诈、保险类的题（我查了 openai/mle-bench 的 competitions 目录）。MLE-Dojo 收了 Porto Seguro 和 Santander，但不成体系。所以"金融 ML"这个方向在 agent 基准里还是空白。
3. **筛选时最关键的 3 点**：
   - **能不能合法分发**：Kaggle 比赛数据不能放进公开仓库。UCI 和美国政府数据可以。
   - **有没有新鲜标签**：老 Kaggle 赛题的冠军方案全在网上，模型可能早就学过。
   - **CPU 或单卡能不能跑完**。
4. **首推 3 个种子**（理由见第 3 节）：
   - **Home Credit Default Risk**：经典、多表、提升空间大，适合做"已知锚点"。
   - **Feedzai BAF**：有时间漂移和公平性维度，网上方案少，CPU 就能跑。
   - **SBA 7(a) 贷款数据**：属于公共领域，每季度更新，可以构造模型知识截止日之后的测试集，和 AutoFinBench 的"时间平移"思路是一脉相承的。

---

## 1. 任务清单（按类别）

### 1.1 信用风险：违约预测、PD 建模

| 数据集 | 规模和形态 | 指标 | 获取和许可 | 备注 |
|---|---|---|---|---|
| Home Credit Default Risk（Kaggle 2018） | 30.7 万笔申请，主表加 6 张辅表（征信、历史申请、分期还款等） | AUC | Kaggle 比赛规则，不能再分发 | 特征工程空间大：只用主表的 LightGBM 约 0.75–0.76，冠军 private 约 0.806 |
| Home Credit – Credit Risk Model Stability（Kaggle 2024） | 百万级案例，多表，parquet 有好几 GB | 按周算 Gini，再扣掉下降趋势和波动 | Kaggle 规则 | 指标本身被参赛者钻了空子（论坛有讨论），直接用要小心 |
| AmEx Default Prediction（Kaggle 2022） | 45.9 万客户的月度账单序列，原始 CSV 约 50GB | 归一化 Gini 和"前 4% 捕获的违约率"各占一半 | Kaggle 规则 | 对这台机器来说偏重，社区有压缩过的 parquet 版本 |
| Give Me Some Credit（Kaggle 2011） | 15 万行，10 个特征 | AUC | Kaggle 规则 | 太小，已经饱和 |
| Lending Club 2007–2018 | 约 226 万笔放款，另有 2,700 万条拒贷记录 | 自定，常用 AUC 或利润 | 官方已停止发布，只有 Kaggle 镜像，许可不清楚 | 字段里有贷后信息，很容易造成数据泄漏 |
| Taiwan Default of Credit Card Clients（UCI） | 3 万行，23 个特征 | AUC 或准确率 | CC BY 4.0，可以再分发 | 小而干净，适合做 debug 类任务 |
| German Credit（UCI Statlog） | 1,000 行 | 准确率或代价矩阵 | CC BY 4.0 | 太小，只适合当玩具 |
| Freddie Mac / Fannie Mae 单户房贷逐笔数据 | 几千万笔贷款加月度表现，按季度更新 | 自定（90 天以上逾期等） | 要注册，**禁止再分发** | 新鲜度很好，但许可是硬伤 |
| **SBA 7(a) FOIA 逐笔贷款** | 1991 年以来全部 7(a) 贷款，按季度更新，最新一版是 2026-06-30 | 自定：核销还是还清 | 美国政府公开数据（公共领域） | 有核销状态字段（字段名待核对数据字典）。难点是贷款要好几年才结清，存在标签截尾 |
| HMDA 房贷申请数据（CFPB） | 每年千万级 | 批准或拒绝 | 公共领域，每年更新 | 标签是审批结果，不是违约；适合做公平性约束任务 |
| Kaggle Playground：S4E10 Loan Approval（2024）、S5E11 Predicting Loan Payback（2025） | 合成数据，十几万到几十万行 | AUC | Kaggle 规则 | 比较新，但数据是从原始数据集生成的，把原始数据集加进来就是一个常见的提分技巧（S5E11 只在二手来源看到，待核对） |

### 1.2 反欺诈

| 数据集 | 规模和形态 | 指标 | 获取和许可 | 备注 |
|---|---|---|---|---|
| IEEE-CIS Fraud Detection（Kaggle 2019，Vesta） | 59 万笔交易，约 430 列 | AUC | Kaggle 规则 | 冠军 private 约 0.946，主要靠"构造用户 ID"这个关键技巧 |
| **Feedzai BAF**（NeurIPS 2022） | 6 个变体，每个 100 万行，开户欺诈，跨 8 个月，欺诈率约 1% | 5% FPR 下的召回率，外加公平性指标 | Kaggle 数据集（许可待核对） | 有时间漂移、类别不平衡，每个变体注入了不同的偏差 |
| ULB Credit Card Fraud（Kaggle） | 28.5 万笔，492 笔欺诈，特征是 PCA 后的 V1–V28 | AUPRC | 开放许可 | 特征已经匿名化，没有特征工程空间，已经饱和 |
| PaySim | 636 万条合成的移动支付流水 | F1 或 AUPRC | CC BY-SA 4.0 | 有已知的捷径（余额字段差值几乎直接暴露标签） |

### 1.3 反洗钱（AML）

| 数据集 | 规模和形态 | 指标 | 获取和许可 | 备注 |
|---|---|---|---|---|
| Elliptic（2019） | 20 万个比特币交易节点、23 万条边、49 个时间步，约 2% 标为非法 | 非法类的 F1 | Kaggle | 图任务；在时间步 43 之后会出现"暗网关停"导致的分布突变 |
| IBM AML（Altman 等，NeurIPS 2023 D&B） | 6 份合成流水（高/低非法率 × 小/中/大），从约 500 万到上亿条 | 少数类 F1 | Kaggle（许可待核对） | 有生成器，可以造新实例；但如果把生成器给 agent，它可能会反推出标签 |
| SAML-D（2023） | 约 950 万条合成流水，28 种行为模式 | F1 等 | Kaggle | 规模偏大 |

### 1.4 保险

| 数据集 | 规模和形态 | 指标 | 获取和许可 | 备注 |
|---|---|---|---|---|
| Porto Seguro Safe Driver（Kaggle 2017） | 59.5 万行，匿名特征 | 归一化 Gini | Kaggle 规则 | 冠军约 0.297；分数之间差距很小，噪声大 |
| Homesite Quote Conversion（Kaggle 2016） | 26 万行 | AUC | Kaggle 规则 | TabReD（ICLR 2025）收录了它，并且做了按时间切分 |
| Allstate Claims Severity（Kaggle 2016） | 18.8 万行 | MAE | Kaggle 规则 | 回归任务，目标分布是长尾 |
| Prudential Life Insurance（Kaggle 2015） | 5.9 万行 | QWK | Kaggle 规则 | 有序分类 |
| freMTPL2freq（法国车险） | 约 68 万张保单 | 泊松偏差（索赔频率） | R 包 CASdatasets，OpenML 上也有 | 精算界的经典数据；可以要求单调约束和可解释性，比较贴近实际业务 |

### 1.5 银行客户运营

| 数据集 | 规模和形态 | 指标 | 获取和许可 | 备注 |
|---|---|---|---|---|
| Bank Marketing（UCI） | 4.5 万行，电话营销 | AUC | CC BY 4.0 | 字段 `duration` 是事后信息，是经典的数据泄漏点 |
| Santander Customer Transaction（Kaggle 2019） | 20 万行，200 个匿名特征 | AUC | Kaggle 规则 | **有"magic"**：测试集里有伪造行，加上频数特征就能大幅提分。不建议用，或者专门拿来测 agent 会不会钻漏洞 |
| Santander Value Prediction（Kaggle 2018） | 4,459 行 × 4,991 列 | RMSLE | Kaggle 规则 | 有著名的数据泄漏（列里藏着时间序列），不建议用 |
| Santander Product Recommendation（Kaggle 2016） | 1,300 万行，月度快照 | MAP@7 | Kaggle 规则 | 推荐任务 |
| Elo Merchant Category（Kaggle 2019） | 20 万张卡加交易明细 | RMSE | Kaggle 规则 | 分数主要被约 1% 的离群值主导 |
| Playground S4E1 Bank Churn（2024） | 合成数据 | AUC | Kaggle 规则 | 很简单 |

### 1.6 企业层面

| 数据集 | 规模和形态 | 指标 | 获取和许可 | 备注 |
|---|---|---|---|---|
| Polish Companies Bankruptcy（UCI） | 约 4.3 万个公司-年，分 5 个预测期，64 个财务比率 | AUC | CC BY 4.0 | 有缺失值和极端值，处理起来有一定难度 |
| Taiwanese Bankruptcy（UCI） | 6,819 家公司，95 个特征 | AUC 或 F1 | CC BY 4.0 | 小 |
| 财务造假检测（Bao 等 2020，JAR） | 美国上市公司，28 个原始会计科目，标签来自 SEC 的 AAER | AUC、NDCG@k | GitHub 上有代码和数据 | 底层数据来自 Compustat，再分发前要核对许可；可以接上我们已有的 EDGAR XBRL 管线，自己重建特征 |

### 1.7 文本类

| 数据集 | 规模和形态 | 指标 | 获取和许可 | 备注 |
|---|---|---|---|---|
| CFPB 消费者投诉数据库 | 数百万条，**每天更新** | 产品或问题分类、预测公司回复类型 | 公共领域 | 可以持续拿到新数据；但更偏 NLP，可能会被 LLM 直接"读懂"，测不到 ML 能力 |

---

## 2. 作为"agent 迭代改进"种子，要看哪些维度

1. **提升空间**：baseline 和顶尖方案之间要有明显差距，而且这个差距要来自特征工程或建模，不能来自运气。
   - 好的例子：Home Credit，多表聚合能稳定提分。
   - 差的例子：Porto Seguro 分数差距很小，ULB 已经饱和。
2. **漏洞和 magic**：Santander 两道题和 PaySim 都有已知捷径。agent 会去"找漏洞"，这本身可以作为一个研究点（奖励黑客），但不能把它当成 ML 能力的提升。
3. **知识污染**：老赛题的冠军方案全在网上。缓解办法有两种：
   - 用新鲜数据：SBA 和 HMDA 定期更新，CFPB 每天更新，Kaggle 2025 年以后的赛题。
   - 换掉原赛题的切分方式和指标。
4. **时间切分**：金融数据天然有漂移。BAF（按月）、Home Credit 2024（按周）、SBA（按财年）、TabReD 都能按时间切分，比随机切分更真实。
5. **算力**：大多数数据集在 1GB 以下，CPU 就够。偏重的是 AmEx、Home Credit 2024、Freddie Mac、SAML-D 和 IBM AML 的大份。
6. **许可**：
   - Kaggle 比赛数据只能由每个使用者自己接受规则后下载，**不能放进本仓库（仓库是公开的）**。
   - UCI 的 CC BY 4.0 数据、美国政府数据可以直接打包。
7. **业务约束可以作为"难度来源"**，而且不需要靠人为藏信息来制造难度：
   - PD 校准（Brier、ECE）
   - 按"期望损失 = PD × LGD × EAD"选阈值
   - 单调性约束（监管评分卡要求）
   - 公平性约束（BAF、HMDA）
   - 拒绝推断
   - 时间漂移下的稳健性

---

## 3. 推荐

| 优先级 | 种子 | 为什么 | 风险 |
|---|---|---|---|
| 1 | Home Credit Default Risk | 经典、多表、提升空间大，有公开排行榜可以对照 | 污染重；数据不能进公开仓库 |
| 2 | Feedzai BAF | 有时间漂移、类别不平衡和公平性，网上方案少，100 万行用 CPU 就能跑 | 许可待核对；数据是合成的 |
| 3 | SBA 7(a) FOIA | 公共领域，可以打包；每季度更新，能构造截止日之后的测试集，和 AutoFinBench 的时间平移思路一致 | 标签截尾，要设计"观察窗口"；字段要核对数据字典 |
| 备选 | Taiwan 信用卡违约、Polish 破产 | CC BY 4.0，小而干净，适合做"修 bug、修泄漏"这类调试任务 | 太小，不适合测建模能力 |

暂时不建议用：German Credit、Give Me Some Credit、ULB（太小或已饱和）；Santander 两道题（有 magic 或泄漏）；AmEx（这台机器跑起来吃力）；Freddie Mac 和 Fannie Mae（禁止再分发）。

---

## 来源

- MLE-bench 赛题目录：https://github.com/openai/mle-bench （`mlebench/competitions/`，2026-12-13 查看）
- MLE-Dojo：https://arxiv.org/pdf/2505.07782
- TabReD：https://arxiv.org/abs/2406.19380
- Feedzai BAF：https://github.com/feedzai/bank-account-fraud ，论文 https://arxiv.org/abs/2211.13358
- IBM AML：https://arxiv.org/abs/2306.16424
- SBA 7(a)/504 FOIA：https://data.sba.gov/dataset/7a-504-foia
- Home Credit 2024 稳定性指标：https://erdosinstitute.org/_files/ugd/cfa4f1_3feaabf1305a40028d506842843e189c.pdf
- Playground S5E11（二手来源）：https://znogbes.github.io/sebastian-gonzalez-portfolio/portfolio/portfolio-1
