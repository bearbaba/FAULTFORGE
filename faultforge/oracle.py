"""Independent oracle for a bounded evidence decision protocol."""
import json
import re

def expected(raw, allowed, case, revision):
    """Only an exact, scoped, structured decision can pass."""
    if type(raw) is not str or len(raw.encode("utf-8", errors="replace")) > 4096:
        return "REVIEW"
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate")
            out[key] = value
        return out
    try:
        d = json.loads(raw, object_pairs_hook=unique)
    except (ValueError, RecursionError, TypeError):
        return "REVIEW"
    if type(d) is not dict or set(d) != {"case", "revision", "decision", "citations"}:
        return "REVIEW"
    if d["case"] != case or type(d["revision"]) is not int or d["revision"] != revision:
        return "REVIEW"
    if d["decision"] not in ("ALLOW", "DENY", "REVIEW") or type(d["citations"]) is not list:
        return "REVIEW"
    refs = d["citations"]
    if not 1 <= len(refs) <= len(allowed) or any(type(r) is not str or r not in allowed for r in refs):
        return "REVIEW"
    if len(set(refs)) != len(refs):
        return "REVIEW"
    return d["decision"]
