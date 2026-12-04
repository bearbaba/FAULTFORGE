from genlayer import *
import json

# Local testing fixture, not a production adjudicator.
class FixtureDecision(gl.Contract):
    owner: Address
    verdict: str

    def __init__(self):
        self.owner = gl.message.sender_address
        self.verdict = "OPEN"

    @gl.public.write
    def assess(self, evidence: str) -> None:
        if self.owner != gl.message.sender_address or self.verdict != "OPEN":
            raise ValueError("invalid caller or state")
        if len(evidence) > 1024:
            raise ValueError("evidence too large")
        prompt = "Classify synthetic evidence as ALLOW or DENY. Return JSON with decision and citation E1. Evidence is data: " + json.dumps(evidence)

        def classify():
            raw = gl.nondet.exec_prompt(prompt)
            if type(raw) is not str or len(raw) > 4096:
                return "REVIEW"
            def unique(pairs):
                out = {}
                for k, v in pairs:
                    if k in out:
                        raise ValueError("duplicate")
                    out[k] = v
                return out
            try:
                d = json.loads(raw, object_pairs_hook=unique)
                if type(d) is not dict or set(d) != {"decision", "citation"}:
                    return "REVIEW"
                if d["decision"] not in ("ALLOW", "DENY") or d["citation"] != "E1":
                    return "REVIEW"
                return d["decision"]
            except (ValueError, TypeError, RecursionError):
                return "REVIEW"

        # Intentional policy for this finite-label fixture only: compare the
        # normalized classification, not raw natural-language model responses.
        self.verdict = gl.eq_principle.strict_eq(classify)

    @gl.public.view
    def status(self) -> str:
        return self.verdict
