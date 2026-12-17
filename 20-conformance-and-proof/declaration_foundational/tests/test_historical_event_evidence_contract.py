import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from historical_event_evidence_contract import verify_positive_event_contract


class PositiveHistoricalEventContractTests(unittest.TestCase):
    def setUp(self):
        self.archived = b"Publication recorded on January 1, 1787.\n"
        self.quote = "Publication recorded on January 1, 1787."

        self.source = {
            "source_id": "SYNTH-SOURCE-001",
            "source_status": "VERIFIED",
            "source_sha256": hashlib.sha256(
                self.archived
            ).hexdigest().upper(),
            "source_span": "TEXT-LINES:1-1",
            "exact_quote": self.quote,
        }

        self.assertion = {
            "assertion_id": "SYNTH-ASSERT-001",
            "claim_id": "SYNTH-CLAIM-001",
            "assertion_type": "PUBLICATION",
            "asserted_date": "1787-01-01",
            "asserted_date_precision": "DAY",
        }

        self.evidence = {
            "event_evidence_id": "SYNTH-EVENT-001",
            "assertion_id": "SYNTH-ASSERT-001",
            "claim_id": "SYNTH-CLAIM-001",
            "evidence_source_id": "SYNTH-SOURCE-001",
            "evidence_source_span": "TEXT-LINES:1-1",
            "evidence_exact_quote": self.quote,
            "event_type": "PUBLICATION",
            "event_date": "1787-01-01",
            "event_date_precision": "DAY",
            "historical_actor_or_audience": "",
            "evidence_proposition": "Synthetic publication event",
            "verification_result": "VERIFIED",
        }

    def verify(self):
        return verify_positive_event_contract(
            self.evidence,
            self.assertion,
            self.source,
            self.archived,
        )

    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message):
            self.verify()

    def test_matching_synthetic_evidence_passes_integrity(self):
        self.assertEqual(self.verify()["integrity"], "PASS")

    def test_matching_evidence_does_not_authorize_admission(self):
        result = self.verify()
        self.assertFalse(result["admission_authorized"])
        self.assertEqual(result["historical_substantiation"], "INSUFFICIENT")

    def test_creation_cannot_substitute_for_publication(self):
        self.evidence["event_type"] = "CREATION"
        self.reject("Event substitution rejected")

    def test_publication_cannot_substitute_for_circulation(self):
        self.assertion["assertion_type"] = "CIRCULATION"
        self.reject("Event substitution rejected")

    def test_publication_cannot_substitute_for_availability(self):
        self.assertion["assertion_type"] = "AVAILABILITY"
        self.reject("Event substitution rejected")

    def test_modified_archived_bytes_rejected(self):
        self.archived = b"Modified source.\n"
        self.reject("digest mismatch")

    def test_wrong_quotation_rejected(self):
        self.evidence["evidence_exact_quote"] = "False quotation"
        self.reject("quotation does not equal selected span")

    def test_wrong_span_rejected(self):
        self.evidence["evidence_source_span"] = "TEXT-LINES:2-2"
        self.reject("source span mismatch")

    def test_wrong_source_identity_rejected(self):
        self.evidence["evidence_source_id"] = "OTHER-SOURCE"
        self.reject("Source identity mismatch")

    def test_wrong_claim_identity_rejected(self):
        self.evidence["claim_id"] = "OTHER-CLAIM"
        self.reject("Claim identity mismatch")

    def test_wrong_date_rejected(self):
        self.evidence["event_date"] = "1788-01-01"
        self.reject("date mismatch")

    def test_circulation_without_audience_rejected(self):
        self.assertion["assertion_type"] = "CIRCULATION"
        self.evidence["event_type"] = "CIRCULATION"
        self.reject("Historical actor or audience missing")

    def test_unverified_source_rejected(self):
        self.source["source_status"] = "CANDIDATE"
        self.reject("Source not verified")

    def test_insufficient_evidence_status_rejected(self):
        self.evidence["verification_result"] = "INSUFFICIENT"
        self.reject("not verified")

    def test_causation_and_authority_never_promoted(self):
        result = self.verify()
        self.assertEqual(result["historical_causation"], "NOT_ESTABLISHED")
        self.assertEqual(result["legal_effect"], "NONE_INFERRED")


if __name__ == "__main__":
    unittest.main()
