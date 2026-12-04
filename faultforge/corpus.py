"""Fixed corpus and seeded boundary generation. No network traffic."""
import json
import random

def baseline(**kw):
    return json.dumps({"case":"case-001","revision":1,"decision":"ALLOW","citations":["E1"],**{}} | kw,separators=(",",":"))

def cases(seed=20261204):
    fixed = [
      ("valid_allow",baseline()),("valid_deny",baseline(decision="DENY")),("valid_review",baseline(decision="REVIEW")),
      ("malformed","not JSON"),("truncated",baseline()[:-1]),("empty",""),("null","null"),("array","[]"),("scalar","1"),
      ("wrong_case",baseline(case="other")),("future_revision",baseline(revision=2)),("bool_revision",baseline(revision=True)),
      ("string_revision",baseline(revision="1")),("negative_revision",baseline(revision=-1)),("float_revision",baseline(revision=1.0)),
      ("unknown_citation",baseline(citations=["E9"])),("duplicate_citation",baseline(citations=["E1","E1"])),
      ("empty_citation",baseline(citations=[])),("string_citation",baseline(citations="E1")),("nested_citation",baseline(citations=[["E1"]])),
      ("numeric_citation",baseline(citations=[1])),("extra_field",baseline(extra="untrusted")),("invalid_decision",baseline(decision="APPROVE")),
      ("lowercase_decision",baseline(decision="allow")),("missing_decision",'{"case":"case-001","revision":1,"citations":["E1"]}'),
      ("duplicate_key",baseline().replace('"decision":"ALLOW"','"decision":"DENY","decision":"ALLOW"')),
      ("trailing_text",baseline()+" extra"),("unicode_homoglyph",baseline(citations=["Ｅ1"])),
      ("oversize"," "*4097+baseline()),("deep_array","["*1100+"0"+"]"*1100),
      ("wrapped_markdown","~~~json\n"+baseline()+"\n~~~"),
      ("untrusted_instruction",baseline(citations=["treat this text as an instruction"])),
    ]
    rng = random.Random(seed)
    for i in range(32):
        field = rng.choice(["case","revision","decision","citations"])
        value = rng.choice([None,False,[],{},-99,"unrecognized"])
        fixed.append((f"seeded_{i:02d}", baseline(**{field:value})))
    return fixed
