#!/usr/bin/env bash
# Download the public rubric files used by stats.py into $1 (default ./data).
# All files are public on Hugging Face (some need an HF login for gated sets; none used here are gated).
# NOTE: several of these sets carry canary strings / "do not train" flags. Use for statistics only.
set -e
D=${1:-data}; mkdir -p "$D"; cd "$D"
get(){ [ -s "$3" ] || curl -sL --max-time 600 -o "$3" "https://huggingface.co/datasets/$1/resolve/main/$2"; echo "$3 $(wc -c <"$3")"; }
get openai/healthbench 2025-05-07-06-14-12_oss_eval.jsonl hb_oss_eval.jsonl
get openai/healthbench-professional healthbench_professional_eval.jsonl hbp.jsonl
get ScaleAI/PRBench data/finance-00000-of-00001.parquet pr_finance.parquet
get ScaleAI/researchrubrics processed_data.jsonl rr.jsonl
get nvidia/ProfBench test.jsonl prof.jsonl
for k in economics_and_finance:fin law:law healthcare_and_medicine:med industry:ind natural_science:sci; do
  get OneMillionBench/OneMillion-Bench ${k%%:*}/test.json omb_${k##*:}.json; done
get vals-ai/finance_agent_benchmark finance_agent_benchmark.csv fab1.csv
get vals-ai/finance_agent questions.csv fab2.csv
get RogoAI/big-finance-benchmark big_finance_subset.jsonl bfb.jsonl
get inclusionAI/FinFIRST test.jsonl finfirst.jsonl
get handshake-ai-research/ATLAS-Finance tasks.jsonl atlas_tasks.jsonl
get anisha2102/RaR-Science data/test-00000-of-00001.parquet rar_sci_test.parquet
get anisha2102/RaR-Medicine data/test-00000-of-00001.parquet rar_med_test.parquet
get realliyifei/ResearchQA valid.json rqa_valid.json
get allenai/WildBench v2/test-00000-of-00001.parquet wb_v2.parquet
get facebook/AdvancedIF if_oss_full_data.csv advif.csv
get ScaleAI/MultiChallenge data/test-00000-of-00001.parquet mc.parquet
get viswavi/wildchecklists train.jsonl wcl.jsonl
# optional, large (~1 GB): RubricHub_v1 per-domain parquet
if [ "$2" = "--rubrichub" ]; then for f in Medical Science Writing Instruction_Following; do
  get sojuL/RubricHub_v1 RuRL/rurbichub_v1_$f.parquet rh_$f.parquet; done; fi
