"""Independent byte-integrity checks for archived historical evidence."""

import hashlib
import json
import re
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.suppressed = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.suppressed += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.suppressed:
            self.suppressed -= 1

    def handle_data(self, data):
        if not self.suppressed:
            self.parts.append(data)


def normalize(text):
    return " ".join(text.split())


def verified_path(archive, supplied):
    if not supplied:
        raise ValueError("Missing archived source path")

    relative = Path(supplied.replace("\\", "/"))

    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe historical evidence path")

    if re.match(r"^[A-Za-z]:", supplied):
        raise ValueError("Windows absolute path rejected")

    if not relative.parts or relative.parts[0] != "evidence":
        raise ValueError("Historical evidence must use evidence/ path")

    root = archive.resolve(strict=True)
    if relative.parts[:2] != ("evidence", "historical"):
        raise ValueError("Historical evidence path must use evidence/historical")

    target = (archive.parent.parent / relative).resolve(strict=True)

    if not target.is_relative_to(root):
        raise ValueError("Historical evidence escapes archive")

    if not target.is_file():
        raise ValueError("Historical evidence is not a file")

    return target


def verify_exact_span(path, decoded, source):
    locator = source["source_span"]

    match = re.fullmatch(
        r"TEXT-LINES:([1-9][0-9]*)-([1-9][0-9]*)",
        locator,
    )

    if not match:
        raise ValueError("Unsupported historical source span locator")

    if path.suffix.lower() not in {".txt", ".md"}:
        raise ValueError("TEXT-LINES requires a text or Markdown source")

    start, end = map(int, match.groups())
    lines = decoded.splitlines()

    if end < start or end > len(lines):
        raise ValueError("Historical source span outside document")

    selected = normalize(" ".join(lines[start - 1:end]))
    quotation = normalize(source["exact_quote"])

    if not quotation or quotation not in selected:
        raise ValueError("Historical quotation does not match registered span")


def verify_document_date(source):
    from datetime import date

    value = source["document_date"]
    precision = source["date_precision"]

    patterns = {
        "DAY": r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
        "MONTH": r"[0-9]{4}-[0-9]{2}",
        "YEAR": r"[0-9]{4}",
    }

    if precision == "APPROXIMATE":
        raise ValueError(
            "Approximate historical date requires separate adjudication"
        )

    if precision not in patterns:
        raise ValueError("Invalid document date precision")

    if not re.fullmatch(patterns[precision], value):
        raise ValueError("Document date/precision mismatch")

    try:
        if precision == "DAY":
            parsed = date.fromisoformat(value)
        elif precision == "MONTH":
            parsed = date.fromisoformat(value + "-01")
        else:
            parsed = date.fromisoformat(value + "-01-01")
    except ValueError as exc:
        raise ValueError("Invalid historical calendar date") from exc

    if parsed.year < 1:
        raise ValueError("Invalid historical calendar year")


def verify_source_bytes(base, source):
    status = source["source_status"]

    if status not in {"VERIFIED", "ADMITTED"}:
        return

    archive = base / "evidence" / "historical"
    path = verified_path(archive, source["local_evidence_path"])

    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest().upper()
    expected = source["source_sha256"]

    if not re.fullmatch(r"[0-9A-F]{64}", expected):
        raise ValueError("Invalid source digest format")

    if actual != expected:
        raise ValueError("Historical source digest mismatch")

    quote = normalize(source["exact_quote"])
    if not quote:
        raise ValueError("Missing historical source quotation")

    try:
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Unsupported historical source encoding") from exc

    if path.suffix.lower() in {".html", ".htm"}:
        parser = TextExtractor()
        parser.feed(decoded)
        extracted = " ".join(parser.parts)
    elif path.suffix.lower() in {".txt", ".md"}:
        extracted = decoded
    else:
        raise ValueError("Unsupported historical source format")

    if quote not in normalize(extracted):
        raise ValueError("Historical quotation not reproduced")

    verify_exact_span(path, decoded, source)

    metadata_path = path.with_name(path.name + ".acquisition.json")

    if not metadata_path.is_file():
        raise ValueError("Missing independent acquisition metadata")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    if metadata.get("sha256") != actual:
        raise ValueError("Acquisition digest mismatch")

    if metadata.get("source_url") != source["canonical_url"]:
        raise ValueError("Acquisition URL mismatch")

    if not metadata.get("source_url", "").startswith("https://"):
        raise ValueError("Acquisition URL must use HTTPS")

    if metadata.get("file") != path.name:
        raise ValueError("Acquisition filename mismatch")

    timestamp = metadata.get("retrieved_utc", "")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except (ValueError, TypeError) as exc:
        raise ValueError("Invalid acquisition timestamp") from exc

    if parsed.tzinfo is None:
        raise ValueError("Acquisition timestamp lacks timezone")

    if not source["repository_or_archive"].strip():
        raise ValueError("Missing archival provenance")

    if not source["source_span"].strip():
        raise ValueError("Missing source passage locator")

    verify_document_date(source)

    if not source["document_date"].strip():
        raise ValueError("Missing historical document date")

    if source["date_precision"] not in {"DAY", "MONTH", "YEAR", "APPROXIMATE"}:
        raise ValueError("Invalid document date precision")

    if not source["verification_notes"].strip():
        raise ValueError("Missing verification notes")
