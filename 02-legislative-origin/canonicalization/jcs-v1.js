"use strict";

function validateUnicode(s) {
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c >= 0xD800 && c <= 0xDBFF) {
      if (++i >= s.length) throw Error("INVALID_UNICODE");
      const n = s.charCodeAt(i);
      if (n < 0xDC00 || n > 0xDFFF) throw Error("INVALID_UNICODE");
    } else if (c >= 0xDC00 && c <= 0xDFFF) {
      throw Error("INVALID_UNICODE");
    }
  }
}

function canonicalize(value) {
  const active = new WeakSet();

  function encode(v) {
    if (v === null) return "null";
    if (typeof v === "string") {
      validateUnicode(v);
      return JSON.stringify(v);
    }
    if (typeof v === "boolean") return v ? "true" : "false";
    if (typeof v === "number") {
      if (!Number.isFinite(v)) throw Error("NONFINITE_NUMBER");
      return JSON.stringify(v);
    }
    if (typeof v !== "object") throw Error("UNSUPPORTED_VALUE");

    if (active.has(v)) throw Error("CYCLIC_VALUE");
    active.add(v);
    try {
      if (Object.getOwnPropertySymbols(v).length !== 0) {
        throw Error("SYMBOL_PROPERTY");
      }

      if (Array.isArray(v)) {
        const keys = Reflect.ownKeys(v);
        if (keys.length !== v.length + 1 ||
            !keys.includes("length")) {
          throw Error("ARRAY_EXTRA_PROPERTY");
        }
        const out = [];
        for (let i = 0; i < v.length; i++) {
          const key = String(i);
          const d = Object.getOwnPropertyDescriptor(v, key);
          if (!d || !Object.hasOwn(d, "value")) {
            throw Error("SPARSE_OR_ACCESSOR_ARRAY");
          }
          out.push(encode(d.value));
        }
        return "[" + out.join(",") + "]";
      }

      const proto = Object.getPrototypeOf(v);
      if (proto !== Object.prototype && proto !== null) {
        throw Error("UNSUPPORTED_OBJECT");
      }

      const keys = Object.keys(v);
      if (Reflect.ownKeys(v).length !== keys.length) {
        throw Error("NONENUMERABLE_PROPERTY");
      }

      keys.sort();
      const out = [];
      for (const key of keys) {
        validateUnicode(key);
        const d = Object.getOwnPropertyDescriptor(v, key);
        if (!d || !Object.hasOwn(d, "value")) {
          throw Error("ACCESSOR_PROPERTY");
        }
        out.push(JSON.stringify(key) + ":" + encode(d.value));
      }
      return "{" + out.join(",") + "}";
    } finally {
      active.delete(v);
    }
  }

  return encode(value);
}

function canonicalBytes(value) {
  return Buffer.from(canonicalize(value), "utf8");
}

module.exports = { canonicalize, canonicalBytes, validateUnicode };
