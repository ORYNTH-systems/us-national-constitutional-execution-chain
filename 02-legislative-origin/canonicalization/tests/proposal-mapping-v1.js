"use strict";

const assert = require("node:assert/strict");
const { mapProposal, diagnosticDigest } =
  require("../proposal-mapping-v1");

const base = {
  proposal_id: "diagnostic-proposal",
  candidate_id: "diagnostic-candidate",
  parent_section: 1,
  source_text: "Diagnostic text only.",
  source_sha256: require("node:crypto").createHash("sha256").update(Buffer.from("Diagnostic text only.", "utf8")).digest("hex"),
  proposed_label: "VESTING",
  rationale: "Diagnostic only.",
  dependencies: {
    status: "UNRESOLVED",
    original_narrative: "Unresolved.",
    references: []
  },
  rights_impact: {
    status: "UNRESOLVED",
    rationale: "Not assessed."
  },
  proposer: "NCEC diagnostic",
  proposed_at: "2026-09-25T19:39:10-05:00",
  state: "PROPOSED"
};

const first = diagnosticDigest(base);
const changedState = {...base, state:"AWAITING_REVIEW_ASSIGNMENT"};
const second = diagnosticDigest(changedState);

assert.equal(first, second);
console.log("PASS: MUTABLE_STATE_EXCLUDED");

assert.equal(Object.hasOwn(mapProposal(base), "state"), false);
console.log("PASS: IMMUTABLE_FIELD_MAPPING");

assert.throws(() => mapProposal({...base, dependencies:"UNRESOLVED"}));
console.log("PASS: HISTORICAL_SCALAR_MAPPING_REQUIRES_REVIEW");

assert.throws(() => mapProposal({...base, unexpected:"x"}));
console.log("PASS: UNRECOGNIZED_FIELD_REJECTED");

assert.throws(() => mapProposal({...base, parent_section:"1"}));
console.log("PASS: PARENT_SECTION_TYPE_ENFORCED");

console.log("DIAGNOSTIC_DIGEST:", first);
console.log("ACTUAL_PROPOSAL_SHA256: NOT_CALCULATED");
console.log("HISTORICAL_RECORD_ADMISSION: NOT_GRANTED");
console.log("PROPOSAL_MAPPING_DIAGNOSTICS: PASS");

const invalidBinding = {...base, source_sha256:"a".repeat(64)};
assert.throws(() => mapProposal(invalidBinding),
  /SOURCE_SHA256_BINDING_MISMATCH/);
console.log("PASS: SOURCE_SHA256_BINDING_REJECTION");
