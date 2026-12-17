"use strict";

const crypto = require("node:crypto");
const { canonicalBytes } = require("./jcs-v1");

const fields = Object.freeze([
  "proposal_id", "candidate_id", "parent_section",
  "source_text", "source_sha256", "proposed_label",
  "rationale", "dependencies", "rights_impact",
  "proposer", "proposed_at"
]);

function mapProposal(record) {
  if (!record || typeof record !== "object" ||
      Array.isArray(record)) throw Error("INVALID_PROPOSAL");

  const result = Object.create(null);
  for (const field of fields) {
    if (!Object.hasOwn(record, field)) {
      throw Error("MISSING_FIELD_" + field);
    }
    result[field] = record[field];
  }

  for (const field of Reflect.ownKeys(record)) {
    if (typeof field !== "string" ||
        (!fields.includes(field) && field !== "state")) {
      throw Error("UNRECOGNIZED_FIELD");
    }
    const d = Object.getOwnPropertyDescriptor(record, field);
    if (!d || !Object.hasOwn(d, "value")) {
      throw Error("ACCESSOR_FIELD");
    }
  }

  if (!Number.isSafeInteger(result.parent_section) ||
      result.parent_section < 1) {
    throw Error("INVALID_PARENT_SECTION");
  }

  for (const field of fields) {
    if (["parent_section","dependencies","rights_impact"].includes(field)) {
      continue;
    }
    if (typeof result[field] !== "string" ||
        result[field].length === 0) {
      throw Error("INVALID_FIELD_" + field);
    }
  }

  if (!/^[a-f0-9]{64}$/.test(result.source_sha256)) {
    throw Error("INVALID_SOURCE_SHA256");
  }

  const actual = crypto.createHash("sha256")
    .update(Buffer.from(result.source_text, "utf8"))
    .digest();

  const claimed = Buffer.from(result.source_sha256, "hex");

  if (!crypto.timingSafeEqual(actual, claimed)) {
    throw Error("SOURCE_SHA256_BINDING_MISMATCH");
  }

  for (const field of ["dependencies","rights_impact"]) {
    const v = result[field];
    if (!v || typeof v !== "object" || Array.isArray(v)) {
      throw Error("TYPED_MAPPING_REQUIRED_" + field);
    }
  }

  // This validates a provisional payload, not a historical admission.
  canonicalBytes(result);
  return result;
}

function diagnosticDigest(record) {
  return crypto.createHash("sha256")
    .update(canonicalBytes(mapProposal(record)))
    .digest("hex");
}

module.exports = { fields, mapProposal, diagnosticDigest };
