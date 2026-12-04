import pytest

from vaig.judge_reliability import (
    EvaluationEvidence,
    JudgeGateState,
    JudgeReliabilityPolicy,
    JudgeReliabilityRequest,
    assess_judge_reliability,
)


@pytest.mark.parametrize(
    "evidence",
    [
        EvaluationEvidence.EXECUTABLE_GROUND_TRUTH,
        EvaluationEvidence.DETERMINISTIC_ASSERTION,
        EvaluationEvidence.TRACE_GROUNDED,
    ],
)
def test_grounded_evidence_is_release_eligible(evidence):
    result = assess_judge_reliability(JudgeReliabilityRequest(evidence=evidence))

    assert result.state == JudgeGateState.RELEASE_EVIDENCE
    assert result.release_eligible is True
    assert result.requires_grounded_run is False


def test_llm_judge_alone_is_never_release_evidence():
    result = assess_judge_reliability(
        JudgeReliabilityRequest(
            evidence=EvaluationEvidence.LLM_JUDGE,
            score_delta=1.5,
        ),
        JudgeReliabilityPolicy(calibrated_uncertainty=0.2),
    )

    assert result.state == JudgeGateState.DIAGNOSTIC_ONLY
    assert result.release_eligible is False
    assert result.requires_grounded_run is True
    assert "llm_judge_is_not_release_evidence" in result.reasons


def test_close_candidate_delta_returns_insufficient_evidence():
    result = assess_judge_reliability(
        JudgeReliabilityRequest(
            evidence=EvaluationEvidence.LLM_JUDGE,
            score_delta=0.15,
        ),
        JudgeReliabilityPolicy(calibrated_uncertainty=0.2),
    )

    assert result.state == JudgeGateState.INSUFFICIENT_EVIDENCE
    assert result.release_eligible is False
    assert result.requires_grounded_run is True
    assert "candidate_delta_within_calibrated_uncertainty" in result.reasons


def test_stale_calibration_after_material_change_returns_insufficient_evidence():
    result = assess_judge_reliability(
        JudgeReliabilityRequest(
            evidence=EvaluationEvidence.LLM_JUDGE,
            calibration_current=False,
            judge_changed=True,
        )
    )

    assert result.state == JudgeGateState.INSUFFICIENT_EVIDENCE
    assert result.requires_grounded_run is True
    assert "judge_calibration_stale" in result.reasons


def test_negative_uncertainty_is_rejected():
    with pytest.raises(ValueError, match="calibrated_uncertainty"):
        JudgeReliabilityPolicy(calibrated_uncertainty=-0.1)
