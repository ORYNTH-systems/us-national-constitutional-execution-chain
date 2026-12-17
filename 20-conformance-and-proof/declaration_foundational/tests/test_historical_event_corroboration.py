import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from historical_event_corroboration import verify_corroboration


class HistoricalEventCorroborationTests(unittest.TestCase):

    def setUp(self):
        self.assertion = {
            "assertion_id": "SYNTH-ASSERT-001",
            "claim_id": "SYNTH-CLAIM-001",
            "assertion_type": "PUBLICATION",
            "asserted_date": "1787-01-01",
            "asserted_date_precision": "DAY",
        }

        self.primary = {
            "assertion_id": "SYNTH-ASSERT-001",
            "claim_id": "SYNTH-CLAIM-001",
            "event_type": "PUBLICATION",
            "event_date": "1787-01-01",
            "event_date_precision": "DAY",
            "verification_result": "VERIFIED",
            "evidence_source_id": "SYNTH-SOURCE-A",
            "provenance_group": "SYNTH-ARCHIVE-A",
            "derived_from_source_ids": [],
            "historical_actor_or_audience": "",
        }

        self.secondary = dict(self.primary)
        self.secondary.update({
            "evidence_source_id": "SYNTH-SOURCE-B",
            "provenance_group": "SYNTH-ARCHIVE-B",
            "derived_from_source_ids": [],
        })

        self.primary_bytes = b"Independent synthetic source A"
        self.secondary_bytes = b"Independent synthetic source B"
        self.contradictions = []

    def verify(self):
        return verify_corroboration(
            self.assertion,
            self.primary,
            self.secondary,
            self.primary_bytes,
            self.secondary_bytes,
            self.contradictions,
        )

    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message):
            self.verify()

    def test_distinct_synthetic_sources_pass_consistency(self):
        result = self.verify()
        self.assertEqual(result["event_consistency"], "PASS")

    def test_corroboration_does_not_authorize_admission(self):
        self.assertFalse(self.verify()["admission_authorized"])

    def test_independence_not_conclusively_established(self):
        self.assertFalse(
            self.verify()["independence_conclusively_established"]
        )

    def test_identical_source_ids_rejected(self):
        self.secondary["evidence_source_id"] = "SYNTH-SOURCE-A"
        self.reject("Identical evidence source identity")

    def test_identical_archived_bytes_rejected(self):
        self.secondary_bytes = self.primary_bytes
        self.reject("Duplicate archived source bytes")

    def test_shared_provenance_rejected(self):
        self.secondary["provenance_group"] = "SYNTH-ARCHIVE-A"
        self.reject("Shared provenance group")

    def test_derivative_secondary_rejected(self):
        self.secondary["derived_from_source_ids"] = [
            "SYNTH-SOURCE-A"
        ]
        self.reject("Derivative source relationship")

    def test_derivative_primary_rejected(self):
        self.primary["derived_from_source_ids"] = [
            "SYNTH-SOURCE-B"
        ]
        self.reject("Derivative source relationship")

    def test_creation_cannot_prove_publication(self):
        self.secondary["event_type"] = "CREATION"
        self.reject("Event-specific evidence mismatch")

    def test_publication_cannot_prove_circulation(self):
        self.assertion["assertion_type"] = "CIRCULATION"
        self.reject("Event-specific evidence mismatch")

    def test_publication_cannot_prove_availability(self):
        self.assertion["assertion_type"] = "AVAILABILITY"
        self.reject("Event-specific evidence mismatch")

    def test_conflicting_event_date_rejected(self):
        self.secondary["event_date"] = "1788-01-01"
        self.reject("Event date mismatch")

    def test_missing_circulation_audience_rejected(self):
        self.assertion["assertion_type"] = "CIRCULATION"
        self.primary["event_type"] = "CIRCULATION"
        self.secondary["event_type"] = "CIRCULATION"
        self.reject("Missing actor or audience")

    def test_different_circulation_audiences_rejected(self):
        self.assertion["assertion_type"] = "CIRCULATION"
        self.primary["event_type"] = "CIRCULATION"
        self.secondary["event_type"] = "CIRCULATION"
        self.primary["historical_actor_or_audience"] = "ACTOR-A"
        self.secondary["historical_actor_or_audience"] = "ACTOR-B"
        self.reject("Actor or audience mismatch")

    def test_unresolved_material_contradiction_rejected(self):
        self.contradictions = [{
            "assertion_id": "SYNTH-ASSERT-001",
            "materiality": "MATERIAL",
            "resolution": "UNRESOLVED",
        }]
        self.reject("Unresolved material contradiction")

    def test_resolved_contradiction_does_not_block_consistency(self):
        self.contradictions = [{
            "assertion_id": "SYNTH-ASSERT-001",
            "materiality": "MATERIAL",
            "resolution": "RESOLVED",
        }]
        self.assertEqual(
            self.verify()["contradiction_gate"], "PASS"
        )

    def test_nonmaterial_contradiction_does_not_block(self):
        self.contradictions = [{
            "assertion_id": "SYNTH-ASSERT-001",
            "materiality": "NONMATERIAL",
            "resolution": "UNRESOLVED",
        }]
        self.assertEqual(
            self.verify()["contradiction_gate"], "PASS"
        )

    def test_causation_and_authority_remain_blocked(self):
        result = self.verify()
        self.assertEqual(
            result["historical_causation"], "NOT_ESTABLISHED"
        )
        self.assertEqual(
            result["legal_effect"], "NONE_INFERRED"
        )


if __name__ == "__main__":
    unittest.main()
