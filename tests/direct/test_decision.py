import pytest

ALLOW='{"decision":"ALLOW","citation":"E1"}'
DENY='{"decision":"DENY","citation":"E1"}'

def deploy(direct_deploy):
    return direct_deploy("contracts/FixtureDecision.py", sdk_version="v0.2.16")

@pytest.mark.parametrize("raw,expected",[
    (ALLOW,"ALLOW"),(DENY,"DENY"),("not json","REVIEW"),
    ('{"decision":"ALLOW","citation":"E9"}',"REVIEW"),
    ('{"decision":"DENY","decision":"ALLOW","citation":"E1"}',"REVIEW"),
    ('{"decision":"ALLOW","citation":"E1","extra":true}',"REVIEW"),
    ("[]","REVIEW"),
])
def test_mocked_output_boundary(direct_deploy,direct_vm,raw,expected):
    direct_vm.mock_llm(r"(?s).*Classify synthetic evidence.*",raw)
    c=deploy(direct_deploy)
    c.assess("synthetic test evidence")
    assert c.status()==expected

def test_equivalent_normalized_decision(direct_deploy,direct_vm):
    direct_vm.mock_llm(r"(?s).*Classify synthetic evidence.*",ALLOW)
    c=deploy(direct_deploy)
    c.assess("synthetic test evidence")
    direct_vm.clear_mocks()
    direct_vm.mock_llm(r"(?s).*Classify synthetic evidence.*",' { "citation": "E1", "decision": "ALLOW" } ')
    assert direct_vm.run_validator() is True

@pytest.mark.parametrize("raw",[DENY,"not json",'{"decision":"ALLOW","citation":"E9"}'])
def test_dissent_or_invalid_validator_output(direct_deploy,direct_vm,raw):
    direct_vm.mock_llm(r"(?s).*Classify synthetic evidence.*",ALLOW)
    c=deploy(direct_deploy)
    c.assess("synthetic test evidence")
    direct_vm.clear_mocks()
    direct_vm.mock_llm(r"(?s).*Classify synthetic evidence.*",raw)
    assert direct_vm.run_validator() is False
    # Callback replay is an observation, not a network transaction rollback.
    assert c.status()=="ALLOW"
