"""Step 183B: conservative event corroboration.

Checks registered evidence relationships, not historical truth.
"""

import hashlib

EVENT_TYPES = {
    "CREATION", "PUBLICATION", "AVAILABILITY", "CIRCULATION"
}

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def verify_corroboration(
    assertion,
    primary,
    corroborating,
    primary_bytes,
    corroborating_bytes,
    contradictions=(),
):
    """Return bounded corroboration findings; never authorize admission."""

    if assertion["assertion_type"] not in EVENT_TYPES:
        raise ValueError("Unsupported asserted event")

    for evidence in (primary, corroborating):
        if evidence["event_type"] != assertion["assertion_type"]:
            raise ValueError("Event-specific evidence mismatch")

        if evidence["assertion_id"] != assertion["assertion_id"]:
            raise ValueError("Assertion linkage mismatch")

        if evidence["claim_id"] != assertion["claim_id"]:
            raise ValueError("Claim linkage mismatch")

        if (
            evidence["event_date"] != assertion["asserted_date"]
            or evidence["event_date_precision"]
            != assertion["asserted_date_precision"]
        ):
            raise ValueError("Event date mismatch")

        if evidence["verification_result"] != "VERIFIED":
            raise ValueError("Evidence not verified")

        if not evidence["evidence_source_id"].strip():
            raise ValueError("Missing evidence source identity")

        if not evidence["provenance_group"].strip():
            raise ValueError("Missing provenance group")

        if not evidence["historical_actor_or_audience"].strip():
            if assertion["assertion_type"] in {
                "AVAILABILITY", "CIRCULATION"
            }:
                raise ValueError("Missing actor or audience")

    if (
        primary["evidence_source_id"]
        == corroborating["evidence_source_id"]
    ):
        raise ValueError("Identical evidence source identity")

    if digest(primary_bytes) == digest(corroborating_bytes):
        raise ValueError("Duplicate archived source bytes")

    if (
        primary["provenance_group"]
        == corroborating["provenance_group"]
    ):
        raise ValueError("Shared provenance group")

    if (
        primary["evidence_source_id"]
        in corroborating["derived_from_source_ids"]
        or corroborating["evidence_source_id"]
        in primary["derived_from_source_ids"]
    ):
        raise ValueError("Derivative source relationship")

    if assertion["assertion_type"] in {
        "AVAILABILITY", "CIRCULATION"
    }:
        if (
            primary["historical_actor_or_audience"]
            != corroborating["historical_actor_or_audience"]
        ):
            raise ValueError("Actor or audience mismatch")

    if contradictions:
        for item in contradictions:
            if (
                item["assertion_id"] == assertion["assertion_id"]
                and item["materiality"] == "MATERIAL"
                and item["resolution"] != "RESOLVED"
            ):
                raise ValueError(
                    "Unresolved material contradiction"
                )

    return {
        "source_identity": "DISTINCT",
        "archived_bytes": "DISTINCT",
        "declared_provenance": "DISTINCT",
        "event_consistency": "PASS",
        "contradiction_gate": "PASS",
        "historical_substantiation": "INSUFFICIENT",
        "independence_conclusively_established": False,
        "historical_causation": "NOT_ESTABLISHED",
        "legal_effect": "NONE_INFERRED",
        "admission_authorized": False,
    }
