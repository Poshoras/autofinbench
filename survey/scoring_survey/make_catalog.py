"""Builds catalog.csv (one row per benchmark). Facts checked 2026-12-21/22 against papers, HF API and GitHub API.
tier: A = items+rubric(+weights)+grader public, permissive, no train ban; B = public but marked eval-only / canary-do-not-train;
      C = only reference answers / partial; D = sample only or private; T = built for training (rubric reward data)."""
import csv
H=['name','arxiv','domain','granularity','item_aggregation','benchmark_or_trial_aggregation','judge','what_is_public','public_size','license','training_restriction','links','tier']
R=[
# ---------- rubric benchmarks, general / expert ----------
['HealthBench','2505.08775','医疗','L3 每题专属清单(均11.4条, 30.7%为扣分项, 分值-10..10)','Σ命中分值/Σ正分值, 单题可为负','全卷平均后截到[0,1]; 按主题/轴分组; worst-at-k','GPT-4.1 单评委; 另有医师 meta-eval','题+清单+分值+评分代码+29,511条医师标注(meta-eval)','5,000 (+Hard 1,000, Consensus)','MIT','未见禁训声明','hf:openai/healthbench; gh:openai/simple-evals(2025-07起停更但保留HealthBench实现)','A'],
['HealthBench Professional','-','医疗','L3 清单(均2.2条)','同HealthBench','同上','LLM','题+清单+医生答案','525','MIT','要求勿公开样例; canary; 保留私有留出集','hf:openai/healthbench-professional','B'],
['PRBench','2511.11562','金融/法律','L3 清单(金融均16.4条; 6档权重; 6.0%扣分项)','Σw·命中/Σ正w(另给min-normalized变体)','全卷平均后截[0,1]; Hard子集','o4-mini 单评委','题+清单+权重+评分代码','金融600(+hard300)/法律500(+hard250)','CC-BY-4.0(代码MIT)','有canary字段, 未写禁训; 已有RL论文用作训练(2609.33467, RAR²)','hf:ScaleAI/PRBench; gh:scaleapi/PRBench','A'],
['ResearchRubrics','2511.07685','深度研究','L3 清单(均25.7条); 每条三档 1/0.5/0; |w|≥4为必选(占43%)','Σw·m/Σ正w','平均; 必选/可选分开报失败率','LLM','题+清单+权重+代码','101','MIT','无','hf:ScaleAI/researchrubrics; gh:scaleapi/researchrubrics','A'],
['ProfBench','2510.18941','化学/物理/金融/咨询','L3 清单(均29.1条; 权重1-4)','加权满足率','平均; 评委榜=Macro-F1−偏差','GPT-OSS-120B','题+清单+3个模型答案的逐条人工判定(可校验评委)','40','NVIDIA自有许可(README称可商用); 代码MIT','无','hf:nvidia/ProfBench; gh:NVlabs/ProfBench','A'],
['$OneMillion-Bench','2603.07980','金融/法律/医疗/工业/科学','L3 清单(金融均18.8条; 权重-20..10; 22%扣分项)','Σs/Σ正w, 每题先截[0,1]','Expert Score平均; Pass Rate(≥0.7); 经济价值=Σ$·1[≥0.7]','LLM 一次调用判全部条目','题+清单+权重+$价值+代码','400(每领域80)','Apache-2.0','无','hf:OneMillionBench/OneMillion-Bench; gh:humanlaya/OneMillion-Bench','A'],
['WildBench','2406.04770','通用对话','L3 每题checklist(均11.4条, 不加权), 评委读清单后整体打分','WB-Score: 1-10 → (S−5)×2; WB-Reward: 对3个基线 ±100/±50/0','平均; 长度惩罚(赢家明显更长时"略胜"改平局)','GPT-4-turbo 等','题+checklist+代码','1,024(v2) + 256(v2-hard)','HF未标; 代码Apache-2.0','无','hf:allenai/WildBench; gh:allenai/WildBench','A'],
['BiGGen-Bench','2406.05761','通用(9能力77任务)','L3 每题专属1-5分评分标准+参考答案','单个Likert分','平均','Prometheus 等评委LM','题+评分标准+参考答案+各模型结果','765','CC-BY-SA-4.0','无','hf:prometheus-eval/BiGGen-Bench','A'],
['InFoBench','2401.03601','指令遵循','L3 分解成是/否小问题','DRFR=满足的小问题数/总数','平均','GPT-4','题+小问题','500','MIT','无','hf:kqsong/InFoBench','A'],
['FollowBench','2310.20410','指令遵循','L3 多级约束(1-5级)','HSR=约束全满足; SSR=平均满足比例; CSL=连续满足的级数','平均','规则+GPT-4','题+约束','944条(英文, 含1-5级; 另有中文版)','Apache-2.0','无','hf:YuxinJiang/FollowBench','A'],
['IFEval','2311.07911','指令遵循','L3 可程序验证的指令(25类)','prompt级=全部指令都满足; 指令级=逐条','strict/loose两种','规则代码','题+验证代码','541','Apache-2.0','无','hf:google/IFEval','A'],
['AdvancedIF','2511.10507','指令遵循','L3 专家清单(均7.6条)','全部条目TRUE才算1','平均(按类别)','LLM','题+清单','1,645','CC-BY-NC-4.0','非商用','hf:facebook/AdvancedIF; gh:facebookresearch/AdvancedIF','A'],
['MultiChallenge','2501.17399','多轮对话','每题1个是/否问题','通过/不通过','按4个轴平均','LLM','对话+判定问题','266','CC-BY-4.0','无','hf:ScaleAI/MultiChallenge','A'],
['ResearchQA','2509.00496','学术问答','L3 清单(均7.4条, 不加权)','覆盖率','平均','LLM','题+清单','21,414(full)/3,750 test','MIT(GitHub未标)','无','hf:realliyifei/ResearchQA','A'],
['DeepResearch Bench (RACE/FACT)','2506.11763','深度研究','L2 4维(全面/深度/指令/可读)+动态生成的条目和权重','维度权×条目权 → S_int; 最终=S_tgt/(S_tgt+S_ref)(相对参考报告)','平均; FACT另报引用准确率/有效引用数','Gemini 等','任务+参考报告+人工RACE标注','100','Apache-2.0','无','hf:muset-ai/DeepResearch-Bench-Dataset; gh:Ayanami0730/deep_research_bench','A'],
['DeepResearch Bench II','2601.08536','深度研究','L4 内容型二元rubric(信息召回/分析/呈现)','通过比例; 引用被屏蔽文献记−1','按维度平均','LLM','任务+rubric+各系统报告','132任务/9,430条','Apache-2.0','无','hf:muset-ai/DeepResearch-Bench-II-Dataset; gh:imlrz/DeepResearch-Bench-II','A'],
['LiveResearchBench','2510.14240','深度研究','L2/L3 checklist + 多维(覆盖/呈现/引用/一致性)','分维度','平均','LLM','题+checklist','80题(含checklist 543条)','HF未标','需登录同意','hf:Salesforce/LiveResearchBench','A'],
['Mind2Web 2','2506.21506','智能体搜索','L3/L5 rubric树(均~50节点); 叶节点0/1','先门控后平均: 关键子节点有一个不过→父节点0; 顺序节点前一步失败则后面不判','Partial Completion(根节点均分)+Success Rate(根=1)','Agent-as-judge(每任务一个评测脚本)','任务+评测脚本','130','CC-BY-4.0(需登录同意); 代码MIT','无','hf:osunlp/Mind2Web-2; gh:OSU-NLP-Group/Mind2Web-2','A'],
['PaperBench','2504.01848','复现论文','L5 层级树(8,316个叶子); 叶节点0/1','父=子节点加权平均, 递归到根','平均复现分','o3-mini 等评委','论文+rubric树+代码','20篇','MIT','无','gh:openai/frontier-evals; hf:josancamon/paperbench(第三方镜像)','A'],
['TheAgentCompany','2412.14161','办公智能体','L5 检查点(每个有分值)+环境状态','S=0.5×检查点得分比例+0.5×是否全部完成','平均; 另报完成率','程序检查+少量LLM','任务+评测器+环境','175','MIT','无','gh:TheAgentCompany/TheAgentCompany','A'],
['τ-bench / τ²-bench','2406.12045 / 2506.07982','客服智能体','L6 数据库终态与目标一致(+必要输出)','全对=1, 否则0','pass^k=k次独立运行全部成功的概率','程序','域数据库+政策+任务','零售/航空/电信等','MIT','无','gh:sierra-research/tau2-bench; hf:HuggingFaceH4/tau2-bench-data','A'],
['SWE-bench Verified','2310.06770','代码','L6 单元测试','所有指定测试通过=1','解决率','程序','题+测试','500','见HF卡','无','hf:SWE-bench/SWE-bench_Verified','A'],
['WideSearch','2508.07999','广度搜索','L4 表格逐格比对','整表全对=成功; 另报行级/格级F1','平均','规则+LLM对齐','题+标准表格','200','其他(自定义)','无','hf:ByteDance-Seed/WideSearch','A'],
['FActScore / LongFact-SAFE','2305.14251 / 2403.18802','事实性长文','L4 原子事实','被支持的原子事实比例(SAFE: F1@K)','平均','检索+LLM','代码+提示','-','MIT/Apache','无','gh:shmsw25/FActScore; gh:google-deepmind/long-form-factuality','A'],
['SimpleQA / SimpleQA Verified','2411.04368 / 2509.07968','短事实问答','L0 对/错/未作答','F-score=总正确率与"作答时正确率"的调和平均','平均','GPT-4 判卷提示','题+答案+判卷代码','4,326 / 1,000','MIT','无','hf:basicv8vc/SimpleQA; hf:google/simpleqa-verified','A'],
['HLE','2501.14249','难题','L0 最终答案','准确率+校准误差','平均','LLM判卷','题+答案','2,500','MIT(需登录同意)','不要把题目放到网上(canary)','hf:cais/hle','A'],
['Arena-Hard-Auto','2406.11939','通用对话','L1 与基线模型两两比较(5档)','BT模型 → 对基线胜率; 可加风格控制','bootstrap置信区间','GPT-4/Gemini评委','题+基线答案+代码','500(v0.1)','Apache-2.0','无','hf:lmarena-ai/arena-hard-auto; gh:lmarena/arena-hard-auto','A'],
['AlpacaEval 2.0 LC','2404.04475','通用对话','L1 与基线两两比较','回归去掉长度影响后的胜率(LC)','平均','GPT-4-turbo','题+基线+代码(含刷分实验 df_gamed.csv)','805','数据CC-BY-NC; 代码Apache-2.0','非商用','hf:tatsu-lab/alpaca_eval; gh:tatsu-lab/alpaca_eval','A'],
['MT-Bench','2306.05685','通用对话','L1 1-10整体打分或两两比较','单分/胜率','平均','GPT-4','题+人工判断数据','80题; 3,355条人工判断','CC-BY-4.0','无','hf:lmsys/mt_bench_human_judgments','A'],
['GDPval','2510.04374','44种职业交付物','L1 专家盲评两两比较(对人类专家交付物)','胜或平的比例','平均','行业专家; 实验性自动评分器','220题gold子集+参考文件','220','HF未标','canary','hf:openai/gdpval','B'],
# ---------- finance ----------
['Vals Finance Agent Benchmark v1','2508.00828','金融(SEC文件)','L3 要点(均4.8条)+"矛盾检测"一条','全部要点命中且无矛盾才算对(合取)','准确率','LLM','公开验证集50题+代码','50 / 537(150申请可得, 337完全私有)','CC-BY-4.0; 代码MIT','私有测试集防污染','hf:vals-ai/finance_agent_benchmark; gh:vals-ai/finance-agent','A'],
['Vals Finance Agent v2','-','金融(SEC文件)','L3 要点(均8.9条, severity 1-3)','按severity加权','准确率','LLM','公开27题+代码','27','HF未标; 代码MIT','私有测试集','hf:vals-ai/finance_agent; gh:vals-ai/finance-agent-v2','A'],
['FinSearchComp','2509.13160','金融搜索','L0 参考答案+允许误差(如1%)','对/错','准确率(按任务类型)','LLM判卷(提示随数据给)','题+答案+判卷提示','635','CC-BY-4.0','无','hf:ByteSeedXpert/FinSearchComp','C'],
['FrontierFinance (Samaya)','2608.11683','金融研究','L3 清单(均52.5条; 必选/补充标签)','满足比例(二元)','宏平均; R_all与R_must-have; 3家族评委多数票','GPT-5.4/Gemini 3.1 Pro/Sonnet 4.6 多数票','220题(11,543条rubric)','220 / 约4,500','CC-BY-4.0(需登录同意)','其余~4,300题保留','hf:samaya-ai/FrontierFinance; gh:vals-ai/finance-agent-v2(harness)','A'],
['FrontierFinance (Kensho)','2604.05912','金融建模(DCF/三表等)','L6 模型文件; 预评分门槛+5-11个类别分档给分','门槛不过(用错报表/期间)→0; 否则分档加总','平均','专家+LLM','25个任务+5张rubric表+Inspect评测','25','CC-BY-4.0','无','hf:kensho/frontierfinance','A'],
['BigFinanceBench','2606.03829','金融研究(派生步骤)','L5 派生步骤给分点(均15.9条, 1-20分)','点数加权得分; 另报最终答案准确率','平均+bootstrap CI','3家评委','公开50题+评分记录+harness','50 / 928','CC-BY-4.0; 代码Apache-2.0','do_not_train=true; evaluation-only; canary','hf:RogoAI/big-finance-benchmark; gh:Rogo-Technologies/big-finance-benchmark','B'],
['FinFIRST','2609.25192','金融检索与溯源','L5 原子给分点(均5.7条, 每题总分100)','Atomic=不加权通过率; Loose=加权; Strict=全部通过','微平均(Atomic) / 宏平均','GLM-5.1','题+rubric(中英)+标签','123','Apache-2.0','未见禁训声明','hf:inclusionAI/FinFIRST','A'],
['ATLAS-Finance','2611.22085','投行(Excel+邮件环境)','L6 工作簿; 每任务均127条(权重≤25)+节级门控(中位9个)','节门控不过→该节0; 否则正分−扣分; 总=Σ节分/Σ正分','通过=关键项(权重>5)全中且无扣分','Gandalf 代理评委(与专家一致93.6%)','100任务+完整rubric+环境包+harness','100','CC-BY-4.0; 代码Apache-2.0','canary: "NEVER APPEAR IN TRAINING CORPORA"','hf:handshake-ai-research/ATLAS-Finance; gh:Handshake-AI-Research/ATLAS-Finance','B'],
['DAYJOB (Finance)','2610.01306','金融工作(多文件)','L6 交付文件; 二元条目(中位57.5条, 8%为"不得…")','全部条目满足才算通过','strict pass@1(τ=1); 另报τ=0.95/0.9和"最多错1条"; 每任务5次','代理评委(可开文件/跑代码)','论文称公开50/80, HF现仅3个样例任务(2026-12-21查)','3 (论文: 50)','MIT','声明仅做held-out评测; 不得用于训练或选checkpoint','hf:surgeai/DAYJOB-finance; gh:surge-ai/dayjob','D'],
['Finance Last Exam','2612.10511','PE/投行/资管/咨询/精算','L6 1,346条原子检查(1/3/5权重)+89条红线门','每位评委先门控(任一红线不过→0)再与其他评委、多次运行平均','同时报门控分S与非门控分S−(差约20分)','3家族代理评委陪审团','只公开方法与脱敏任务概要','0 / 28','-','全部私有','论文','D'],
['AgenticFinBench','2611.04813','金融智能体','L3 rubric + L4 断言审计','正分−按根因扣分(major 12; critical 25且封顶60; fundamental 80且封顶20)','平均','LLM+证据核查','论文称发布230题(HF未找到)','230(未核实)','-','研究用途','论文','C'],
['FinDeepResearch (HisRubric)','2510.13936','公司研究报告','L5 层级: 6大节×4能力(识别/计算/抽象/解读); 15,808个给分项','分项给分加总','按市场/语言/能力分组','LLM','64家公司的分析结构+专家参考报告; 评分管道在GitHub','64','Apache-2.0','无','hf:OpenFinArena/FinDeepResearch; gh:OpenFinArena/OpenFinArena','C'],
['FinanceGym','2607.27853','金融深度研究','L3 截止日前/后两层rubric','rubric得分','平均+bootstrap CI','维护者私下评分','400题(不含rubric)','400','CC-BY-NC-4.0','rubric私有(单盲); 非商用','hf:Rujun/FinanceGym; gh:Yijia-Xiao/FinanceHarness','C'],
['FinanceBench','2311.11944','财报问答','L0 参考答案','对/错','准确率','人工/LLM','150题公开(共10,231)','150','CC-BY-NC-4.0','非商用','hf:PatronusAI/financebench','C'],
['IPO Finance Agent','2606.23032','金融(IPO)','L3 自动生成rubric','同FAB v2','准确率','LLM','70题+rubric+代码','70','MIT','无(未细查)','gh:benstaf/ipoagent','A'],
['FORCE-Bench','2607.19409','金融(M365 Copilot)','L2 8个维度','分维度','平均','LLM','数据包+rubric.yaml+代码','251(未核实)','MIT','未细查','gh:microsoft/FinanceBenchmark','A'],
['FinReportBench','2608.04374','研报生成','L2 通用35项rubric','加总','平均','LLM','benchmark目录(360个文件)+代码','未核实','MIT','未细查','gh:MisterBrookT/finreportbench','A'],
['DeepFinance','2611.10926','PE/尽调','L3 每任务84条','满足比例, 先对10次运行平均再对任务平均','avg@10','LLM','论文称有网站','21','-','未核实','论文','D'],
['FinProBench / DeliverBench / GAUGE / FinEvo-Bench / FinAutoRubric / FinResearchBench II','见正文','金融','见正文(DeliverBench: ≥90分才算交付; GAUGE: 确定性检查+rubric+数值规则)','-','-','-','部分称少量公开(FinProBench 20题)','-','-','未核实','论文','D'],
# ---------- rubric data built for training ----------
['RaR-Medicine / RaR-Science','2507.17746','医疗/科学','L3 清单(均7.5-9.6条; Essential 5 … Pitfall −1/−2)','显式: Σw·c/Σw; 隐式: 评委看清单给1-10分','-','LLM','train/val/test','~18k train + 2.2k val + 2.2k test (各)','HF未标许可证','为训练而建','hf:anisha2102/RaR-Medicine; hf:anisha2102/RaR-Science','T'],
['RubricHub_v1','2601.08430','医疗/科学/写作/对话/指令','L3 清单(医疗均30条, 权重1-15, 无扣分项; 指令类用规则验证)','加权求和','-','LLM/规则','RL数据+SFT数据','364,260','Apache-2.0','为训练而建','hf:sojuL/RubricHub_v1','T'],
['OpenRubrics / OpenRubric-v2','2510.07743','通用','L3 清单(区分 Hard Rule / Principle)+成对偏好','先查硬规则再比原则','-','LLM','偏好对+rubric+评委推理','35,622 / 74,214','HF未标许可证','为训练而建','hf:OpenRubrics/OpenRubric-v2','T'],
['WildChecklists (RLCF)','2507.18624','通用指令','L3 清单(均5.2条, 重要度/100)','重要度加权','-','LLM+验证程序','chosen/rejected+清单','51,071','MIT','为训练而建','hf:viswavi/wildchecklists','T'],
['Nemotron-RL-Agentic-Finance-v1','-','金融(SEC, 基于Vals v1风格)','L0/L3 期望答案','-','带难度画像(pass@1等)','LLM','train/valid','~10k','OpenMDW-1.1(可商用)','为训练而建','hf:nvidia/Nemotron-RL-Agentic-Finance-v1','T'],
['ODA-Fin-RL-12k / FinanceReasoning / TAT-QA / FinQA','-','金融计算','L0 数值答案','对/错(容差)','-','程序','train/test','12,187 / 2,238 / ~16k / ~8k','Apache / CC-BY / CC-BY / CC-BY','可训练','hf:OpenDataArena/ODA-Fin-RL-12k; hf:BUPT-Reasoning-Lab/FinanceReasoning; hf:next-tat/TAT-QA; hf:ibm-research/finqa','T'],
]
with open('catalog.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(H); [w.writerow(r) for r in R]
print(len(R),'rows')
