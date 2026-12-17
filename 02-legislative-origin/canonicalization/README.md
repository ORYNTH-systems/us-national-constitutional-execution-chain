# NCEC Article I Canonicalization — Provisional v1

Status: PROVISIONAL / NOT ADMITTED

This directory contains a local engineering implementation for
RFC 8785-oriented canonicalization diagnostics.

Components:
- jcs-v1.js: canonical serialization of supported JSON values
- raw-json-validation-v1.js: raw JSON parsing and duplicate-key rejection
- proposal-mapping-v1.js: explicit immutable proposal mapping
- tests/: local diagnostic tests
- evidence/: source fingerprints and unresolved provenance status

Security and evidence boundaries:
- Raw JSON must be parsed through the duplicate-aware parser.
- Do not treat JSON.parse alone as duplicate-key validation.
- Inputs must be valid JSON-compatible data.
- Historical proposal HTML is never rewritten.
- Lifecycle state is excluded from the immutable proposal payload.
- A computed digest is not an admitted proposal_sha256.
- Reviewer identity, independence, and decisions remain separate.
- RFC 8785 conformance requires independent review and additional tests.
- NARA constitutional source provenance remains OPEN_BLOCKED.
- Execution permission remains FALSE.

No constitutional or governmental authority is granted by these files.
