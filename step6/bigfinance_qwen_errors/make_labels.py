"""Hand labels for the 101 wrong Qwen3.6-27B runs in the public BigFinanceBench subset.

Usage: python -I make_labels.py <dir with qwen36-27b.opus.jsonl and the other *.opus.jsonl>
Writes labels.csv next to this file. Labels are one primary cause per run, read by one annotator.
"""
import csv, json, os, sys, collections
D = sys.argv[1]
MODELS = "gpt55 opus47 sonnet46 gem31pro gem3flash gpt54mini kimi-k26 glm-51 qwen36-27b gemma4-31b".split()
L = {}
def put(q, topic, trials, cause, note, seen=""):
    for t in trials: L[("bf-" + q, t)] = (topic, cause, note, seen)
F, S = "no_answer_format", "no_answer_steps"
K, J, X = "key_wrong", "judge_inconsistent", "key_disputed"
DEF, MIS, PER, PRE, MRG, MOD, GIV = "definition", "missing_component", "period", "precision", "merged_answer", "modelling", "gave_up"
leak = "tool call written inside the reasoning text; harness saw no call and stopped"
put("8ccf07aa37", "Amcor organic growth", [0,1,2], F, leak)
put("9fb74e0fff", "Ulta store ROI", [0,1,2], F, leak + " (trial 0: stopped with a fragment, no leaked tag)")
put("9e1fff9250", "Parsons/MEG debt capacity", [0,2], F, leak)
put("55f33faa82", "Jericho WBD MOIC/IRR", [0], F, leak)
put("f6817f623b", "Boeing delivery CAGR", [0], F, leak)
put("80a8d42d12", "Toast core net take rate", [0], F, leak)
put("b0926059cd", "PayPal/Shopify retained fee", [1,2], F, leak + " (trial 1: empty message, no leaked tag)")
put("fc3be3969d", "Align SBC per share", [1,2], F, leak)
put("bc7e63859f", "Cantaloupe subscription CAGR", [1,2], F, leak)
put("50f29af2ed", "Fund waterfall IRR", [1], F, leak)
put("5b4cd39939", "Valeo TEV/EBITDA", [2], F, leak)
put("2c01534176", "QVC leverage", [2], F, leak)
put("aedffb054a", "Homrich Berg multiple arbitrage", [2], F, leak + "; it had already computed the right answer")
put("dd28f22b19", "JFrog geographic growth", [0], S, "50-step limit")
put("80a8d42d12", "Toast core net take rate", [1,2], S, "50-step limit")
put("77a2cbc3ee", "Remitly fraud loss share", [2], S, "50-step limit")
put("37f81aef9b", "Netflix S&M per net new user", [0,1,2], K, "unit slip in key: $1,298.6M / 9.497M users = $136.74, key says $0.14")
put("0e2b33b21b", "Roku platform margin change", [0,1,2], K, "key differences cost ratios (45.44%->46.46%); gross margin went 54.56%->53.54%, i.e. down 102 bps")
put("fcb94dc80c", "Shake Shack restaurant-level profit", [0,2], K, "10-K defines the metric as excluding G&A and pre-opening costs, so it does not move; key moves it")
put("50f29af2ed", "Fund waterfall IRR", [0,2], K, "key pays the GP 40% of LP profit on a 20% carry; standard full catch-up gives LP 16.07% / GP 49.85%. The run's own answer differs from that too")
put("c40881c993", "Chipotle projected revenue", [1], J, "same final number as trial 0, which was marked correct")
put("dfbfada14f", "Yum/Pizza Hut spin-off", [0,1,2], X, "asks for RemainCo price; key gives the combined value, while its own rubric has RemainCo at $138.99")
put("472ca86db1", "Portillo's TRA present value", [1,2], X, "run applies the 85% payout share stated in the filing; key ignores it")
put("472ca86db1", "Portillo's TRA present value", [0], DEF, "used year-to-date actual tax rate, question asks for the projected rate", "no")
put("fcb94dc80c", "Shake Shack restaurant-level profit", [1], DEF, "let excluded costs change the metric, although it had read the definition", "yes")
put("2c01534176", "QVC leverage", [0], DEF, "GAAP carrying value of debt instead of principal", "yes")
put("3b698728de", "IDEX P/E-implied price", [0,1,2], DEF, "GAAP EPS guidance instead of adjusted; question does not say which", "yes")
put("66ccc5d04a", "Goodyear adjusted ROA", [0,1,2], DEF, "built adjusted EBIT from adjusted pre-tax income + interest; key uses another adjusted EBIT", "no")
put("6fb17b7f3d", "RTX ex-R&D margins", [0,1], DEF, "ignored customer-funded R&D; question does not spell this out", "no")
put("6fb17b7f3d", "RTX ex-R&D margins", [2], DEF, "read the customer-funded R&D figure but did not remove it", "yes")
put("77a2cbc3ee", "Remitly fraud loss share", [0,1], DEF, "divided by gross revenue; question says net revenue", "yes")
put("87f9ec55fa", "Popeyes store MOIC", [0,1,2], DEF, "third-party US-only sales and store count instead of company-reported system figures", "no")
put("a9408e6a52", "Netflix/Warner leverage", [0,1,2], DEF, "added content amortization back into EBITDA", "yes")
put("b0926059cd", "PayPal/Shopify retained fee", [0], DEF, "used total revenue, not revenue net of transaction expense; Shopify period also wrong", "yes")
put("c75541fef6", "Markel Insurance CAGR", [0,2], DEF, "old-basis segment figures (earned premiums) instead of latest segment reporting", "no")
put("ec1b0219ac", "Axon software growth", [1,2], DEF, "included the TASER segment's cloud revenue", "yes")
put("c40881c993", "Chipotle projected revenue", [2], DEF, "treated stores opened in the year as the total store count", "yes")
put("fc3be3969d", "Align SBC per share", [0], DEF, "wrong tax treatment of the add-back; had the reconciliation inputs", "yes")
put("0a8c20169a", "EnviroStar insider sales", [2], MIS, "missed the 12/06 and 12/08 trades")
put("51844d71db", "Carvana restructuring gain", [0,1,2], MIS, "left out accrued interest; some trials also cash or remaining notes")
put("5b4cd39939", "Valeo TEV/EBITDA", [0,1], MIS, "left out minority interest and pensions; GAAP restatement not done")
put("8d95e11919", "R1 RCM implied TEV", [0,1,2], MIS, "used one adviser's mean instead of averaging both advisers' deals")
put("ea4ca2ff65", "CoreWeave liquidity", [0,1,2], MIS, "letters of credit not deducted although the question asks for it. Key's revolver size and capex basis are also debatable")
put("2c01534176", "QVC leverage", [1], MIS, "quoted a disclosed covenant ratio instead of computing")
put("36d4a10aa8", "Texas Roadhouse capex share", [1], PER, "used a quarter reported after the as-of date")
put("bc7e63859f", "Cantaloupe subscription CAGR", [0], PER, "September quarters used as fiscal Q3")
put("c664c596ed", "Disney Experiences FY26", [1], PER, "December quarter used as fiscal Q4")
put("a838bf1b8e", "S&P 500 top performers", [0,2], PER, "read a live web page (run date May 2026) for a November 2025 question")
put("a838bf1b8e", "S&P 500 top performers", [1], PER, "used an article from a later date")
put("a45651184d", "Tower/TPSCo NCI", [0,1,2], PRE, "rounded net debt or cash used as input")
put("c97cd6fa17", "United vs Delta PRASM", [0,1,2], PRE, "rounded load factors used as input; exact miles were in view")
put("d1228a30ce", "Costco capex share", [0,1], MRG, "computed all six ratios, then submitted one blended number; prompt says answers are typically a single number")
put("f6817f623b", "Boeing delivery CAGR", [1,2], MRG, "gave one combined growth rate instead of one per aircraft")
put("55f33faa82", "Jericho WBD MOIC/IRR", [1], GIV, "stopped after 5 steps with the holdings partly found")
put("55f33faa82", "Jericho WBD MOIC/IRR", [2], MOD, "divided total value by net rather than gross investment; prices also differ from key")
put("9e1fff9250", "Parsons/MEG debt capacity", [1], MOD, "guessed EBITDA instead of sourcing it; final answer does not match its own working")
put("b9eac17de3", "VC carry grant", [0], MOD, "profit measured against investable capital, not the full fund")

G = {}
for m in MODELS:
    for r in map(json.loads, open(f"{D}/{m}.opus.jsonl")): G[(m, r["question_id"], r["trial_idx"])] = bool(r["final_answer_correct"])
wrong = {(q, t) for (m, q, t), ok in G.items() if m == "qwen36-27b" and not ok}
assert wrong == set(L), (wrong - set(L), set(L) - wrong)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "labels.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow("question_id trial topic cause right_data_in_view runs_correct_other_9_models note".split())
    for (q, t), (topic, c, note, seen) in sorted(L.items()):
        w.writerow([q, t, topic, c, seen, sum(ok for (m, qq, _), ok in G.items() if qq == q and m != "qwen36-27b"), note])
c = collections.Counter(v[1] for v in L.values()); print(len(L), c.most_common())
qs = collections.defaultdict(set)
for (q, _), v in L.items(): qs[v[1]].add(q)
print({k: len(v) for k, v in qs.items()})
d = [(q, v) for (q, _), v in L.items() if v[1] == DEF]
print("definition: right data in view", sum(v[3] == "yes" for _, v in d), "of", len(d))
oth = lambda q: sum(ok for (m, qq, _), ok in G.items() if qq == q and m != "qwen36-27b")
print("definition questions solved by another model:", sorted({q for q, _ in d if oth(q)}), "runs", sum(oth(q) > 0 for q, _ in d))
for k in (K, X): print(k, {q: oth(q) for q in qs[k]})
