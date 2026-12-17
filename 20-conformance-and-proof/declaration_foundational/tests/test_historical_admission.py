import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from verify_historical_admission import (
    BASE,
    FILES,
    verify_historical_admission,
)

CANONICAL = "DECLARATION_RELATIONSHIP_ADJUDICATION.csv"


class HistoricalAdmissionTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

        for filename in [*FILES.values(), CANONICAL]:
            shutil.copy2(BASE / filename, self.base / filename)

        with (self.base / CANONICAL).open(
            newline="", encoding="utf-8-sig"
        ) as f:
            self.canonical = list(csv.DictReader(f))

        self.fid = self.canonical[0]["foundational_id"]
        self.ref = self.canonical[0]["constitutional_reference"]

    def write(self, filename, rows):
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

    def source(self, **overrides):
        row = {
            "source_id": "HIST-SRC-TEST-001",
            "source_status": "CANDIDATE",
        }
        row.update(overrides)
        return row

    def claim(self, **overrides):
        row = {
            "claim_id": "HIST-CLM-TEST-001",
            "foundational_id": self.fid,
            "constitutional_reference": self.ref,
            "source_id": "HIST-SRC-TEST-001",
            "claim_status": "PENDING",
            "causation_assessment": "NOT_ESTABLISHED",
        }
        row.update(overrides)
        return row

    def admission(self, **overrides):
        row = {
            "admission_id": "HIST-ADM-TEST-001",
            "claim_id": "HIST-CLM-TEST-001",
            "source_id": "HIST-SRC-TEST-001",
            "admission_decision": "PENDING",
            "historical_causation": "NOT_ESTABLISHED",
            "legal_effect": "NONE_INFERRED",
        }
        row.update(overrides)
        return row

    def seed(self, sources=None, claims=None, admissions=None):
        self.write(FILES["sources"], sources or [])
        self.write(FILES["claims"], claims or [])
        self.write(FILES["admissions"], admissions or [])

    def verify(self):
        from verify_chronology_assertions import FIELDS, REGISTER
        import csv

        with (self.base / REGISTER).open(
            "w", newline="", encoding="utf-8"
        ) as handle:
            writer = csv.writer(handle)
            writer.writerow(FIELDS)

        return verify_historical_admission(self.base)

    def test_claim_source_span_mismatch_rejected(self):
        source_row = self.source(
            source_span="TEXT-LINES:1-1"
        )
        claim_row = self.claim(
            source_span="TEXT-LINES:2-2"
        )

        self.seed(
            sources=[source_row],
            claims=[claim_row],
        )

        with self.assertRaisesRegex(
            ValueError,
            "claim/source span mismatch",
        ):
            self.verify()

    def test_matching_claim_source_span_allowed_pending(self):
        source_row = self.source(
            source_span="TEXT-LINES:1-1"
        )
        claim_row = self.claim(
            source_span="TEXT-LINES:1-1",
            claim_status="PENDING",
        )

        self.seed(
            sources=[source_row],
            claims=[claim_row],
        )

        result = self.verify()

        self.assertEqual(result["sources"], 1)
        self.assertEqual(result["claims"], 1)
        self.assertEqual(result["admissions"], 0)

    def test_supported_claim_without_admission_rejected(self):
        self.seed(
            sources=[self.source(source_span="TEXT-LINES:1-1")],
            claims=[self.claim(
                source_span="TEXT-LINES:1-1",
                claim_status="SUPPORTED",
            )],
        )

        with self.assertRaisesRegex(
            ValueError, "Historical claim lacks admitted evidence"
        ):
            self.verify()

    def test_contradicted_claim_without_admission_rejected(self):
        self.seed(
            sources=[self.source(source_span="TEXT-LINES:1-1")],
            claims=[self.claim(
                source_span="TEXT-LINES:1-1",
                claim_status="CONTRADICTED",
            )],
        )

        with self.assertRaisesRegex(
            ValueError, "Historical claim lacks admitted evidence"
        ):
            self.verify()

    def test_pending_claim_without_admission_allowed(self):
        self.seed(
            sources=[self.source(source_span="TEXT-LINES:1-1")],
            claims=[self.claim(
                source_span="TEXT-LINES:1-1",
                claim_status="PENDING",
            )],
        )

        result = self.verify()

        self.assertEqual(result["sources"], 1)
        self.assertEqual(result["claims"], 1)
        self.assertEqual(result["admissions"], 0)

    def test_empty_registers_pass(self):
        result = self.verify()
        self.assertEqual(
            result,
            {"sources": 0, "claims": 0, "admissions": 0},
        )

    def test_candidate_source_allowed(self):
        self.seed(sources=[self.source()])
        self.assertEqual(self.verify()["sources"], 1)

    def test_duplicate_source_rejected(self):
        self.seed(sources=[self.source(), self.source()])
        with self.assertRaises(ValueError):
            self.verify()

    def test_premature_verified_source_rejected(self):
        self.seed(sources=[
            self.source(source_status="VERIFIED")
        ])
        with self.assertRaises(ValueError):
            self.verify()

    def test_unknown_foundational_id_rejected(self):
        self.seed(
            sources=[self.source()],
            claims=[self.claim(foundational_id="DECL-INVALID")],
        )
        with self.assertRaises(ValueError):
            self.verify()

    def test_unknown_source_rejected(self):
        self.seed(claims=[self.claim()])
        with self.assertRaises(ValueError):
            self.verify()

    def test_constitutional_reference_mismatch_rejected(self):
        self.seed(
            sources=[self.source()],
            claims=[self.claim(
                constitutional_reference="US-CONST:INVALID"
            )],
        )
        with self.assertRaises(ValueError):
            self.verify()

    def test_historical_causation_promotion_rejected(self):
        self.seed(
            sources=[self.source()],
            claims=[self.claim(
                causation_assessment="ESTABLISHED"
            )],
        )
        with self.assertRaises(ValueError):
            self.verify()

    def test_unverified_source_admission_rejected(self):
        self.seed(
            sources=[self.source()],
            claims=[self.claim()],
            admissions=[self.admission(
                admission_decision="ADMITTED",
                provenance_check="PASS",
                content_check="PASS",
                chronology_check="PASS",
                relevance_check="PASS",
                independence_check="PASS",
                decision_rationale="Test rationale",
            )],
        )
        with self.assertRaises(ValueError):
            self.verify()

    def test_admission_source_mismatch_rejected(self):
        self.seed(
            sources=[
                self.source(),
                self.source(source_id="HIST-SRC-TEST-002"),
            ],
            claims=[self.claim()],
            admissions=[self.admission(
                source_id="HIST-SRC-TEST-002"
            )],
        )
        with self.assertRaises(ValueError):
            self.verify()

    def test_admission_legal_effect_rejected(self):
        self.seed(
            sources=[self.source()],
            claims=[self.claim()],
            admissions=[self.admission(
                legal_effect="BINDING_AUTHORITY"
            )],
        )
        with self.assertRaises(ValueError):
            self.verify()

    def test_canonical_promotion_rejected(self):
        rows = [dict(r) for r in self.canonical]
        rows[0]["disposition"] = "RETAIN"
        self.write(CANONICAL, rows)

        with self.assertRaises(ValueError):
            self.verify()


if __name__ == "__main__":
    unittest.main()
