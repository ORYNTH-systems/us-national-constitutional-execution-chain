import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from historical_source_integrity import verify_source_bytes


class HistoricalSourceIntegrityTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.base = Path(self.tmp.name)
        self.archive = self.base / "evidence" / "historical"
        self.archive.mkdir(parents=True)

        self.path = self.archive / "synthetic-source.txt"
        self.raw = b"Synthetic historical evidence passage."
        self.path.write_bytes(self.raw)

        self.digest = hashlib.sha256(self.raw).hexdigest().upper()

        self.metadata_path = self.path.with_name(
            self.path.name + ".acquisition.json"
        )

        self.metadata = {
            "source_url": "https://example.org/synthetic",
            "file": self.path.name,
            "sha256": self.digest,
            "retrieved_utc": "2026-11-17T12:00:00Z",
        }

        self.write_metadata()

        self.source = {
            "source_id": "SYNTHETIC-001",
            "source_status": "VERIFIED",
            "local_evidence_path":
                "evidence/historical/synthetic-source.txt",
            "source_sha256": self.digest,
            "exact_quote": "historical evidence passage",
            "canonical_url": self.metadata["source_url"],
            "repository_or_archive": "Synthetic test archive",
            "source_span": "TEXT-LINES:1-1",
            "document_date": "1776-07-04",
            "date_precision": "DAY",
            "verification_notes": "Synthetic test only",
        }

    def write_metadata(self):
        self.metadata_path.write_text(
            json.dumps(self.metadata),
            encoding="utf-8",
        )

    def verify(self):
        verify_source_bytes(self.base, self.source)

    def test_wrong_source_span_rejected(self):
        self.path.write_bytes(
            b"Unrelated first line.\nSynthetic historical evidence passage."
        )
        raw = self.path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest().upper()
        self.source["source_sha256"] = digest
        self.metadata["sha256"] = digest
        self.write_metadata()

        with self.assertRaisesRegex(ValueError, "registered span"):
            self.verify()

    def test_out_of_range_span_rejected(self):
        self.source["source_span"] = "TEXT-LINES:2-3"
        with self.assertRaisesRegex(ValueError, "outside document"):
            self.verify()

    def test_unstructured_span_rejected(self):
        self.source["source_span"] = "Somewhere in document"
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            self.verify()

    def test_valid_synthetic_source(self):
        self.verify()

    def test_altered_archived_bytes_rejected(self):
        self.path.write_bytes(self.raw + b" ALTERED")
        with self.assertRaises(ValueError):
            self.verify()

    def test_forged_source_digest_rejected(self):
        self.source["source_sha256"] = "A" * 64
        with self.assertRaises(ValueError):
            self.verify()

    def test_substituted_quotation_rejected(self):
        self.source["exact_quote"] = "Nonexistent quotation"
        with self.assertRaises(ValueError):
            self.verify()

    def test_missing_metadata_rejected(self):
        self.metadata_path.unlink()
        with self.assertRaises(ValueError):
            self.verify()

    def test_metadata_digest_mismatch_rejected(self):
        self.metadata["sha256"] = "B" * 64
        self.write_metadata()
        with self.assertRaises(ValueError):
            self.verify()

    def test_metadata_url_mismatch_rejected(self):
        self.metadata["source_url"] = "https://example.org/other"
        self.write_metadata()
        with self.assertRaises(ValueError):
            self.verify()

    def test_parent_directory_traversal_rejected(self):
        self.source["local_evidence_path"] = (
            "evidence/historical/../../../outside.txt"
        )
        with self.assertRaises((ValueError, FileNotFoundError)):
            self.verify()

    def test_absolute_path_rejected(self):
        self.source["local_evidence_path"] = str(self.path.resolve())
        with self.assertRaises(ValueError):
            self.verify()

    def test_windows_drive_path_rejected(self):
        self.source["local_evidence_path"] = (
            r"C:\outside\synthetic-source.txt"
        )
        with self.assertRaises(ValueError):
            self.verify()

    def test_symlink_escape_rejected(self):
        outside = self.base / "outside.txt"
        outside.write_bytes(self.raw)

        link = self.archive / "escaped.txt"

        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation unavailable")

        self.source["local_evidence_path"] = (
            "evidence/historical/escaped.txt"
        )

        with self.assertRaises(ValueError):
            self.verify()

    def test_missing_provenance_rejected(self):
        self.source["repository_or_archive"] = ""
        with self.assertRaises(ValueError):
            self.verify()

    def test_candidate_does_not_claim_verification(self):
        self.source["source_status"] = "CANDIDATE"
        self.source["source_sha256"] = ""
        verify_source_bytes(self.base, self.source)


if __name__ == "__main__":
    unittest.main()
