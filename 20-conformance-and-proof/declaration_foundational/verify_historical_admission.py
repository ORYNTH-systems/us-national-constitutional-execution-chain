import csv
from historical_source_integrity import verify_source_bytes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "00-constitutional-source/declaration-of-independence"

FILES = {
    "sources": "DECLARATION_HISTORICAL_SOURCE_REGISTER.csv",
    "claims": "DECLARATION_HISTORICAL_CLAIM_REGISTER.csv",
    "admissions": "DECLARATION_HISTORICAL_ADMISSION_REGISTER.csv",
}

SOURCE_STATES = {"CANDIDATE", "VERIFIED", "ADMITTED", "REJECTED"}
CLAIM_STATES = {"PENDING", "SUPPORTED", "CONTRADICTED", "INCONCLUSIVE"}
ADMISSION_STATES = {"PENDING", "ADMITTED", "REJECTED"}


def load(base, filename):
    with (base / filename).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def unique(rows, key, label):
    identifiers = [r[key] for r in rows]

    if any(not identifier for identifier in identifiers):
        raise ValueError(f"Empty identifier in {label}")

    if len(identifiers) != len(set(identifiers)):
        raise ValueError(f"Duplicate identifiers in {label}")

    return {r[key]: r for r in rows}


def date_interval(value, precision):
    import calendar
    from datetime import date

    if precision == "DAY":
        day = date.fromisoformat(value)
        return day, day

    if precision == "MONTH":
        year, month = map(int, value.split("-"))
        return (
            date(year, month, 1),
            date(year, month, calendar.monthrange(year, month)[1]),
        )

    if precision == "YEAR":
        year = int(value)
        return date(year, 1, 1), date(year, 12, 31)

    raise ValueError("Unsupported historical date precision")


def verify_temporal_order(claim):
    event_type = claim["document_event_type"]

    if event_type == "UNKNOWN":
        raise ValueError(
            "Unknown historical event type cannot support admission"
        )

    availability_start, availability_end = date_interval(
        claim["availability_date"],
        claim["availability_date_precision"],
    )

    event_start, _ = date_interval(
        claim["constitutional_event_date"], "DAY"
    )

    if event_type == "RETROSPECTIVE_ANALYSIS":
        if claim["chronology_assessment"] != "RETROSPECTIVE":
            raise ValueError(
                "Retrospective evidence requires explicit classification"
            )
        return

    if availability_end >= event_start:
        raise ValueError(
            "Prior historical availability not established"
        )


def verify_historical_admission(base=BASE):
    sources = unique(
        load(base, FILES["sources"]), "source_id", "sources"
    )
    claims = unique(
        load(base, FILES["claims"]), "claim_id", "claims"
    )
    admissions = unique(
        load(base, FILES["admissions"]), "admission_id", "admissions"
    )

    canonical = unique(
        load(base, "DECLARATION_RELATIONSHIP_ADJUDICATION.csv"),
        "foundational_id", "canonical"
    )

    from verify_chronology_assertions import load_assertions

    chronology_assertions = load_assertions(base)

    for assertion in chronology_assertions.values():
        if assertion["claim_id"] not in claims:
            raise ValueError("Orphan chronology assertion claim")
        if assertion["chronology_source_id"] not in sources:
            raise ValueError("Orphan chronology assertion source")

    for sid, source in sources.items():
        verify_source_bytes(base, source)
        if source["source_status"] not in SOURCE_STATES:
            raise ValueError(f"Invalid source state: {sid}")

        if source["source_status"] in {"VERIFIED", "ADMITTED"}:
            if (
                source["source_authenticity"] != "VERIFIED"
                or source["content_verification"] != "VERIFIED"
                or source["chronology_verification"] != "VERIFIED"
            ):
                raise ValueError(f"Premature source verification: {sid}")

            if not source["source_sha256"]:
                raise ValueError(f"Missing source digest: {sid}")

    for cid, claim in claims.items():
        fid = claim["foundational_id"]
        sid = claim["source_id"]

        if fid not in canonical:
            raise ValueError(f"Unknown foundational record: {cid}")

        if sid not in sources:
            raise ValueError(f"Unknown historical source: {cid}")

        if (
            claim["constitutional_reference"]
            != canonical[fid]["constitutional_reference"]
        ):
            raise ValueError(f"Constitutional reference mismatch: {cid}")

        if claim["source_span"] != sources[sid]["source_span"]:
            raise ValueError(
                f"Historical claim/source span mismatch: {cid}"
            )
        if claim["claim_status"] not in CLAIM_STATES:
            raise ValueError(f"Invalid claim state: {cid}")

        if claim["causation_assessment"] == "ESTABLISHED":
            raise ValueError(f"Premature historical causation: {cid}")

    for aid, admission in admissions.items():
        cid = admission["claim_id"]
        sid = admission["source_id"]

        if cid not in claims or sid not in sources:
            raise ValueError(f"Unknown admission reference: {aid}")

        if claims[cid]["source_id"] != sid:
            raise ValueError(f"Claim-source mismatch: {aid}")

        if admission["admission_decision"] not in ADMISSION_STATES:
            raise ValueError(f"Invalid admission decision: {aid}")

        if admission["historical_causation"] == "ESTABLISHED":
            raise ValueError(f"Unsupported historical causation: {aid}")

        if admission["legal_effect"] != "NONE_INFERRED":
            raise ValueError(f"Unauthorized legal effect: {aid}")

        if admission["admission_decision"] == "ADMITTED":
            if sources[sid]["source_status"] not in {"VERIFIED", "ADMITTED"}:
                raise ValueError(f"Unverified source admitted: {aid}")

            for field in (
                "provenance_check",
                "content_check",
                "chronology_check",
                "relevance_check",
                "independence_check",
            ):
                if admission[field] != "PASS":
                    raise ValueError(f"Admission check incomplete: {aid}")

            if not admission["decision_rationale"].strip():
                raise ValueError(f"Missing admission rationale: {aid}")

    admitted_claims = set()
    admitted_sources = set()

    for aid, admission in admissions.items():
        if admission["admission_decision"] != "ADMITTED":
            continue

        cid = admission["claim_id"]
        sid = admission["source_id"]

        if claims[cid]["claim_status"] == "PENDING":
            raise ValueError(
                f"Pending historical claim prematurely admitted: {cid}"
            )

        claim = claims[cid]

        required_chronology_fields = (
            "document_event_type",
            "availability_date",
            "availability_date_precision",
            "constitutional_event_date",
            "chronology_evidence_reference",
        )

        if any(
            not claim[field].strip()
            for field in required_chronology_fields
        ):
            raise ValueError(
                f"Historical chronology evidence incomplete: {cid}"
            )

        allowed_event_types = {
            "CREATION",
            "PUBLICATION",
            "CIRCULATION",
            "RETROSPECTIVE_ANALYSIS",
            "UNKNOWN",
        }

        if claim["document_event_type"] not in allowed_event_types:
            raise ValueError(
                f"Invalid historical document event type: {cid}"
            )

        if claim["availability_date_precision"] not in {
            "DAY", "MONTH", "YEAR"
        }:
            raise ValueError(
                f"Unresolved historical availability date: {cid}"
            )

        from historical_source_integrity import verify_document_date

        verify_document_date({
            "document_date": claim["availability_date"],
            "date_precision": claim["availability_date_precision"],
        })

        verify_document_date({
            "document_date": claim["constitutional_event_date"],
            "date_precision": "DAY",
        })

        chronology_sid = claim["chronology_evidence_reference"]

        if chronology_sid not in sources:
            raise ValueError(
                f"Unknown chronology evidence source: {cid}"
            )

        chronology_source = sources[chronology_sid]

        if chronology_source["source_status"] not in {
            "VERIFIED", "ADMITTED"
        }:
            raise ValueError(
                f"Unverified chronology evidence source: {cid}"
            )

        from verify_chronology_assertions import (
            verify_claim_chronology_assertion,
        )

        verify_claim_chronology_assertion(
            claim, sources, chronology_assertions
        )

        verify_temporal_order(claim)

        if not admission["reviewer"].strip():
            raise ValueError(f"Missing admission reviewer: {aid}")

        from datetime import date

        try:
            review_date = date.fromisoformat(
                admission["review_date"]
            )
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"Invalid admission review date: {aid}"
            ) from exc

        if review_date.isoformat() != admission["review_date"]:
            raise ValueError(f"Noncanonical review date: {aid}")

        admitted_claims.add(cid)
        admitted_sources.add(sid)

    for cid, claim in claims.items():
        if claim["claim_status"] in {
            "SUPPORTED", "CONTRADICTED"
        } and cid not in admitted_claims:
            raise ValueError(
                f"Historical claim lacks admitted evidence: {cid}"
            )

    for sid, historical_source in sources.items():
        if (
            historical_source["source_status"] == "ADMITTED"
            and sid not in admitted_sources
        ):
            raise ValueError(
                f"Historical source lacks admitted decision: {sid}"
            )

    consumed_assertions = set()

    for cid in admitted_claims:
        sid = claims[cid]["chronology_evidence_reference"]
        matching = [
            aid for aid, assertion in chronology_assertions.items()
            if assertion["claim_id"] == cid
            and assertion["chronology_source_id"] == sid
        ]

        if len(matching) != 1:
            raise ValueError(
                f"Chronology assertion consumption mismatch: {cid}"
            )

        consumed_assertions.add(matching[0])

    for aid in chronology_assertions:
        if aid not in consumed_assertions:
            raise ValueError(
                f"Unconsumed chronology assertion: {aid}"
            )

    for fid, row in canonical.items():
        if row["disposition"] != "PENDING":
            raise ValueError(f"Canonical adjudication promoted: {fid}")

        if row["legal_effect"] != "NONE_INFERRED":
            raise ValueError(f"Canonical legal authority promoted: {fid}")

    return {
        "sources": len(sources),
        "claims": len(claims),
        "admissions": len(admissions),
    }


if __name__ == "__main__":
    result = verify_historical_admission()
    print("PASS: Historical admission register integrity")
    print(f"Sources: {result['sources']}")
    print(f"Claims: {result['claims']}")
    print(f"Admission decisions: {result['admissions']}")
    print("PASS: Canonical adjudications remain pending")
    print("PASS: No historical causation or legal authority inferred")
