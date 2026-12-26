# Engineering and systems architecture use

## Purpose

Use NCEC to examine the integrity requirements of systems that represent, evaluate or support consequential public action.

## Implementation inspection

1. Represent authority sources separately from execution capability.
2. Bind each proposed action to its responsible office and jurisdiction.
3. Represent delegation scope, applicable procedure and evidence requirements.
4. Distinguish unknown, conflicting and satisfied conditions.
5. Prevent unsupported positive admissibility findings.
6. Separate technical assessment from execution authorization.
7. Preserve execution receipts, provenance and review routes.

## Evaluation requirements

- Missing evidence must remain distinguishable from satisfied evidence.
- Capability must not be treated as authority.
- Material conflict must not be silently resolved.
- Execution must remain distinguishable from observed effect.
- State transitions require independently established conditions.

These are design and inspection requirements, not a production implementation or certification.

## Relevant repository domains

- [Evidence integrity](../../09-evidence-and-record-integrity/README.md)
- [Admissibility gates](../../10-admissibility-and-consequence-gates/README.md)
- [Execution receipts](../../11-execution-receipts-and-provenance/README.md)
- [Automated systems](../../16-automated-and-hybrid-systems/README.md)
- [Conformance and proof](../../20-conformance-and-proof/README.md)

## Inspect the technical artifacts

- [Authority chain schema](../../19-schemas-and-vocabularies/AUTHORITY_CHAIN_RECORD.schema.json)
- [Predicate assessment schema](../../09-evidence-and-record-integrity/contracts/PREDICATE_ASSESSMENT_RECORD.schema.json)
- [Consequence gate schema](../../10-admissibility-and-consequence-gates/contracts/CONSEQUENCE_GATE_RECORD.schema.json)
- [Effect receipt schema](../../11-execution-receipts-and-provenance/contracts/EFFECT_RECEIPT_RECORD.schema.json)
- [Execution chain contract](../../EXECUTION_CHAIN_CONTRACT.md)
- [Cross-slice adversarial proof contract](../../09-evidence-and-record-integrity/NATIONAL_CROSS_SLICE_ADVERSARIAL_PROOF_CONTRACT.html)

Check the actual contract and schema before mapping worksheet fields to implementation records. The worksheet is not a canonical schema.

[Return to usage guides](README.md)
