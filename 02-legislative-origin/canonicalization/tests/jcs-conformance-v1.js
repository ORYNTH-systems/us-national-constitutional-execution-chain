"use strict";

const assert = require("node:assert/strict");
const { canonicalize, canonicalBytes } = require("../jcs-v1");
const { parseStrict } = require("../raw-json-validation-v1");

let passed = 0;

function check(name, fn) {
  fn();
  passed++;
  console.log("PASS:", name);
}

check("PROPERTY_SORT", () =>
  assert.equal(canonicalize({z:1,a:2}), '{"a":2,"z":1}'));

check("RECURSIVE_SORT", () =>
  assert.equal(canonicalize({b:{z:1,a:2},a:[true,null]}),
    '{"a":[true,null],"b":{"a":2,"z":1}}'));

check("NEGATIVE_ZERO", () =>
  assert.equal(canonicalize(-0), "0"));

check("NUMBER_EXPONENT", () =>
  assert.equal(canonicalize(1e30), "1e+30"));

check("CONTROL_ESCAPING", () =>
  assert.equal(canonicalize("\u0000\n"), '"\\u0000\\n"'));

check("UTF16_ORDER", () =>
  assert.equal(
    canonicalize({["\uE000"]:1,["\uD800\uDC00"]:2}),
    '{"\uD800\uDC00":2,"\uE000":1}'
  ));

check("NONFINITE_REJECTION", () => {
  assert.throws(() => canonicalize(NaN));
  assert.throws(() => canonicalize(Infinity));
  assert.throws(() => canonicalize(-Infinity));
});

check("INVALID_SURROGATES", () => {
  assert.throws(() => canonicalize("\uD800"));
  assert.throws(() => canonicalize("\uDC00"));
  assert.throws(() => canonicalize({["\uD800"]:1}));
});

check("DUPLICATE_RAW_PROPERTY", () => {
  assert.throws(() => parseStrict('{"a":1,"a":2}'));
  assert.throws(() => parseStrict('{"a":1,"\\u0061":2}'));
  assert.throws(() => parseStrict('{"x":{"b":1,"b":2}}'));
});

check("RAW_JSON_VALIDATION", () => {
  assert.equal(canonicalize(parseStrict('{"z":1,"a":2}')),
    '{"a":2,"z":1}');
  assert.throws(() => parseStrict('{"x":1,}'));
  assert.throws(() => parseStrict('{"x":1} trailing'));
  assert.throws(() => parseStrict('{"x":1e999}'));
});

check("UNSUPPORTED_VALUES", () => {
  assert.throws(() => canonicalize({x:undefined}));
  assert.throws(() => canonicalize({x:1n}));
  assert.throws(() => canonicalize([,1]));
});

check("UTF8_BYTE_STABILITY", () => {
  const a = canonicalBytes({z:1,a:2});
  const b = canonicalBytes({a:2,z:1});
  assert.ok(a.equals(b));
  assert.equal(a.toString("hex").startsWith("efbbbf"), false);
});

console.log("LOCAL_DIAGNOSTICS_PASSED:", passed);
console.log("FORMAL_RFC8785_CONFORMANCE: NOT_ESTABLISHED");
console.log("NCEC_FORMAL_CONFORMANCE: 0_OF_15");

check("ARRAY_EXTRA_PROPERTY_REJECTED", () => {
  const a = [1,2];
  a.extra = 3;
  assert.throws(() => canonicalize(a), /ARRAY_EXTRA_PROPERTY/);
});

check("SYMBOL_PROPERTY_REJECTED", () => {
  const a = {x:1};
  a[Symbol("hidden")] = 2;
  assert.throws(() => canonicalize(a), /SYMBOL_PROPERTY/);
});

check("ACCESSOR_AND_CYCLE_REJECTED", () => {
  const a = {};
  Object.defineProperty(a, "x", {enumerable:true, get(){return 1;}});
  assert.throws(() => canonicalize(a), /ACCESSOR_PROPERTY/);

  const b = {};
  b.self = b;
  assert.throws(() => canonicalize(b), /CYCLIC_VALUE/);
});
