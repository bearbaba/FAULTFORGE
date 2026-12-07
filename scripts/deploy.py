#!/usr/bin/env python3
"""Deploy FAULTFORGE fixtures (FixtureGate + FixtureDecision) to Studionet.

Reads the Muse wallet key from its 0600 file (never prints it), asserts
the expected address, estimates fees, deploys both contracts and waits
for FINALIZED receipts. Prints tx hashes + contract addresses + explorer
links for the transcript. Re-running deploys fresh instances.

Run (after approval to execute repo code):
  ~/workspace/genlayer/portal-venv/bin/python scripts/deploy.py
"""

import json
import os
import sys

from genlayer_py import create_account, create_client, studionet

KEY_PATH = os.path.expanduser("~/.local/share/open-math/muse-agent.key")
EXPECTED_ADDRESS = "0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CONTRACTS = [
    ("FixtureGate", os.path.join(ROOT, "contracts", "FixtureGate.py")),
    ("FixtureDecision", os.path.join(ROOT, "contracts", "FixtureDecision.py")),
]


def tx_str(tx_hash) -> str:
    s = tx_hash.hex() if hasattr(tx_hash, "hex") else str(tx_hash)
    return s if s.startswith("0x") else "0x" + s


def main() -> int:
    with open(KEY_PATH) as f:
        account = create_account(f.read().strip())
    if account.address.lower() != EXPECTED_ADDRESS.lower():
        print(f"wallet mismatch: {account.address} != {EXPECTED_ADDRESS}")
        return 1
    print(f"deployer: {account.address}")

    client = create_client(chain=studionet, account=account)
    results = {}
    for name, path in CONTRACTS:
        with open(path, "rb") as f:
            code = f.read()
        print(f"\n=== deploy {name} ({len(code)} bytes) ===")
        estimate = client.estimate_transaction_fees()
        fees = {
            "distribution": estimate["distribution"],
            "feeValue": estimate["feeValue"],
            "messageAllocations": [],
        }
        print(f"fee estimate (wei): {estimate['feeValue']}")
        tx_hash = tx_str(client.deploy_contract(code=code, args=[], fees=fees))
        print(f"deploy tx: {tx_hash}")
        print(f"explorer: https://explorer-studio.genlayer.com/tx/{tx_hash}")
        receipt = client.wait_for_transaction_receipt(
            tx_hash, wait_until="finalized", interval=3000, retries=60
        )
        print(f"receipt status: {getattr(receipt, 'status', receipt)}")
        address = getattr(receipt, "recipient", None) or getattr(
            receipt, "contract_address", None
        )
        if address:
            print(f"contract address: {address}")
            print(f"explorer: https://explorer-studio.genlayer.com/address/{address}")
            status = client.read_contract(
                address=address, function_name="status", args=[]
            )
            print(f"initial status(): {status}")
        else:
            print("contract address: read it from the explorer tx page above")
        results[name] = {"deploy_tx": tx_hash, "address": address}

    print("\n=== DEPLOY SUMMARY (JSON) ===")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
