import unittest
from vaig.skill_security import SkillRiskState, evaluate_skillspector_evidence


class SkillSecurityTests(unittest.TestCase):
    digest = "a" * 64

    def evidence(self):
        return dict(schema="reht.skillspector.preinstall.v1", scanner="NVIDIA/SkillSpector",
                    source_digest_sha256=self.digest, scanner_version="pinned-1",
                    authorization="NOT_GRANTED", passed=True,
                    reason="scan_passed_not_authorized")

    def check(self, report, trusted=True):
        return evaluate_skillspector_evidence(report, expected_source_digest=self.digest,
                                             expected_scanner_version="pinned-1",
                                             trusted_collector_verified=trusted)

    def test_trusted_clean_is_review_only(self):
        value = self.check(self.evidence())
        self.assertEqual(value.state, SkillRiskState.REVIEW_ELIGIBLE)
        self.assertFalse(value.execution_authority)
        self.assertFalse(value.installation_approval)
        self.assertTrue(value.requires_reht_clearance)

    def test_untrusted_scan_cannot_pass(self):
        self.assertEqual(self.check(self.evidence(), False).state, SkillRiskState.UNVERIFIED)

    def test_wrong_digest_cannot_pass(self):
        report = self.evidence()
        report["source_digest_sha256"] = "b" * 64
        self.assertEqual(self.check(report).state, SkillRiskState.UNVERIFIED)

    def test_wrong_version_cannot_pass(self):
        report = self.evidence()
        report["scanner_version"] = "other"
        self.assertEqual(self.check(report).state, SkillRiskState.UNVERIFIED)

    def test_scanner_failure_blocks(self):
        report = self.evidence()
        report["passed"] = False
        self.assertEqual(self.check(report).state, SkillRiskState.BLOCKED)

    def test_forged_authority_cannot_pass(self):
        report = self.evidence()
        report["authorization"] = "ALLOW"
        self.assertEqual(self.check(report).state, SkillRiskState.UNVERIFIED)

    def test_invalid_digest_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_skillspector_evidence({}, expected_source_digest="bad",
                                           expected_scanner_version="pinned-1")


if __name__ == "__main__":
    unittest.main()
