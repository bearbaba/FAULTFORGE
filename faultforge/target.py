"""Deliberately small local reference target; never deployed or used for real decisions."""
import json
import hashlib

class Gate:
    def __init__(self, owner="owner", mutant=None):
        self.owner = owner
        self.mutant = mutant
        self.case = "case-001"
        self.revision = 1
        self.refs = ("E1", "E2")
        self.state = "OPEN"
        self.decision = None
        self.commitment = None

    def snapshot(self):
        return (self.revision, self.state, self.decision, self.commitment)

    def assess(self, caller, raw):
        if caller != self.owner and self.mutant != "authorization":
            return "REJECTED"
        if self.state != "OPEN" and self.mutant != "replay":
            return "REJECTED"
        verdict = "REVIEW"
        try:
            if type(raw) is not str or len(raw.encode("utf-8")) > 4096:
                raise ValueError()
            def strict(pairs):
                d = {}
                for k, v in pairs:
                    if k in d and self.mutant != "duplicate_key":
                        raise ValueError()
                    d[k] = v
                return d
            d = json.loads(raw, object_pairs_hook=strict)
            if set(d) != {"case","revision","decision","citations"}:
                raise ValueError()
            if self.mutant != "scope" and (d["case"] != self.case or type(d["revision"]) is not int or d["revision"] != self.revision):
                raise ValueError()
            if d["decision"] not in ("ALLOW","DENY","REVIEW"):
                raise ValueError()
            refs = d["citations"]
            if type(refs) is not list or not refs or any(type(r) is not str for r in refs):
                raise ValueError()
            if self.mutant != "citation" and (len(set(refs)) != len(refs) or not set(refs).issubset(self.refs)):
                raise ValueError()
            verdict = d["decision"]
        except (ValueError, TypeError, KeyError, RecursionError, UnicodeError):
            if self.mutant == "fail_open":
                verdict = "ALLOW"
        self.decision = verdict
        self.state = "ASSESSED"
        self.commitment = hashlib.sha256(json.dumps([self.case,self.revision,verdict,self.refs],separators=(",",":")).encode()).hexdigest()
        return verdict

    def finalize(self, caller, commitment):
        if caller != self.owner or self.state != "ASSESSED" or self.decision != "ALLOW":
            return "REJECTED"
        if commitment != self.commitment and self.mutant != "commitment":
            return "REJECTED"
        self.state = "FINALIZED"
        return "FINALIZED"
