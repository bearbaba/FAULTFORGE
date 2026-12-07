#!/usr/bin/env python3
"""FAULTFORGE adversarial demo on Studionet (single Muse wallet).

Valid flows must finalize; forged/replayed/mismatched calls must be
blocked with state preserved (proven by read_contract after every step).
Every write estimates fees first and waits for a FINALIZED receipt.
Reverted attacks still record their tx hash + receipt status; the
script never resends an uncertain transaction blindly — it reads state
and reports.

Usage:
  ~/workspace/genlayer/portal-venv/bin/python scripts/demo.py \
      <FixtureGate_address> <FixtureDecision_address>

Transcript: tee stdout to tests/studionet-demo-transcript.txt.
"""

import json
import os
import sys

from genlayer_py import create_account, create_client, studionet

KEY_PATH = os.path.expanduser("~/.local/share/open-math/muse-agent.key")
EXPECTED_ADDRESS = "0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0"
VALID = "a" * 64
WRONG = "b" * 64
INVALID_UPPER = "A" * 64
EVIDENCE = (
    "E1 delivery receipt: all agreed terms satisfied, "
    "payment confirmed, no defects found."
)


def tx_str(tx_hash) -> str:
    s = tx_hash.hex() if hasattr(tx_hash, "hex") else str(tx_hash)
    return s if s.startswith("0x") else "0x" + s


def read_status(client, contract):
    return client.read_contract(address=contract, function_name="status", args=[])


def fresh_client():
    account = create_account(open(KEY_PATH).read().strip())
    assert account.address.lower() == EXPECTED_ADDRESS.lower(), "wallet mismatch"
    return create_client(chain=studionet, account=account)


def write(client, contract, function_name, args, label, expect):
    """Send one write, wait FINALIZED, verify state. expect: 'ok'|'blocked'.

    Transport hardening (2026-12-07 run): the shared demo wallet's nonce
    can advance under parallel agents, and the Studio RPC occasionally
    drops TLS mid-send. NonceTooLow means the tx was rejected before
    broadcast, so retrying with a fresh client is safe. After an SSL
    transport error the state is re-read first: if it already changed,
    the tx landed and is NOT resent.
    """
    import time
    print(f"\n[{label}] {function_name}({', '.join(repr(a)[:40] for a in args)}) expect={expect}")
    before = read_status(client, contract)
    print(f"  status before: {before}")
    for attempt in range(5):
        try:
            return _write_once(client, contract, function_name, args, label, expect, before)
        except Exception as exc:
            msg = str(exc)
            if "NonceTooLow" in msg:
                print(f"  nonce advanced externally; fresh client retry {attempt + 1}")
                client = fresh_client()
                continue
            if "SSLError" in msg or "Max retries" in msg or "EOF" in msg:
                print(f"  transport error; reconciling state before any resend")
                time.sleep(10)
                client = fresh_client()
                now = read_status(client, contract)
                print(f"  status after transport error: {now}")
                if now != before:
                    raise RuntimeError(
                        f"{label}: state changed during transport error "
                        f"({before} -> {now}); tx may have landed, not resending"
                    )
                continue
            raise
    raise RuntimeError(f"{label}: exhausted retries")


def _write_once(client, contract, function_name, args, label, expect, before):
    try:
        estimate = client.estimate_transaction_fees_for_write(
            address=contract, function_name=function_name, args=args, value=0
        )
    except Exception as exc:  # simulation reverts for blocked attacks
        print(f"  fee simulation reverted ({exc}); using generic fee estimate")
        estimate = client.estimate_transaction_fees()
    fees = {
        "distribution": estimate["distribution"],
        "feeValue": estimate["feeValue"],
        "messageAllocations": [],
    }
    print(f"  fee estimate (wei): {estimate['feeValue']}")
    tx_hash = tx_str(
        client.write_contract(
            address=contract, function_name=function_name, args=args, value=0, fees=fees
        )
    )
    print(f"  tx: {tx_hash}")
    print(f"  explorer: https://explorer-studio.genlayer.com/tx/{tx_hash}")
    receipt = client.wait_for_transaction_receipt(
        tx_hash, wait_until="finalized", interval=3000, retries=60
    )
    status = getattr(receipt, "status", "?")
    print(f"  receipt status: {status}")
    after = read_status(client, contract)
    print(f"  status after: {after}")
    if expect == "blocked" and after != before:
        print("  !! UNEXPECTED: blocked call changed state")
    if expect == "blocked" and after == before:
        print("  OK: attack blocked, state preserved")
    if expect == "ok" and after == before:
        print("  !! UNEXPECTED: valid call did not change state")
    return {"label": label, "tx": tx_hash, "receipt": str(status),
            "before": before, "after": after, "expect": expect}


def main() -> int:
    gate, decision = sys.argv[1], sys.argv[2]
    with open(KEY_PATH) as f:
        account = create_account(f.read().strip())
    assert account.address.lower() == EXPECTED_ADDRESS.lower(), "wallet mismatch"
    print(f"demo wallet: {account.address}")
    print(f"FixtureGate: {gate}")
    print(f"FixtureDecision: {decision}")
    client = create_client(chain=studionet, account=account)
    log = []

    print("\n===== FixtureGate: valid flow + forged attacks =====")
    log.append(write(client, gate, "finalize", [VALID], "A1 finalize-before-seal", "blocked"))
    log.append(write(client, gate, "seal", [INVALID_UPPER], "A2 seal-uppercase-commitment", "blocked"))
    log.append(write(client, gate, "seal", [VALID], "A3 seal-valid", "ok"))
    log.append(write(client, gate, "seal", [WRONG], "A4 seal-replay", "blocked"))
    log.append(write(client, gate, "finalize", [WRONG], "A5 finalize-mismatch", "blocked"))
    log.append(write(client, gate, "finalize", [VALID], "A6 finalize-valid", "ok"))
    log.append(write(client, gate, "finalize", [VALID], "A7 finalize-replay", "blocked"))

    print("\n===== FixtureDecision: consensus verdict + replay attacks =====")
    log.append(write(client, decision, "assess", ["x" * 1025], "D1 assess-oversized", "blocked"))
    log.append(write(client, decision, "assess", [EVIDENCE], "D2 assess-valid-consensus", "ok"))
    verdict = read_status(client, decision)
    print(f"  consensus verdict: {verdict} (must be ALLOW, DENY or REVIEW)")
    log.append(write(client, decision, "assess", [EVIDENCE], "D3 assess-replay", "blocked"))

    print("\n===== FINAL read_contract verification =====")
    print(f"  FixtureGate status(): {read_status(client, gate)} (expect FINALIZED)")
    print(f"  FixtureDecision status(): {read_status(client, decision)} (expect finite label)")
    print("\n=== DEMO SUMMARY (JSON) ===")
    print(json.dumps(log, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
