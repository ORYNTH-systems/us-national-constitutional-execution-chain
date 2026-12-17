import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from verify_historical_event_evidence import verify_event_evidence


class HistoricalEventEvidenceTests(unittest.TestCase):

    def setUp(self):
        self.source = {
            "source_status": "VERIFIED",
            "source_span": "TEXT-LINES:1-1",
            "exact_quote": "Historical event evidence.",
        }

        self.assertion = {
            "assertion_id": "ASSERT-001",
            "claim_id": "CLAIM-001",
            "assertion_type": "PUBLICATION",
            "asserted_date": "1787-01-01",
            "asserted_date_precision": "DAY",
        }

        self.row = {
            "event_evidence_id": "EVENT-001",
            "assertion_id": "ASSERT-001",
            "claim_id": "CLAIM-001",
            "evidence_source_id": "SOURCE-001",
            "evidence_source_span": "TEXT-LINES:1-1",
            "evidence_exact_quote": "Historical event evidence.",
            "event_type": "PUBLICATION",
            "event_date": "1787-01-01",
            "event_date_precision": "DAY",
            "historical_actor_or_audience": "",
            "evidence_proposition": "Publication occurred.",
            "verification_result": "VERIFIED",
        }

        self.sources = {"SOURCE-001": self.source}

    def reject(self, expected):
        with self.assertRaisesRegex(ValueError, expected):
            verify_event_evidence(
                self.row, self.assertion, self.sources
            )

    def test_creation_cannot_substitute_for_publication(self):
        self.row["event_type"] = "CREATION"
        self.reject("Event type substitution")

    def test_publication_cannot_substitute_for_circulation(self):
        self.row["event_type"] = "PUBLICATION"
        self.assertion["assertion_type"] = "CIRCULATION"
        self.reject("Event type substitution")

    def test_unverified_source_rejected(self):
        self.source["source_status"] = "CANDIDATE"
        self.reject("Unverified event evidence source")

    def test_unknown_source_rejected(self):
        self.row["evidence_source_id"] = "MISSING"
        self.reject("Unknown event evidence source")

    def test_quotation_substitution_rejected(self):
        self.row["evidence_exact_quote"] = "Different quotation"
        self.reject("quotation mismatch")

    def test_date_substitution_rejected(self):
        self.row["event_date"] = "1788-01-01"
        self.reject("Event date mismatch")

    def test_circulation_requires_audience(self):
        self.row["event_type"] = "CIRCULATION"
        self.assertion["assertion_type"] = "CIRCULATION"
        self.reject("Missing historical actor or audience")

    def test_insufficient_evidence_rejected(self):
        self.row["verification_result"] = "INSUFFICIENT"
        self.reject("not verified")

    def test_contradicted_evidence_rejected(self):
        self.row["verification_result"] = "CONTRADICTED"
        self.reject("not verified")

    def test_matching_fields_do_not_establish_event(self):
        self.reject("substantiation not yet implemented")


if __name__ == "__main__":
    unittest.main()
