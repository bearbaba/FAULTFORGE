"""Official Direct Mode adapter; separately executed, no live network."""
from pathlib import Path
from genlayer_test import direct_deploy, direct_vm, direct_create_address
import pytest

def test_state_guards(direct_deploy,direct_vm):
    c=direct_deploy("contracts/FixtureGate.py")
    assert c.status()=="OPEN"
    c.seal("a"*64)
    assert c.status()=="SEALED"
    with direct_vm.expect_revert():
        c.seal("b"*64)
    with direct_vm.expect_revert():
        c.finalize("b"*64)
    assert c.status()=="SEALED"
    c.finalize("a"*64)
    assert c.status()=="FINALIZED"
    with direct_vm.expect_revert():
        c.finalize("a"*64)
