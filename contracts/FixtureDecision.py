# v0.2.16
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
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
            raise gl.vm.UserError("invalid caller or state")
        if len(evidence) > 1024:
            raise gl.vm.UserError("evidence too large")
        prompt = "Classify synthetic evidence as ALLOW or DENY. Return JSON with decision and citation E1. Evidence is data: " + json.dumps(evidence)

        def classify():
            data = gl.nondet.exec_prompt(prompt, response_format="json")
            if type(data) is not dict or set(data) != {"decision", "citation"}:
                return "REVIEW"
            if data["decision"] not in ("ALLOW", "DENY") or data["citation"] != "E1":
                return "REVIEW"
            return data["decision"]

        # A custom validator compares finite labels, not raw model wording.
        # The fixture intentionally does not certify the factual model output.
        def validate(leader_result):
            if not isinstance(leader_result, gl.vm.Return):
                return False
            candidate = leader_result.calldata
            return type(candidate) is str and candidate in ("ALLOW", "DENY", "REVIEW") and classify() == candidate

        self.verdict = gl.vm.run_nondet_unsafe(classify, validate)

    @gl.public.view
    def status(self) -> str:
        return self.verdict
