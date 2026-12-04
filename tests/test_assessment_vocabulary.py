"""Public VAIG vocabulary boundary tests; no REHT integration required."""
from dataclasses import asdict
import unittest

from vaig.aarm import AARMDecision, AARMVerdict
from vaig.assessment_vocabulary import AssessmentFinding, VAIGAssessment, from_legacy_aarm


class VocabularyTests(unittest.TestCase):
    def decision(self, verdict):
        return AARMDecision(verdict=verdict, reason="legacy evaluation",
                            signal_digest="a"*64, decision_digest="b"*64)

    def test_all_legacy_labels_map_to_assessments(self):
        expected = {
            AARMVerdict.ALLOW: AssessmentFinding.SUPPORTED,
            AARMVerdict.MODIFY: AssessmentFinding.SUGGEST_MODIFICATION,
            AARMVerdict.DEFER: AssessmentFinding.UNCERTAIN,
            AARMVerdict.STEP_UP: AssessmentFinding.RECOMMEND_REVIEW,
            AARMVerdict.DENY: AssessmentFinding.CONCERN,
            AARMVerdict.HALT: AssessmentFinding.CRITICAL_RISK,
        }
        for old, finding in expected.items():
            with self.subTest(old=old):
                value = from_legacy_aarm(self.decision(old))
                self.assertEqual(value.finding, finding)
                self.assertEqual(value.authority, "NONE")
                self.assertFalse(value.is_authorization)

    def test_external_schema_has_no_execution_fields(self):
        fields = asdict(from_legacy_aarm(self.decision(AARMVerdict.ALLOW)))
        self.assertFalse({"verdict","allow","can_execute","clearance","permit","execution_authority"}.intersection(fields))

    def test_reject_forced_authority(self):
        with self.assertRaises(ValueError):
            VAIGAssessment(AssessmentFinding.SUPPORTED, "x", "a", "b", authority="ALLOW")

    def test_reject_fake_verdict_type(self):
        with self.assertRaises(TypeError):
            VAIGAssessment("ALLOW", "x", "a", "b")


if __name__ == "__main__":
    unittest.main()
