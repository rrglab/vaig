"""SkillSpector evidence adapter for VAIG; never an authorization surface."""
from dataclasses import dataclass
from enum import Enum
from typing import Mapping
import re

SHA256 = re.compile(r"^[0-9a-f]{64}$")


class SkillRiskState(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    BLOCKED = "BLOCKED"
    REVIEW_ELIGIBLE = "REVIEW_ELIGIBLE"


@dataclass(frozen=True)
class SkillRiskSignal:
    state: SkillRiskState
    source_digest_sha256: str
    scanner_version: str
    reason: str
    execution_authority: bool = False
    installation_approval: bool = False
    requires_reht_clearance: bool = True


def evaluate_skillspector_evidence(
    evidence: Mapping[str, object],
    *,
    expected_source_digest: str,
    expected_scanner_version: str,
    trusted_collector_verified: bool = False,
) -> SkillRiskSignal:
    """Review eligibility only; not a permit, certificate or install approval.

    trusted_collector_verified must come from an independently authenticated
    collector; never accept the skill's or scan report's own claim of trust.
    """
    if not isinstance(expected_source_digest, str) or not SHA256.fullmatch(expected_source_digest):
        raise ValueError("expected_source_digest must be lowercase SHA-256 hex")
    if not isinstance(expected_scanner_version, str) or not expected_scanner_version.strip():
        raise ValueError("expected_scanner_version must be pinned")
    state, reason = SkillRiskState.UNVERIFIED, "unverified_scan_evidence"
    if trusted_collector_verified and isinstance(evidence, Mapping):
        bound = (
            evidence.get("schema") == "reht.skillspector.preinstall.v1"
            and evidence.get("scanner") == "NVIDIA/SkillSpector"
            and evidence.get("source_digest_sha256") == expected_source_digest
            and evidence.get("scanner_version") == expected_scanner_version
            and evidence.get("authorization") == "NOT_GRANTED"
        )
        if bound:
            state, reason = (SkillRiskState.REVIEW_ELIGIBLE, "clean_scan_requires_independent_approval") if (
                evidence.get("passed") is True
                and evidence.get("reason") == "scan_passed_not_authorized"
            ) else (SkillRiskState.BLOCKED, "scanner_rejected_component")
        else:
            reason = "scan_binding_invalid"
    return SkillRiskSignal(state, expected_source_digest, expected_scanner_version, reason)
