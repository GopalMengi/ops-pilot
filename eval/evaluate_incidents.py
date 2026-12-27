"""Evaluate independently labeled, sanitized incident records. No logs uploaded."""
import argparse,json
from pathlib import Path
from src.pipeline import DOCS,analyze,investigate_evidence
def evaluate(path):
    suite=[json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    allowed={d["cause"] for d in DOCS}|{"unknown"}
    if not suite or len({c["id"] for c in suite})!=len(suite):raise ValueError("Provide unique incident IDs")
    for c in suite:
        if c.get("expected") not in allowed or not isinstance(c.get("logs"),list) or not c["logs"] or not isinstance(c.get("query"),str) or not c.get("source"):
            raise ValueError("Each record requires id, query, logs, expected (runbook cause or unknown), source")
    rows=[]
    for c in suite:
        for m in ("rag","rag_logs","agent","evidence"):
            r=investigate_evidence(c) if m=="evidence" else analyze(c,m)
            decision=r["cause"] if m!="agent" or r["verified"] else "unknown"
            rows.append({"id":c["id"],"method":m,"expected":c["expected"],"decision":decision,"correct":decision==c["expected"],"verified":r["verified"]})
    return {"dataset":str(path),"n":len(suite),"note":"Labels and provenance supplied by operator; no independence or real-world validity is automatically established.","results":[{"method":m,"accuracy":sum(r["correct"] for r in rows if r["method"]==m)/len(suite),"coverage":sum(r["decision"]!="unknown" for r in rows if r["method"]==m)/len(suite)} for m in ("rag","rag_logs","agent","evidence")],"trials":rows}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("--out",type=Path,default=Path("results/independent_incidents.json"));a=p.parse_args()
    r=evaluate(a.input);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2));print(json.dumps(r["results"],indent=2))
