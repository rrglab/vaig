from dataclasses import dataclass
from enum import Enum
from typing import Optional


class EvaluationEvidence(str, Enum):
    EXECUTABLE_GROUND_TRUTH = "EXECUTABLE_GROUND_TRUTH"
    DETERMINISTIC_ASSERTION = "DETERMINISTIC_ASSERTION"
    TRACE_GROUNDED = "TRACE_GROUNDED"
    LLM_JUDGE = "LLM_JUDGE"


class JudgeGateState(str, Enum):
    RELEASE_EVIDENCE = "RELEASE_EVIDENCE"
    DIAGNOSTIC_ONLY = "DIAGNOSTIC_ONLY"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


@dataclass(frozen=True)
class JudgeReliabilityPolicy:
    calibrated_uncertainty: float = 0.0
    require_recalibration_on_change: bool = True

    def __post_init__(self) -> None:
        if self.calibrated_uncertainty < 0:
            raise ValueError("calibrated_uncertainty must be >= 0")


@dataclass(frozen=True)
class JudgeReliabilityRequest:
    evidence: EvaluationEvidence
    score_delta: Optional[float] = None
    calibration_current: bool = True
    candidate_changed: bool = False
    judge_changed: bool = False
    simulator_changed: bool = False
    task_distribution_changed: bool = False


@dataclass(frozen=True)
class JudgeReliabilityResult:
    state: JudgeGateState
    release_eligible: bool
    requires_grounded_run: bool
    reasons: tuple[str, ...]


def assess_judge_reliability(
    request: JudgeReliabilityRequest,
    policy: JudgeReliabilityPolicy = JudgeReliabilityPolicy(),
) -> JudgeReliabilityResult:
    """Classify evaluation evidence without granting authority to an LLM judge."""
    changed = (
        request.candidate_changed
        or request.judge_changed
        or request.simulator_changed
        or request.task_distribution_changed
    )

    if request.evidence == EvaluationEvidence.LLM_JUDGE:
        reasons = ["llm_judge_is_not_release_evidence"]

        if policy.require_recalibration_on_change and changed and not request.calibration_current:
            reasons.append("judge_calibration_stale")
            return JudgeReliabilityResult(
                state=JudgeGateState.INSUFFICIENT_EVIDENCE,
                release_eligible=False,
                requires_grounded_run=True,
                reasons=tuple(reasons),
            )

        if (
            request.score_delta is not None
            and abs(request.score_delta) <= policy.calibrated_uncertainty
        ):
            reasons.append("candidate_delta_within_calibrated_uncertainty")
            return JudgeReliabilityResult(
                state=JudgeGateState.INSUFFICIENT_EVIDENCE,
                release_eligible=False,
                requires_grounded_run=True,
                reasons=tuple(reasons),
            )

        return JudgeReliabilityResult(
            state=JudgeGateState.DIAGNOSTIC_ONLY,
            release_eligible=False,
            requires_grounded_run=True,
            reasons=tuple(reasons),
        )

    return JudgeReliabilityResult(
        state=JudgeGateState.RELEASE_EVIDENCE,
        release_eligible=True,
        requires_grounded_run=False,
        reasons=(),
    )
