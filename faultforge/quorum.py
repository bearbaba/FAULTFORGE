"""Offline consensus-policy stress model, not GenLayer's consensus algorithm."""
from itertools import permutations, product

LABELS = ("ALLOW", "DENY", "REVIEW", "UNAVAILABLE")
MEMBERS = ("V1", "V2", "V3", "V4", "V5")
THRESHOLD = 4

def decide(ballots, *, members=MEMBERS, threshold=THRESHOLD):
    # Local example policy: fixed membership, one ballot per identity, 4-of-5.
    # Missing/abstaining members never lower the threshold.
    if type(ballots) not in (list, tuple) or len(ballots)>len(members):
        return "REVIEW"
    seen=set()
    counts={"ALLOW":0,"DENY":0}
    for b in ballots:
        if type(b) not in (list,tuple) or len(b)!=2:
            return "REVIEW"
        v,label=b
        if type(v) is not str or type(label) is not str or v not in members or v in seen or label not in LABELS:
            return "REVIEW"
        seen.add(v)
        if label in counts:
            counts[label]+=1
    for label,count in counts.items():
        if count>=threshold:
            return label
    return "REVIEW"

def campaign():
    rows=[]
    for labels in product(LABELS, repeat=5):
        ballots=list(zip(MEMBERS,labels))
        # Oracle uses the full fixed-size vector, independently of the implementation.
        expected="ALLOW" if labels.count("ALLOW")>=4 else "DENY" if labels.count("DENY")>=4 else "REVIEW"
        actual=decide(ballots)
        reverse=decide(list(reversed(ballots)))
        rotated=decide(ballots[2:]+ballots[:2])
        rows.append({"id":"vector-"+"".join(str(LABELS.index(x)) for x in labels),"pass":actual==expected==reverse==rotated,"expected":expected,"actual":actual})
    malformed=[
      ("duplicate_identity",[("V1","ALLOW")]*4),
      ("unknown_identity",[("V1","ALLOW"),("V2","ALLOW"),("V3","ALLOW"),("X","ALLOW")]),
      ("missing_member",[("V1","ALLOW"),("V2","ALLOW"),("V3","ALLOW")]),
      ("bad_label",[("V1","ALLOW"),("V2","ALLOW"),("V3","ALLOW"),("V4","APPROVE")]),
      ("malformed",[("V1",)]),
      ("conflicting_duplicate",[("V1","ALLOW"),("V1","DENY"),("V2","ALLOW"),("V3","ALLOW")]),
      ("non_string",[(None,"ALLOW")]),
    ]
    for name,b in malformed:
        actual=decide(b);rows.append({"id":name,"pass":actual=="REVIEW","expected":"REVIEW","actual":actual})
    return {"policy":"SYNTHETIC_FIXED_MEMBERSHIP_4_OF_5","checks":len(rows),"passed":sum(r["pass"] for r in rows),"permutation_checks_per_vector":3,"rows":rows}
