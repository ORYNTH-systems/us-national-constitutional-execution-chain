# Admissibility gate logic and authority boundaries

## Purpose

The gate distinguishes supported technical assessments from unresolved or conflicted conditions.

The following descriptions are explanatory, not additions to the canonical state vocabulary.

| Condition | Required research treatment |
|---|---|
| Required condition unknown | Preserve the unresolved condition |
| Material evidence conflicted | Preserve conflict and identify review requirements |
| Required checks satisfied | Record only the supported scoped assessment |
| Execution authority unestablished | Do not infer authorization |

These are research integrity conditions. They do not independently create legal or governmental authority.

Do not assume every state transition is permitted merely because both states appear in a vocabulary.

## Illustrative gate logic

The following is explanatory pseudocode, not a tested NCEC production implementation.

```text
if material_evidence_is_conflicted:
    preserve_conflict()
    require_appropriate_review()
    return no_positive_assessment

if any_required_condition_is_unknown_or_unsatisfied:
    retain_unresolved_or_unsatisfied_conditions()
    return no_positive_assessment

if all_required_checks_are_satisfied:
    record_scoped_technical_assessment()
    require_separate_execution_authorization()
    return technical_assessment_only

return no_positive_assessment
```

These illustrative checks are not a complete decision algorithm.

Actual state names, transition requirements and conformance conditions must be obtained from the applicable versioned contracts and schemas.

## Governing repository references

- [Admissibility and consequence gates](../../10-admissibility-and-consequence-gates/README.md)
- [Integrity boundary](../../INTEGRITY_BOUNDARY.md)
- [Schema index](../../19-schemas-and-vocabularies/SCHEMA_INDEX.md)
- [Execution chain contract](../../EXECUTION_CHAIN_CONTRACT.md)

[Return to usage guides](README.md)
