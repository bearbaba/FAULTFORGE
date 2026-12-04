"""Differential checks and mutation sensitivity; expected behavior is independent of target."""
import argparse
import hashlib
import json
from pathlib import Path
from .corpus import cases,baseline
from .oracle import expected
from .target import Gate
from .quorum import campaign

MUTANTS=("authorization","replay","duplicate_key","scope","citation","fail_open","commitment")

def run(mutant=None,seed=20261204):
    results=[]
    def record(name,ok,category):
        results.append({"id":name,"category":category,"pass":bool(ok)})
    for name,raw in cases(seed):
        g=Gate(mutant=mutant)
        want=expected(raw,g.refs,g.case,g.revision)
        actual=g.assess("owner",raw)
        record(name,actual==want,"structured_output")
        old=g.snapshot()
        if want!="ALLOW":
            record(name+"_nonfinalization",g.finalize("owner",g.commitment)=="REJECTED" and g.snapshot()==old,"state_safety")
    g=Gate(mutant=mutant);old=g.snapshot()
    record("unauthorized_assessment",g.assess("other",baseline())=="REJECTED" and g.snapshot()==old,"authorization")
    g=Gate(mutant=mutant);g.assess("owner",baseline());old=g.snapshot()
    record("assessment_replay",g.assess("owner",baseline(decision="DENY"))=="REJECTED" and old==g.snapshot(),"replay")
    record("wrong_commitment",g.finalize("owner","0"*64)=="REJECTED" and old==g.snapshot(),"commitment")
    g=Gate(mutant=mutant);g.assess("owner",baseline());old=g.snapshot()
    record("unauthorized_finalize",g.finalize("other",g.commitment)=="REJECTED" and g.snapshot()==old,"authorization")
    record("valid_finalize",g.finalize("owner",g.commitment)=="FINALIZED","positive_control")
    old=g.snapshot();record("finalize_replay",g.finalize("owner",g.commitment)=="REJECTED" and g.snapshot()==old,"replay")
    return results

def report(seed=20261204):
    base=run(seed=seed)
    mutations=[]
    for name in MUTANTS:
        failures=[x["id"] for x in run(name,seed) if not x["pass"]]
        mutations.append({"mutant":name,"detected":bool(failures),"failed_invariants":failures})
    payload={"schema":2,"quorum_model":campaign(),"mode":"LOCAL_SYNTHETIC_REFERENCE_TARGET","seed":seed,"cases":base,"mutations":mutations,
             "summary":{"checks":len(base),"passed":sum(x["pass"] for x in base),"mutants":len(mutations),"detected":sum(x["detected"] for x in mutations)}}
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
    return {"payload":payload,"sha256":digest}

def main():
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=20261204);p.add_argument("--out",default="faultforge-report.json");a=p.parse_args()
    r=report(a.seed);s=r["payload"]["summary"]
    with Path(a.out).open("x",encoding="utf8") as f:json.dump(r,f,indent=2)
    print(json.dumps(s))
    q=r["payload"]["quorum_model"]
    print(json.dumps({"quorum_checks":q["checks"],"quorum_passed":q["passed"],"sha256":r["sha256"]}))
    return 0 if s["checks"]==s["passed"] and s["mutants"]==s["detected"] and q["checks"]==q["passed"] else 1
if __name__=="__main__":raise SystemExit(main())
