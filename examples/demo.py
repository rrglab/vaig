from vaig.skill_security import SkillRiskState, evaluate_skillspector_evidence
result = evaluate_skillspector_evidence({}, expected_source_digest="a" * 64, expected_scanner_version="1.0")
assert result.state is SkillRiskState.UNVERIFIED
assert not result.execution_authority and not result.installation_approval
print(result.state.value, result.reason)
