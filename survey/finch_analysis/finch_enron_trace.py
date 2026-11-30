"""Trace Finch (FinWorkBench) workflows back to the Enron spreadsheet corpus and Enron emails.

Inputs (not in repo, re-downloadable):
  FINCH  = data/finch/raw            HF dataset FinWorkBench/Finch (finch_workflows_test.jsonl + files/)
  SS     = data/enron/ss             figshare 1221767 spreadsheets.7z (Hermans & Murphy-Hill 2015, CC BY 4.0), extracted
  MAIL   = data/enron/mail/p*.parquet HF dataset corbt/enron-emails (CMU Enron corpus, 517k emails); needs pyarrow
Outputs:
  chains / families of workflows sharing workbooks, match of source workbooks to Enron files
  (by docProps creator + created timestamp), and emails whose body names the attachment "<stem>.xls".
Usage: python finch_enron_trace.py <data_dir> <out_csv>
"""
import collections, csv, hashlib, json, os, re, sys, zipfile

data, out_csv = sys.argv[1], sys.argv[2]
FINCH, SS, MAIL = f"{data}/finch/raw", f"{data}/enron/ss", f"{data}/enron/mail"


def core_meta(path):
    try:
        core = zipfile.ZipFile(path).read("docProps/core.xml").decode("utf8", "ignore")
    except Exception:
        return "", ""
    g = lambda pat: (re.search(pat, core) or [None, ""])[1]
    return g(r"<dc:creator>([^<]*)<"), g(r"<dcterms:created[^>]*>([^<]*)<")


md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
R = {json.loads(l)["id"]: json.loads(l) for l in open(f"{FINCH}/finch_workflows_test.jsonl")}

# 1. families (same creator+created) and chains (A.ref == B.src)
meta, src_h, ref_h = {}, collections.defaultdict(set), collections.defaultdict(set)
for i, r in R.items():
    for f in r["source_files"]:
        p = f"{FINCH}/files/{i}/{f}"
        if os.path.exists(p):
            src_h[md5(p)].add(i)
            if f.endswith(".xlsx") and i not in meta:
                meta[i] = core_meta(p)
    for f in r["reference_outputs"]["files"]:
        p = f"{FINCH}/files/{i}/{f}"
        if os.path.exists(p):
            ref_h[md5(p)].add(i)
fam = collections.defaultdict(set)
for i, m in meta.items():
    fam[m].add(i)
chains = {(a, b) for k, A in ref_h.items() for a in A for b in src_h.get(k, ()) if a != b}
print("families used by >1 workflow:", sum(1 for v in fam.values() if len(v) > 1),
      "| chain edges:", len(chains))

# 2. match to Enron spreadsheet corpus by (creator, created)
idx = collections.defaultdict(list)
for f in os.listdir(SS):
    if f.endswith(".xlsx"):
        idx[core_meta(f"{SS}/{f}")].append(f)
match = {i: idx.get(m, []) for i, m in meta.items() if m[1][:4].isdigit() and 1995 <= int(m[1][:4]) <= 2002}
print("Enron-era workflows:", len(match), "| matched:", sum(1 for v in match.values() if v))

# 3. emails naming the attachment
stem2w = collections.defaultdict(set)
for i, files in match.items():
    for f in files:
        nm = re.sub(r"\(\d+\)(?=\.xlsx$)", "", f.split("__", 2)[2])
        stem = nm.rsplit(".", 1)[0].lower()
        if len(stem) >= 5:
            stem2w[stem].add(i)
emails = collections.defaultdict(list)
import pyarrow.parquet as pq  # noqa: E402
for p in sorted(os.listdir(MAIL)):
    d = pq.read_table(f"{MAIL}/{p}", columns=["subject", "date", "body"]).to_pydict()
    for j, b in enumerate(d["body"]):
        bl = (b or "").lower()
        if ".xls" not in bl:
            continue
        for s, ws in stem2w.items():
            if s + ".xls" in bl:
                for w in ws:
                    emails[w].append((str(d["date"][j])[:10], (d["subject"][j] or "")[:60]))
print("workflows with >=1 email naming the file:", sum(1 for w in match if emails.get(w)))

with open(out_csv, "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["finch_id", "task_type", "business_type", "src_creator", "src_created", "enron_copies",
                 "enron_example_file", "emails_naming_file", "first_email_date", "first_email_subject", "last_email_date"])
    for i in sorted(R, key=int):
        m, e = match.get(i), sorted(emails.get(i, []))
        wr.writerow([i, R[i]["task_type"], R[i]["business_type"], *meta.get(i, ("", "")),
                     len(m) if m is not None else "", m[0].split("__", 2)[2] if m else "",
                     len(e), e[0][0] if e else "", e[0][1] if e else "", e[-1][0] if e else ""])
