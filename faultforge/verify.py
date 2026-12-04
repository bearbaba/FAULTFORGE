"""Verify integrity AND replay results against the current version of the harness."""
import hashlib
import json
from .runner import report

def verify_report(r):
    try:
        if type(r) is not dict or set(r)!={"payload","sha256"}:
            return False
        p=r["payload"]
        if type(p) is not dict or type(p.get("seed")) is not int:
            return False
        raw=json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
        if hashlib.sha256(raw).hexdigest()!=r["sha256"]:
            return False
        return r==report(p["seed"])
    except (ValueError,TypeError,KeyError,RecursionError,OverflowError):
        return False
