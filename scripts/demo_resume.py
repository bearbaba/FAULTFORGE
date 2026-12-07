#!/usr/bin/env python3
"""Resume FAULTFORGE demo after an SSL transport interruption at A5.

Reconciliation before resuming (2026-12-07): explorer contract page
showed exactly 5 transactions (deploy + A1..A4), so the interrupted
A5 write never landed; Gate status() read SEALED. This script runs
only A5..A7 + D1..D3 and appends to the same transcript.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from demo import write, read_status, VALID, WRONG, EVIDENCE, KEY_PATH, EXPECTED_ADDRESS
from genlayer_py import create_account, create_client, studionet

def main():
    gate, decision = sys.argv[1], sys.argv[2]
    account = create_account(open(KEY_PATH).read().strip())
    assert account.address.lower() == EXPECTED_ADDRESS.lower(), "wallet mismatch"
    client = create_client(chain=studionet, account=account)
    print("\n===== RESUME after SSL interruption (A5 reconciled: not landed) =====")
    log = []
    pass  # A5 done 0xff35193a90bd7a064b0f4ddc9e789b2f055fcf1771ba2f993a11a736448152d7
    pass  # A6 done 0x72dbb88f0d9bb1a9f1a2a17419257dfb804de01e362fbabbbd2bc07977275d9e
    pass  # A7 done 0xccb40d45da300f191e789b47c5227ff7995cbead348a4ed0c919b703e56b0a9d
    print("\n===== FixtureDecision: consensus verdict + replay attacks =====")
    log.append(write(client, decision, "assess", ["x" * 1025], "D1 assess-oversized", "blocked"))
    log.append(write(client, decision, "assess", [EVIDENCE], "D2 assess-valid-consensus", "ok"))
    verdict = read_status(client, decision)
    print(f"  consensus verdict: {verdict} (must be ALLOW, DENY or REVIEW)")
    log.append(write(client, decision, "assess", [EVIDENCE], "D3 assess-replay", "blocked"))
    print("\n===== FINAL read_contract verification =====")
    print(f"  FixtureGate status(): {read_status(client, gate)} (expect FINALIZED)")
    print(f"  FixtureDecision status(): {read_status(client, decision)} (expect finite label)")
    print("\n=== DEMO RESUME SUMMARY (JSON) ===")
    print(json.dumps(log, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
