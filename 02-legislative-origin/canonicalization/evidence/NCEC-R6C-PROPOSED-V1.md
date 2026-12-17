# NCEC-R6C-PROPOSED-V1

## 1. Specification identity and provenance

Specification ID: NCEC-R6C-PROPOSED-V1

Status: PROVISIONAL / NOT ADOPTED

Origin: Newly authored prospective specification.

This document is not an authenticated historical specification.
It does not reconstruct an original fourteen-case source.
It is a review artifact, not an admitted authority source.

## 2. Fourteen prospective normative requirements

All requirements below are PROPOSED and NOT APPROVED.

### R6C-01
A valid record SHALL produce a deterministic mapping containing only permitted immutable fields.

Open: Complete valid fixture and expected mapping.

### R6C-02
A top-level accessor SHALL be rejected before its getter is invoked.

Open: Descriptor inspection and rejection semantics.

### R6C-03
A nested accessor SHALL be rejected before its getter is invoked.

Open: Nested traversal and descriptor semantics.

### R6C-04
dependencies.status SHALL be a required own data property.

Open: Allowed status vocabulary.

### R6C-05
dependencies.original_narrative SHALL be a string preserved without alteration.

Open: String fidelity and normalization.

### R6C-06
dependencies.references SHALL be a required own data property.

Open: Reference schema and values.

### R6C-07
dependencies.references SHALL be an array.

Open: Array element constraints.

### R6C-08
rights_impact.status SHALL be a required own data property.

Open: Rights status vocabulary.

### R6C-09
rights_impact.rationale SHALL be a string preserved without alteration.

Open: Rationale fidelity and normalization.

### R6C-10
Historical narrative fidelity SHALL be evaluated under explicitly defined comparison rules.

Open: String versus byte equivalence.

### R6C-11
Changing only mutable state SHALL NOT change the diagnostic digest.

Open: Canonical digest input and excluded fields.

### R6C-12
Unrecognized top-level fields SHALL be rejected.

Open: Separate rule vocabulary, if applicable.

### R6C-13
SHA-256 of UTF-8 source_text SHALL match source_sha256 or mapping SHALL fail.

Open: Encoding and mismatch fixtures.

### R6C-14
Mapping and digest operations SHALL NOT grant authority, admit evidence, or perform protected governmental effects.

Open: Observable no-authority-effect boundary.

## 3. Ten proposed schema decisions

All decisions below are PROPOSED and NOT ADOPTED.

### AY-01 - Nested object ownership
Required nested fields are proposed to be own data properties.
Inherited fields and accessors would be rejected.
Affected: R6C-03, R6C-04, R6C-05, R6C-06, R6C-08, R6C-09.

### AY-02 - Status vocabulary
UNRESOLVED is a demonstrated fixture value.
Other accepted values require separately approved enumeration.
Affected: R6C-04, R6C-08.

### AY-03 - Reference array
An array is proposed as required.
No nonempty element schema is admitted.
Affected: R6C-06, R6C-07.

### AY-04 - Narrative fidelity
Exact JavaScript string preservation is proposed.
Raw-byte provenance remains unresolved.
Affected: R6C-05, R6C-09, R6C-10.

### AY-05 - Diagnostic digest
Mutable state is proposed to be excluded.
The canonical mapped immutable payload would be hashed.
Affected: R6C-01, R6C-11.

### AY-06 - Unrecognized fields
The proposed rule covers unrecognized top-level fields only.
No additional rule registry is presumed.
Affected: R6C-12.

### AY-07 - Source binding
The proposed binding hashes UTF-8 source_text and compares
against lowercase hexadecimal SHA-256.
Affected: R6C-13.

### AY-08 - Authority boundary
Mapping and digest operations remain diagnostic.
They do not authorize execution or admit evidence.
Affected: R6C-14.

### AY-09 - Accessor rejection
Own property descriptors would be inspected before values
are read, including nested required fields.
Affected: R6C-02, R6C-03.

### AY-10 - Valid fixture
The existing diagnostic baseline is a candidate only.
Full conformance is not presumed.
Affected: R6C-01.

## 4. Unresolved schema and fixture questions

No complete fourteen-case fixture suite is approved.

Open matters include:
- Valid mapping fixture and expected canonical output.
- Accessor rejection without getter invocation.
- Nested ownership and inherited property behavior.
- Status vocabulary and reference element schema.
- Narrative string fidelity versus raw-byte fidelity.
- Mutable-state exclusion from digest input.
- Source encoding and hash mismatch fixtures.
- Observable absence of protected governmental effects.

No unresolved item is silently treated as adopted.

## 5. Historical-source nonauthentication

The original historical fourteen-case specification has
not been authenticated.

This document must not be represented as recovered source
material, an original specification, or historical proof.

Historical proposal mapping remains NOT_ADMITTED.
The NARA provenance exception remains OPEN_BLOCKED.

## 6. Implementation and test restrictions

No implementation change is authorized by this document.

No source execution, regression test execution,
fixture approval, or formal conformance certification
is authorized by creating this document.

Existing source and evidence files remain protected.

## 7. Constitutional authority and admission boundaries

Capability is not authority.

A diagnostic mapping or digest does not establish
institutional competence, lawful authorization,
constitutional validity, evidence admission, or
permission to produce protected governmental effects.

Execution permission remains FALSE.

Unresolved authority predicates remain blocked.

## 8. Independent review and adoption prerequisites

Before any formal adoption:

1. Independently review all fourteen requirements.
2. Adjudicate all ten proposed schema decisions.
3. Define and approve the required fixtures.
4. Reconcile the specification with pinned sources.
5. Preserve historical provenance distinctions.
6. Verify the no-authority-effect boundary.
7. Record explicit adoption authorization.
8. Establish separately authorized test and
   conformance procedures.

Current disposition:

Requirements approved: 0/14.
Schema decisions adopted: 0/10.
Regression cases executed: 0/14.
Formal conformance certified: 0/15.
Historical mapping admissions: 0/4.
Declaration adjudications: 0/27.
Constitutional sections: 0/12.

NARA provenance exception: OPEN_BLOCKED.
Execution permission: FALSE.
