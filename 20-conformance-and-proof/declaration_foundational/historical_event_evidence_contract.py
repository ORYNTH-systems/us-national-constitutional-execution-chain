"""Step 183A: bounded positive event-evidence contract."""

import hashlib
import re

EVENT_TYPES = {
    "CREATION", "PUBLICATION", "AVAILABILITY", "CIRCULATION"
}

def normalize(text):
    return " ".join(text.split())

def verify_positive_event_contract(evidence, assertion, source, archived_bytes):
    from historical_source_integrity import verify_document_date

    if evidence["verification_result"] != "VERIFIED":
        raise ValueError("Event evidence is not verified")

    if evidence["event_type"] not in EVENT_TYPES:
        raise ValueError("Unsupported event evidence type")

    if assertion["assertion_type"] not in EVENT_TYPES:
        raise ValueError("Unsupported asserted event type")

    if evidence["event_type"] != assertion["assertion_type"]:
        raise ValueError("Event substitution rejected")

    if evidence["assertion_id"] != assertion["assertion_id"]:
        raise ValueError("Assertion identity mismatch")

    if evidence["claim_id"] != assertion["claim_id"]:
        raise ValueError("Claim identity mismatch")

    if evidence["evidence_source_id"] != source["source_id"]:
        raise ValueError("Source identity mismatch")

    if source["source_status"] not in {"VERIFIED", "ADMITTED"}:
        raise ValueError("Source not verified")

    actual = hashlib.sha256(archived_bytes).hexdigest().upper()

    if actual != source["source_sha256"]:
        raise ValueError("Archived source digest mismatch")

    if evidence["evidence_source_span"] != source["source_span"]:
        raise ValueError("Evidence source span mismatch")

    match = re.fullmatch(
        r"TEXT-LINES:([1-9][0-9]*)-([1-9][0-9]*)",
        evidence["evidence_source_span"],
    )

    if match is None:
        raise ValueError("Unsupported evidence span")

    start, end = map(int, match.groups())
    lines = archived_bytes.decode("utf-8-sig").splitlines()

    if end < start or end > len(lines):
        raise ValueError("Evidence span outside archived source")

    selected = normalize(" ".join(lines[start - 1:end]))
    quote = normalize(evidence["evidence_exact_quote"])

    if not quote or quote != selected:
        raise ValueError("Evidence quotation does not equal selected span")

    if quote != normalize(source["exact_quote"]):
        raise ValueError("Evidence/source quotation mismatch")

    if (
        evidence["event_date"] != assertion["asserted_date"]
        or evidence["event_date_precision"] != assertion["asserted_date_precision"]
    ):
        raise ValueError("Event assertion date mismatch")

    verify_document_date({
        "document_date": evidence["event_date"],
        "date_precision": evidence["event_date_precision"],
    })

    if evidence["event_type"] in {"AVAILABILITY", "CIRCULATION"}:
        if not evidence["historical_actor_or_audience"].strip():
            raise ValueError("Historical actor or audience missing")

    if not evidence["evidence_proposition"].strip():
        raise ValueError("Historical proposition missing")

    return {
        "integrity": "PASS",
        "source_span": "PASS",
        "event_classification": "PASS",
        "date_consistency": "PASS",
        "historical_substantiation": "INSUFFICIENT",
        "historical_causation": "NOT_ESTABLISHED",
        "legal_effect": "NONE_INFERRED",
        "admission_authorized": False,
    }
