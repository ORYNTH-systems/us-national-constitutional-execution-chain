"""Fail-closed historical event-evidence verification."""

import csv
from pathlib import Path

FIELDS = ['event_evidence_id', 'assertion_id', 'claim_id', 'evidence_source_id', 'evidence_source_span', 'evidence_exact_quote', 'event_type', 'event_date', 'event_date_precision', 'historical_actor_or_audience', 'evidence_proposition', 'verification_result']

EVENT_TYPES = {
    "CREATION",
    "PUBLICATION",
    "AVAILABILITY",
    "CIRCULATION",
}

RESULTS = {"VERIFIED", "INSUFFICIENT", "CONTRADICTED"}


def load_event_evidence(base):
    path = Path(base) / "DECLARATION_HISTORICAL_EVENT_EVIDENCE.csv"

    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)

        if reader.fieldnames != FIELDS:
            raise ValueError("Event evidence schema mismatch")

        rows = list(reader)

    result = {}

    for row in rows:
        eid = row["event_evidence_id"]

        if not eid or eid in result:
            raise ValueError("Duplicate or empty event evidence ID")

        if any(value is None for value in row.values()):
            raise ValueError("Malformed event evidence row")

        result[eid] = row

    return result


def verify_event_evidence(row, assertion, sources):
    from historical_source_integrity import (
        normalize,
        verify_document_date,
    )

    if row["assertion_id"] != assertion["assertion_id"]:
        raise ValueError("Event evidence assertion mismatch")

    if row["claim_id"] != assertion["claim_id"]:
        raise ValueError("Event evidence claim mismatch")

    sid = row["evidence_source_id"]

    if sid not in sources:
        raise ValueError("Unknown event evidence source")

    source = sources[sid]

    if source["source_status"] not in {"VERIFIED", "ADMITTED"}:
        raise ValueError("Unverified event evidence source")

    if row["evidence_source_span"] != source["source_span"]:
        raise ValueError("Event evidence span mismatch")

    if (
        not normalize(row["evidence_exact_quote"])
        or normalize(row["evidence_exact_quote"])
        != normalize(source["exact_quote"])
    ):
        raise ValueError("Event evidence quotation mismatch")

    if row["event_type"] not in EVENT_TYPES:
        raise ValueError("Invalid historical event type")

    if row["event_type"] != assertion["assertion_type"]:
        raise ValueError("Event type substitution rejected")

    if (
        row["event_date"] != assertion["asserted_date"]
        or row["event_date_precision"]
        != assertion["asserted_date_precision"]
    ):
        raise ValueError("Event date mismatch")

    verify_document_date({
        "document_date": row["event_date"],
        "date_precision": row["event_date_precision"],
    })

    if row["event_type"] in {"AVAILABILITY", "CIRCULATION"}:
        if not row["historical_actor_or_audience"].strip():
            raise ValueError("Missing historical actor or audience")

    if not row["evidence_proposition"].strip():
        raise ValueError("Missing event evidence proposition")

    if row["verification_result"] not in RESULTS:
        raise ValueError("Invalid event verification result")

    if row["verification_result"] != "VERIFIED":
        raise ValueError("Historical event evidence not verified")

    # Matching registered fields is necessary but does not independently
    # prove that the quotation establishes the asserted historical event.
    # Until semantic substantiation is implemented, admission fails closed.
    raise ValueError(
        "Historical event substantiation not yet implemented"
    )
