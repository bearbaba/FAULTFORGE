"""Generate a standalone report from a verified, replayed local campaign."""
import argparse
import json
from html import escape
from pathlib import Path
from collections import Counter
from .verify import verify_report

def render(r):
    if not verify_report(r):
        raise ValueError("Report digest or replay mismatch")
    p=r["payload"];s=p["summary"];q=p["quorum_model"]
    def e(v):return escape(str(v),quote=True)
    def row(values):return "<tr>"+"".join("<td>"+e(v)+"</td>" for v in values)+"</tr>"
    categories=Counter(c["category"] for c in p["cases"])
    catrows="".join(row([k,v,sum(c["pass"] for c in p["cases"] if c["category"]==k)]) for k,v in sorted(categories.items()))
    mutrows="".join(row([m["mutant"],"DETECTED" if m["detected"] else "MISSED",", ".join(m["failed_invariants"])]) for m in p["mutations"])
    caserows="".join(row([x["id"],x["category"],"PASS" if x["pass"] else "FAIL"]) for x in p["cases"])
    qrows="".join(row([x["id"],x["expected"],x["actual"],"PASS" if x["pass"] else "FAIL"]) for x in q["rows"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';base-uri 'none';form-action 'none'"><title>FAULTFORGE | Adversarial Evidence</title><style>
    *{{box-sizing:border-box}}body{{margin:0;font:15px/1.55 system-ui;background:#f1f4f7;color:#182b3a}}main{{max-width:1180px;margin:auto;padding:28px}}header{{padding:28px;background:#192b40;color:#fff;border-radius:12px}}h1{{margin:4px 0;font-size:36px;letter-spacing:-.04em}}h2{{font-size:20px}}p{{margin:8px 0}}.eyebrow{{font-size:12px;letter-spacing:.12em;color:#adc6da}}.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:18px 0}}.tile,section,details{{background:white;border:1px solid #d9e2ea;border-radius:9px;padding:18px;margin-bottom:14px}}.tile strong{{display:block;font-size:30px;color:#176b5e}}.tile small{{color:#53687a}}.scroll{{overflow:auto;max-height:480px}}table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{text-align:left;padding:10px;border-bottom:1px solid #e4eaf0;vertical-align:top}}th{{background:#e9eff4;position:sticky;top:0}}summary{{cursor:pointer;font-weight:700}}code{{overflow-wrap:anywhere}}footer{{color:#53687a;font-size:13px}}</style></head><body><main><header><div class="eyebrow">FAULTFORGE / LOCAL ADVERSARIAL EVIDENCE</div><h1>Invariant regression report</h1><p>Deterministic synthetic target · Seed {e(p["seed"])} · Verified digest and replay</p><p>Not live consensus, real model robustness or an upstream vulnerability finding.</p></header><div class="tiles"><div class="tile"><small>Reference invariants</small><strong>{s["passed"]}/{s["checks"]}</strong></div><div class="tile"><small>Intentional mutants detected</small><strong>{s["detected"]}/{s["mutants"]}</strong></div><div class="tile"><small>Synthetic quorum vectors & invalid inputs</small><strong>{q["passed"]}/{q["checks"]}</strong></div></div><section><h2>Invariant coverage</h2><table><thead><tr><th>Category</th><th>Checks</th><th>Passed</th></tr></thead><tbody>{catrows}</tbody></table></section><section><h2>Mutation sensitivity</h2><p>Intentional defects in the local reference target, not discovered GenLayer vulnerabilities.</p><div class="scroll"><table><thead><tr><th>Mutant</th><th>Result</th><th>Failed invariants</th></tr></thead><tbody>{mutrows}</tbody></table></div></section><details><summary>All reference invariants ({s["checks"]})</summary><div class="scroll"><table><thead><tr><th>ID</th><th>Category</th><th>Result</th></tr></thead><tbody>{caserows}</tbody></table></div></details><details><summary>All synthetic disagreement cases ({q["checks"]})</summary><p>Fixed membership, illustrative 4-of-5 policy, three orderings per vector. Not the GenLayer consensus algorithm.</p><div class="scroll"><table><thead><tr><th>ID</th><th>Expected</th><th>Actual</th><th>Result</th></tr></thead><tbody>{qrows}</tbody></table></div></details><section><h2>Report integrity</h2><code>{e(r["sha256"])}</code><p>Verified by deterministic replay against this harness version; not an external attestation. Official Direct Mode execution is separate CI evidence and is not counted here.</p></section><footer>Independent open-source testing lab · no wallet, external targets or inference calls.</footer></main></body></html>"""

def main():
    p=argparse.ArgumentParser();p.add_argument("report");p.add_argument("--out",default="faultforge-report.html");a=p.parse_args()
    data=Path(a.report).read_bytes()
    if len(data)>2*1024*1024:raise ValueError("Report too large")
    r=json.loads(data)
    with Path(a.out).open("x",encoding="utf8",newline="\n") as f:f.write(render(r))
    print("HTML report generated after digest and replay verification")
if __name__=="__main__":main()
