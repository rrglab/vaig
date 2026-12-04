"""VAIG assessment-only terminology for use at external integration boundaries.

Legacy AARM verdicts remain inside VAIG for compatibility. Never expose their
ALLOW/DENY/HALT vocabulary as a new consumer's authorization API.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from vaig.aarm import AARMDecision, AARMVerdict


class AssessmentFinding(str, Enum):
    SUPPORTED = "SUPPORTED"
    SUGGEST_MODIFICATION = "SUGGEST_MODIFICATION"
    UNCERTAIN = "UNCERTAIN"
    RECOMMEND_REVIEW = "RECOMMEND_REVIEW"
    CONCERN = "CONCERN"
    CRITICAL_RISK = "CRITICAL_RISK"


_LEGACY_TO_FINDING = {
    AARMVerdict.ALLOW: AssessmentFinding.SUPPORTED,
    AARMVerdict.MODIFY: AssessmentFinding.SUGGEST_MODIFICATION,
    AARMVerdict.DEFER: AssessmentFinding.UNCERTAIN,
    AARMVerdict.STEP_UP: AssessmentFinding.RECOMMEND_REVIEW,
    AARMVerdict.DENY: AssessmentFinding.CONCERN,
    AARMVerdict.HALT: AssessmentFinding.CRITICAL_RISK,
}


@dataclass(frozen=True)
class VAIGAssessment:
    """Analysis only, no clearance, permit or authorization verdict fields."""

    finding: AssessmentFinding
    rationale: str
    evidence_digest: str
    assessment_digest: str
    recommendations: tuple[str, ...] = ()
    authority: str = "NONE"

    def __post_init__(self) -> None:
        if self.authority != "NONE":
            raise ValueError("VAIG assessments cannot carry execution authority")
        if not isinstance(self.finding, AssessmentFinding):
            raise TypeError("finding must use VAIG assessment vocabulary")

    @property
    def is_authorization(self) -> bool:
        return False


def from_legacy_aarm(decision: AARMDecision) -> VAIGAssessment:
    """One-way, deliberately lossy mapping of legacy AARM evaluation results.

    The legacy verdict and its action-like words do not escape this boundary.
    No inverse conversion to an REHT decision or permit is provided.
    """
    if not isinstance(decision, AARMDecision):
        raise TypeError("expected AARM evaluation result")
    if decision.execution_authority or not decision.requires_reht_clearance:
        raise ValueError("VAIG cannot promote evaluation into clearance")
    finding: Optional[AssessmentFinding] = _LEGACY_TO_FINDING.get(decision.verdict)
    if finding is None:
        raise ValueError("unknown legacy evaluation verdict")
    return VAIGAssessment(
        finding=finding,
        rationale=decision.reason,
        evidence_digest=decision.signal_digest,
        assessment_digest=decision.decision_digest,
        recommendations=tuple(decision.constraints),
    )
