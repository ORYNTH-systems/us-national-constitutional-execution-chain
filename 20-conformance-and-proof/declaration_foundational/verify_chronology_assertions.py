import csv
from datetime import date
from pathlib import Path

REGISTER = "DECLARATION_HISTORICAL_CHRONOLOGY_ASSERTIONS.csv"

FIELDS = [
    "assertion_id",
    "claim_id",
    "chronology_source_id",
    "chronology_source_span",
    "chronology_exact_quote",
    "assertion_type",
    "asserted_date",
    "asserted_date_precision",
    "historical_proposition",
    "evidence_explanation",
    "source_independence_assessment",
    "reviewer",
    "review_date",
    "review_decision",
    "review_rationale",
    "causation_assessment",
    "legal_effect",
]

ALLOWED_TYPES = {
    "CREATION",
    "PUBLICATION",
    "CIRCULATION",
    "RETROSPECTIVE_ANALYSIS",
}


def load_assertions(base):
    path = Path(base) / REGISTER

    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)

        if reader.fieldnames != FIELDS:
            raise ValueError("Chronology assertion schema mismatch")

        rows = list(reader)

    result = {}

    for row in rows:
        aid = row["assertion_id"]

        if not aid or aid in result:
            raise ValueError("Duplicate or empty chronology assertion ID")

        if any(value is None for value in row.values()):
            raise ValueError("Malformed chronology assertion row")

        result[aid] = row

    return result


def verify_claim_chronology_assertion(
    claim, sources, assertions
):
    from historical_source_integrity import (
        normalize,
        verify_document_date,
    )
    from verify_historical_admission import date_interval

    cid = claim["claim_id"]
    sid = claim["chronology_evidence_reference"]

    matching = [
        row for row in assertions.values()
        if row["claim_id"] == cid
        and row["chronology_source_id"] == sid
    ]

    if len(matching) != 1:
        raise ValueError(
            f"Exactly one chronology assertion required: {cid}"
        )

    row = matching[0]

    if sid not in sources:
        raise ValueError(f"Unknown chronology assertion source: {cid}")

    historical_source = sources[sid]

    if historical_source["source_status"] not in {
        "VERIFIED", "ADMITTED"
    }:
        raise ValueError(f"Unverified chronology assertion source: {cid}")

    if (
        row["chronology_source_span"]
        != historical_source["source_span"]
    ):
        raise ValueError(f"Chronology passage locator mismatch: {cid}")

    if (
        normalize(row["chronology_exact_quote"])
        != normalize(historical_source["exact_quote"])
        or not normalize(row["chronology_exact_quote"])
    ):
        raise ValueError(f"Chronology quotation mismatch: {cid}")

    if row["assertion_type"] not in ALLOWED_TYPES:
        raise ValueError(f"Invalid chronology assertion type: {cid}")

    if row["assertion_type"] != claim["document_event_type"]:
        raise ValueError(f"Chronology event classification mismatch: {cid}")

    if (
        row["asserted_date"] != claim["availability_date"]
        or row["asserted_date_precision"]
        != claim["availability_date_precision"]
    ):
        raise ValueError(f"Chronology asserted date mismatch: {cid}")

    verify_document_date({
        "document_date": row["asserted_date"],
        "date_precision": row["asserted_date_precision"],
    })

    if (
        not row["historical_proposition"].strip()
        or not row["evidence_explanation"].strip()
    ):
        raise ValueError(f"Chronology proposition incomplete: {cid}")

    if row["source_independence_assessment"] != "PASS":
        raise ValueError(f"Chronology independence not established: {cid}")

    if (
        row["review_decision"] != "ADMITTED"
        or not row["reviewer"].strip()
        or not row["review_rationale"].strip()
    ):
        raise ValueError(f"Chronology assertion not reviewed: {cid}")

    try:
        reviewed = date.fromisoformat(row["review_date"])
    except (ValueError, TypeError) as exc:
        raise ValueError(
            f"Invalid chronology review date: {cid}"
        ) from exc

    if reviewed.isoformat() != row["review_date"]:
        raise ValueError(f"Noncanonical chronology review date: {cid}")

    if row["causation_assessment"] != "NOT_ESTABLISHED":
        raise ValueError(f"Chronology causation promotion rejected: {cid}")

    if row["legal_effect"] != "NONE_INFERRED":
        raise ValueError(f"Chronology legal effect rejected: {cid}")

    creation_start, _ = date_interval(
        historical_source["document_date"],
        historical_source["date_precision"],
    )

    _, availability_end = date_interval(
        row["asserted_date"],
        row["asserted_date_precision"],
    )

    if availability_end < creation_start:
        raise ValueError(
            f"Availability predates documented source creation: {cid}"
        )

    return row
