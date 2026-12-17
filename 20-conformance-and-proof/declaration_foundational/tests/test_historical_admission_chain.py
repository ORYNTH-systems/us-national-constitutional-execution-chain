"""Synthetic admission-chain verification; no historical assertions."""
import csv
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

PROOF = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROOF))

from verify_historical_admission import (
    BASE, FILES, verify_historical_admission
)


class HistoricalAdmissionChainTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

        for filename in [
            *FILES.values(),
            "DECLARATION_RELATIONSHIP_ADJUDICATION.csv",
        ]:
            shutil.copy2(BASE / filename, self.base / filename)

        with (
            self.base / "DECLARATION_RELATIONSHIP_ADJUDICATION.csv"
        ).open(newline="", encoding="utf-8-sig") as f:
            canonical = next(csv.DictReader(f))

        self.fid = canonical["foundational_id"]
        self.ref = canonical["constitutional_reference"]

        archive = self.base / "evidence" / "historical"
        archive.mkdir(parents=True)

        self.document = archive / "synthetic.txt"
        raw = b"Synthetic historical evidence passage.\n"
        self.document.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest().upper()

        self.url = "https://example.org/synthetic-test-only"

        metadata = {
            "sha256": digest,
            "source_url": self.url,
            "file": self.document.name,
            "retrieved_utc": "2026-11-17T00:00:00Z",
        }

        self.document.with_name(
            self.document.name + ".acquisition.json"
        ).write_text(json.dumps(metadata), encoding="utf-8")

        self.source = {
            "source_id": "SYN-SRC-001",
            "document_title": "Synthetic test document",
            "author_or_issuing_body": "Test fixture",
            "document_date": "1776-07-04",
            "date_precision": "DAY",
            "document_type": "SYNTHETIC",
            "repository_or_archive": "Local test fixture",
            "canonical_url": self.url,
            "local_evidence_path": "evidence/historical/synthetic.txt",
            "source_sha256": digest,
            "source_span": "TEXT-LINES:1-1",
            "exact_quote": "Synthetic historical evidence passage.",
            "source_authenticity": "VERIFIED",
            "content_verification": "VERIFIED",
            "chronology_verification": "VERIFIED",
            "source_status": "VERIFIED",
            "verification_notes": "Synthetic integrity test only",
        }

        self.claim = {
            "claim_id": "SYN-CLM-001",
            "foundational_id": self.fid,
            "constitutional_reference": self.ref,
            "source_id": "SYN-SRC-001",
            "claim_type": "SYNTHETIC",
            "historical_proposition": "Synthetic test proposition",
            "evidence_direction": "SYNTHETIC",
            "source_span": "TEXT-LINES:1-1",
            "evidence_rationale": "Synthetic test rationale",
            "chronology_assessment": "NOT_ESTABLISHED",
            "causation_assessment": "NOT_ESTABLISHED",
            "claim_status": "SUPPORTED",
            "document_event_type": "CREATION",
            "availability_date": "1776-07-04",
            "availability_date_precision": "DAY",
            "constitutional_event_date": "1787-09-17",
            "chronology_evidence_reference": "SYN-SRC-001",
        }

        self.assertion = {
            "assertion_id": "SYN-CHR-001",
            "claim_id": self.claim["claim_id"],
            "chronology_source_id": self.source["source_id"],
            "chronology_source_span": self.source["source_span"],
            "chronology_exact_quote": self.source["exact_quote"],
            "assertion_type": self.claim["document_event_type"],
            "asserted_date": self.claim["availability_date"],
            "asserted_date_precision": self.claim["availability_date_precision"],
            "historical_proposition": "Synthetic date proposition",
            "evidence_explanation": "Synthetic fixture only",
            "source_independence_assessment": "PASS",
            "reviewer": "Synthetic chronology reviewer",
            "review_date": "2026-11-17",
            "review_decision": "ADMITTED",
            "review_rationale": "Synthetic structural verification only",
            "causation_assessment": "NOT_ESTABLISHED",
            "legal_effect": "NONE_INFERRED",
        }

        self.assertion_rows = [self.assertion]

        self.admission = {
            "admission_id": "SYN-ADM-001",
            "claim_id": "SYN-CLM-001",
            "source_id": "SYN-SRC-001",
            "reviewer": "Synthetic test reviewer",
            "review_date": "2026-11-17",
            "provenance_check": "PASS",
            "content_check": "PASS",
            "chronology_check": "PASS",
            "relevance_check": "PASS",
            "independence_check": "PASS",
            "admission_decision": "ADMITTED",
            "decision_rationale": "Synthetic structural test only",
            "historical_causation": "NOT_ESTABLISHED",
            "legal_effect": "NONE_INFERRED",
        }

    def write(self, key, rows):
        filename = FILES[key]
        with (BASE / filename).open(
            newline="", encoding="utf-8-sig"
        ) as f:
            fields = csv.DictReader(f).fieldnames

        with (self.base / filename).open(
            "w", newline="", encoding="utf-8"
        ) as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def verify(self, admissions=None):
        self.write("sources", [self.source])
        self.write("claims", [self.claim])
        self.write(
            "admissions",
            [self.admission] if admissions is None else admissions,
        )
        from verify_chronology_assertions import FIELDS, REGISTER

        with (self.base / REGISTER).open(
            "w", newline="", encoding="utf-8"
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(self.assertion_rows)

        return verify_historical_admission(self.base)

    def test_impossible_document_date_rejected(self):
        self.source["document_date"] = "1776-02-30"

        with self.assertRaisesRegex(
            ValueError, "Invalid historical calendar date"
        ):
            self.verify()

    def test_date_precision_mismatch_rejected(self):
        self.source["date_precision"] = "YEAR"

        with self.assertRaisesRegex(
            ValueError, "Document date/precision mismatch"
        ):
            self.verify()

    def test_valid_year_precision_accepted(self):
        self.source["document_date"] = "1776"
        self.source["date_precision"] = "YEAR"

        result = self.verify()
        self.assertEqual(result["sources"], 1)

    def test_valid_month_precision_accepted(self):
        self.source["document_date"] = "1776-07"
        self.source["date_precision"] = "MONTH"

        result = self.verify()
        self.assertEqual(result["sources"], 1)

    def test_approximate_date_requires_adjudication(self):
        self.source["date_precision"] = "APPROXIMATE"

        with self.assertRaisesRegex(
            ValueError, "requires separate adjudication"
        ):
            self.verify()

    def test_missing_chronology_evidence_rejected(self):
        self.claim["chronology_evidence_reference"] = ""

        with self.assertRaisesRegex(
            ValueError, "Historical chronology evidence incomplete"
        ):
            self.verify()

    def test_invalid_document_event_type_rejected(self):
        self.claim["document_event_type"] = "UNRECOGNIZED"
        self.assertion["assertion_type"] = self.claim["document_event_type"]

        with self.assertRaisesRegex(
            ValueError, "Invalid historical document event type"
        ):
            self.verify()

    def test_invalid_availability_date_rejected(self):
        self.claim["availability_date"] = "1776-02-30"
        self.assertion["asserted_date"] = self.claim["availability_date"]

        with self.assertRaisesRegex(
            ValueError, "Invalid historical calendar date"
        ):
            self.verify()

    def test_unknown_availability_precision_rejected(self):
        self.claim["availability_date_precision"] = "UNKNOWN"
        self.assertion["asserted_date_precision"] = self.claim["availability_date_precision"]

        with self.assertRaisesRegex(
            ValueError, "Unresolved historical availability date"
        ):
            self.verify()

    def test_invalid_constitutional_event_date_rejected(self):
        self.claim["constitutional_event_date"] = "1787-02-30"

        with self.assertRaisesRegex(
            ValueError, "Invalid historical calendar date"
        ):
            self.verify()

    def test_post_event_availability_rejected(self):
        self.claim["availability_date"] = "1790-01-01"
        self.assertion["asserted_date"] = self.claim["availability_date"]

        with self.assertRaisesRegex(
            ValueError, "Prior historical availability not established"
        ):
            self.verify()

    def test_same_day_availability_not_assumed_prior(self):
        self.claim["availability_date"] = "1787-09-17"
        self.assertion["asserted_date"] = self.claim["availability_date"]

        with self.assertRaisesRegex(
            ValueError, "Prior historical availability not established"
        ):
            self.verify()

    def test_overlapping_year_precision_rejected(self):
        self.claim["availability_date"] = "1787"
        self.assertion["asserted_date"] = self.claim["availability_date"]
        self.claim["availability_date_precision"] = "YEAR"
        self.assertion["asserted_date_precision"] = self.claim["availability_date_precision"]

        with self.assertRaisesRegex(
            ValueError, "Prior historical availability not established"
        ):
            self.verify()

    def test_prior_year_precision_accepted(self):
        self.claim["availability_date"] = "1776"
        self.assertion["asserted_date"] = self.claim["availability_date"]
        self.claim["availability_date_precision"] = "YEAR"
        self.assertion["asserted_date_precision"] = self.claim["availability_date_precision"]

        result = self.verify()
        self.assertEqual(result["admissions"], 1)

    def test_retrospective_requires_explicit_classification(self):
        self.claim["document_event_type"] = "RETROSPECTIVE_ANALYSIS"
        self.assertion["assertion_type"] = self.claim["document_event_type"]
        self.claim["availability_date"] = "1790-01-01"
        self.assertion["asserted_date"] = self.claim["availability_date"]

        with self.assertRaisesRegex(
            ValueError, "Retrospective evidence requires explicit classification"
        ):
            self.verify()

    def test_explicit_retrospective_analysis_allowed(self):
        self.claim["document_event_type"] = "RETROSPECTIVE_ANALYSIS"
        self.assertion["assertion_type"] = self.claim["document_event_type"]
        self.claim["availability_date"] = "1790-01-01"
        self.assertion["asserted_date"] = self.claim["availability_date"]
        self.claim["chronology_assessment"] = "RETROSPECTIVE"

        result = self.verify()
        self.assertEqual(result["admissions"], 1)
        self.assertEqual(
            self.admission["historical_causation"],
            "NOT_ESTABLISHED",
        )

    def test_unknown_event_type_rejected(self):
        self.claim["document_event_type"] = "UNKNOWN"
        self.assertion["assertion_type"] = self.claim["document_event_type"]

        with self.assertRaisesRegex(
            ValueError, "Unknown historical event type|Invalid chronology assertion type"
        ):
            self.verify()

    def test_unknown_chronology_source_rejected(self):
        self.claim["chronology_evidence_reference"] = "MISSING-SOURCE"

        with self.assertRaisesRegex(
            ValueError, "Unknown chronology evidence source"
        ):
            self.verify()

    def test_registered_chronology_source_accepted(self):
        self.claim["chronology_evidence_reference"] = self.source["source_id"]

        result = self.verify()
        self.assertEqual(result["admissions"], 1)

    def test_missing_chronology_assertion_rejected(self):
        self.assertion_rows = []

        with self.assertRaisesRegex(
            ValueError, "Exactly one chronology assertion required"
        ):
            self.verify()

    def test_duplicate_chronology_assertion_rejected(self):
        self.assertion_rows = [
            self.assertion,
            dict(self.assertion),
        ]

        with self.assertRaisesRegex(
            ValueError, "Duplicate or empty chronology assertion ID"
        ):
            self.verify()

    def test_chronology_quotation_substitution_rejected(self):
        self.assertion["chronology_exact_quote"] = "Substituted quotation"

        with self.assertRaisesRegex(
            ValueError, "Chronology quotation mismatch"
        ):
            self.verify()

    def test_chronology_span_substitution_rejected(self):
        self.assertion["chronology_source_span"] = "TEXT-LINES:2-2"

        with self.assertRaisesRegex(
            ValueError, "Chronology passage locator mismatch"
        ):
            self.verify()

    def test_chronology_date_mismatch_rejected(self):
        self.assertion["asserted_date"] = "1776-07-05"

        with self.assertRaisesRegex(
            ValueError, "Chronology asserted date mismatch"
        ):
            self.verify()

    def test_unreviewed_chronology_assertion_rejected(self):
        self.assertion["review_decision"] = "PENDING"

        with self.assertRaisesRegex(
            ValueError, "Chronology assertion not reviewed"
        ):
            self.verify()

    def test_chronology_legal_effect_rejected(self):
        self.assertion["legal_effect"] = "BINDING"

        with self.assertRaisesRegex(
            ValueError, "Chronology legal effect rejected"
        ):
            self.verify()

    def test_extra_unconsumed_assertion_rejected(self):
        extra = dict(self.assertion)
        extra["assertion_id"] = "SYN-CHR-EXTRA"
        self.assertion_rows = [self.assertion, extra]

        with self.assertRaisesRegex(
            ValueError, "Exactly one chronology assertion required"
        ):
            self.verify()

    def test_unadmitted_assertion_rejected(self):
        self.admission["admission_decision"] = "REJECTED"
        self.claim["claim_status"] = "PENDING"

        with self.assertRaisesRegex(
            ValueError, "Unconsumed chronology assertion"
        ):
            self.verify()

    def test_distinct_pending_claim_assertion_rejected(self):
        import copy

        second_claim = copy.deepcopy(self.claim)
        second_claim["claim_id"] = "SYN-CLM-002"
        second_claim["claim_status"] = "PENDING"

        second_assertion = copy.deepcopy(self.assertion)
        second_assertion["assertion_id"] = "SYN-CHR-002"
        second_assertion["claim_id"] = "SYN-CLM-002"

        # Establish the valid one-claim baseline first.
        # Do not expose assertion B before claim B is registered.
        self.verify()

        self.assertion_rows = [
            self.assertion,
            second_assertion,
        ]

        def verify_two_claims():
            from verify_chronology_assertions import (
                FIELDS,
                REGISTER,
            )
            import csv

            claim_path = (
                self.base
                / "DECLARATION_HISTORICAL_CLAIM_REGISTER.csv"
            )

            with claim_path.open(
                "w", newline="", encoding="utf-8"
            ) as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=list(self.claim.keys()),
                )
                writer.writeheader()
                writer.writerow(self.claim)
                writer.writerow(second_claim)

            with (self.base / REGISTER).open(
                "w", newline="", encoding="utf-8"
            ) as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=FIELDS,
                )
                writer.writeheader()
                writer.writerows(self.assertion_rows)

            from verify_historical_admission import (
                verify_historical_admission,
            )

            return verify_historical_admission(self.base)

        # The existing fixture's verify() method writes its own
        # registers. Run it first to establish the valid baseline,
        # then overwrite only the temporary claim/assertion CSVs.
        with self.assertRaisesRegex(
            ValueError,
            "Unconsumed chronology assertion",
        ):
            verify_two_claims()

    def test_complete_synthetic_chain_passes(self):
        result = self.verify()
        self.assertEqual(
            result,
            {"sources": 1, "claims": 1, "admissions": 1},
        )

    def test_missing_reviewer_rejected(self):
        self.admission["reviewer"] = ""
        with self.assertRaisesRegex(ValueError, "Missing admission reviewer"):
            self.verify()

    def test_invalid_review_date_rejected(self):
        self.admission["review_date"] = "2026-02-30"
        with self.assertRaisesRegex(ValueError, "Invalid admission review date"):
            self.verify()

    def test_pending_claim_admission_rejected(self):
        self.claim["claim_status"] = "PENDING"
        with self.assertRaisesRegex(ValueError, "prematurely admitted"):
            self.verify()

    def test_incomplete_independence_check_rejected(self):
        self.admission["independence_check"] = "PENDING"
        with self.assertRaisesRegex(ValueError, "Admission check incomplete"):
            self.verify()

    def test_source_admitted_without_decision_rejected(self):
        self.source["source_status"] = "ADMITTED"
        self.claim["claim_status"] = "PENDING"
        with self.assertRaisesRegex(
            ValueError, "Historical source lacks admitted decision"
        ):
            self.verify(admissions=[])


if __name__ == "__main__":
    unittest.main()
