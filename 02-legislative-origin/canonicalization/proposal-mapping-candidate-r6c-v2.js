"use strict";

// NCEC-R6C candidate v2. REM-09/REM-10 provisional.
// PROVISIONAL / NOT ADOPTED / NOT HISTORICAL.
// No governmental authority or evidence admission is granted.

const crypto = require("node:crypto");
const { canonicalBytes } = require("./jcs-v1");

const fields = Object.freeze([
  "proposal_id", "candidate_id", "parent_section",
  "source_text", "source_sha256", "proposed_label",
  "rationale", "dependencies", "rights_impact",
  "proposer", "proposed_at"
]);

function ownDataValue(object, key) {
  const descriptor = Object.getOwnPropertyDescriptor(object, key);
  if (!descriptor) {
    throw Error("MISSING_FIELD_" + key);
  }
  if (!Object.hasOwn(descriptor, "value")) {
    throw Error("ACCESSOR_FIELD");
  }
  return descriptor.value;
}

function nestedRecord(value, name) {
  if (!value || typeof value !== "object" ||
      Array.isArray(value)) {
    throw Error("TYPED_MAPPING_REQUIRED_" + name);
  }
  return value;
}

function requiredString(object, key) {
  const value = ownDataValue(object, key);
  if (typeof value !== "string") {
    throw Error("INVALID_FIELD_" + key);
  }
  return value;
}

function mapProposal(record) {
  if (!record || typeof record !== "object" ||
      Array.isArray(record)) {
    throw Error("INVALID_PROPOSAL");
  }

  // Inspect every top-level descriptor before reading values.
  const descriptors = Object.getOwnPropertyDescriptors(record);
  for (const key of Reflect.ownKeys(record)) {
    if (typeof key !== "string" ||
        (!fields.includes(key) && key !== "state")) {
      throw Error("UNRECOGNIZED_FIELD");
    }
    if (!Object.hasOwn(descriptors[key], "value")) {
      throw Error("ACCESSOR_FIELD");
    }
  }

  const result = Object.create(null);
  for (const field of fields) {
    result[field] = ownDataValue(record, field);
  }

  if (!Number.isSafeInteger(result.parent_section) ||
      result.parent_section < 1) {
    throw Error("INVALID_PARENT_SECTION");
  }

  for (const field of fields) {
    if (["parent_section", "dependencies",
         "rights_impact"].includes(field)) {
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

  const dependencies = nestedRecord(
    result.dependencies, "dependencies"
  );
  const rightsImpact = nestedRecord(
    result.rights_impact, "rights_impact"
  );

  // Inspect nested required fields before reading their values.
  const dependencyFields = [
    "status", "original_narrative", "references"
  ];
  for (const field of dependencyFields) {
    const descriptor =
      Object.getOwnPropertyDescriptor(dependencies, field);
    if (!descriptor) {
      throw Error("MISSING_FIELD_dependencies." + field);
    }
    if (!Object.hasOwn(descriptor, "value")) {
      throw Error("ACCESSOR_FIELD");
    }
  }

  const rightsFields = ["status", "rationale"];
  for (const field of rightsFields) {
    const descriptor =
      Object.getOwnPropertyDescriptor(rightsImpact, field);
    if (!descriptor) {
      throw Error("MISSING_FIELD_rights_impact." + field);
    }
    if (!Object.hasOwn(descriptor, "value")) {
      throw Error("ACCESSOR_FIELD");
    }
  }

  const dependencyStatus =
    requiredString(dependencies, "status");
  const originalNarrative =
    requiredString(dependencies, "original_narrative");
  const references =
    ownDataValue(dependencies, "references");
  const rightsStatus =
    requiredString(rightsImpact, "status");
  const rightsRationale =
    requiredString(rightsImpact, "rationale");

  if (!Array.isArray(references)) {
    throw Error("INVALID_FIELD_dependencies.references");
  }

  // REM-09: Reject holes and accessor elements before copying.
  // Array Proxy behavior is not certified for direct object inputs.
  const referenceSnapshot = new Array(references.length);
  for (let i = 0; i < references.length; i++) {
    const descriptor =
      Object.getOwnPropertyDescriptor(references, String(i));
    if (!descriptor) {
      throw Error("SPARSE_REFERENCE_ARRAY");
    }
    if (!Object.hasOwn(descriptor, "value")) {
      throw Error("ACCESSOR_REFERENCE_ELEMENT");
    }
    referenceSnapshot[i] = descriptor.value;
  }

  // Status vocabulary and reference element schema remain
  // unresolved. Do not invent additional restrictions.
  // Preserve strings without trimming or normalization.
  result.dependencies = Object.assign(Object.create(null), {
    status: dependencyStatus,
    original_narrative: originalNarrative,
    references: referenceSnapshot
  });
  result.rights_impact = Object.assign(Object.create(null), {
    status: rightsStatus,
    rationale: rightsRationale
  });

  // Diagnostic canonicalization only.
  canonicalBytes(result);
  return result;
}

function diagnosticDigest(record) {
  return crypto.createHash("sha256")
    .update(canonicalBytes(mapProposal(record)))
    .digest("hex");
}

// REM-10: Trusted entry point for raw JSON text.
// This does not certify the historical source or JSON validator.
// Direct mapProposal(object) remains unsuitable for untrusted Proxies.
function mapRawJson(rawText) {
  if (typeof rawText !== "string") {
    throw Error("RAW_JSON_TEXT_REQUIRED");
  }

  const parsed = JSON.parse(rawText);
  return mapProposal(parsed);
}

function diagnosticDigestRawJson(rawText) {
  return crypto.createHash("sha256")
    .update(canonicalBytes(mapRawJson(rawText)))
    .digest("hex");
}

module.exports = {
  fields,
  mapProposal,
  diagnosticDigest,
  mapRawJson,
  diagnosticDigestRawJson
};
