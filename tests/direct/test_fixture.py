"""Official Direct Mode fixture; no live network."""
import pytest

def test_state_guards(direct_deploy,direct_vm):
    c=direct_deploy("contracts/FixtureGate.py", sdk_version="v0.2.16")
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

@pytest.mark.parametrize("value",["","a"*63,"a"*65,"G"*64,"A"*64,"0x"+"a"*64])
def test_commitment_boundary(direct_deploy,direct_vm,value):
    c=direct_deploy("contracts/FixtureGate.py", sdk_version="v0.2.16")
    with direct_vm.expect_revert():
        c.seal(value)
    assert c.status()=="OPEN"

def test_wrong_sender(direct_deploy,direct_vm,direct_alice,direct_bob):
    direct_vm.sender=direct_alice
    c=direct_deploy("contracts/FixtureGate.py", sdk_version="v0.2.16")
    with direct_vm.prank(direct_bob):
        with direct_vm.expect_revert():
            c.seal("a"*64)
    assert c.status()=="OPEN"
    c.seal("a"*64)
    with direct_vm.prank(direct_bob):
        with direct_vm.expect_revert():
            c.finalize("a"*64)
    assert c.status()=="SEALED"
    c.finalize("a"*64)
    assert c.status()=="FINALIZED"

def test_finalize_before_seal(direct_deploy,direct_vm):
    c=direct_deploy("contracts/FixtureGate.py", sdk_version="v0.2.16")
    with direct_vm.expect_revert():
        c.finalize("a"*64)
    assert c.status()=="OPEN"
