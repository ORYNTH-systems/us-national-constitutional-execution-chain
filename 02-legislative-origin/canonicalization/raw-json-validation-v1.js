"use strict";

const { canonicalize } = require("./jcs-v1");

function parseStrict(raw) {
  if (typeof raw !== "string") throw Error("RAW_JSON_STRING_REQUIRED");

  let i = 0;
  const ws = () => {
    while (i < raw.length && /[\x20\x09\x0a\x0d]/.test(raw[i])) i++;
  };

  function string() {
    const start = i;
    if (raw[i++] !== '"') throw Error("EXPECTED_STRING");

    let escaped = false;
    let closed = false;

    while (i < raw.length) {
      const c = raw[i++];

      if (escaped) {
        escaped = false;
        continue;
      }
      if (c === "\\") {
        escaped = true;
        continue;
      }
      if (c === '"') {
        closed = true;
        break;
      }
      if (c.charCodeAt(0) < 32) throw Error("CONTROL_CHARACTER");
    }

    if (!closed) throw Error("UNTERMINATED_STRING");
    return JSON.parse(raw.slice(start, i));
  }

  function value() {
    ws();

    if (raw[i] === '"') return string();

    if (raw[i] === "{") {
      i++;
      const result = Object.create(null);
      const seen = new Set();
      ws();

      if (raw[i] === "}") {
        i++;
        return result;
      }

      while (true) {
        ws();
        const key = string();

        if (seen.has(key)) throw Error("DUPLICATE_PROPERTY");
        seen.add(key);

        ws();
        if (raw[i++] !== ":") throw Error("EXPECTED_COLON");
        result[key] = value();

        ws();
        const c = raw[i++];
        if (c === "}") break;
        if (c !== ",") throw Error("EXPECTED_COMMA_OR_BRACE");
      }
      return result;
    }

    if (raw[i] === "[") {
      i++;
      const result = [];
      ws();

      if (raw[i] === "]") {
        i++;
        return result;
      }

      while (true) {
        result.push(value());
        ws();
        const c = raw[i++];
        if (c === "]") break;
        if (c !== ",") throw Error("EXPECTED_COMMA_OR_BRACKET");
      }
      return result;
    }

    const remainder = raw.slice(i);
    const match = /^(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/.exec(remainder);

    if (!match) throw Error("INVALID_JSON_VALUE");

    i += match[0].length;
    return JSON.parse(match[0]);
  }

  const result = value();
  ws();

  if (i !== raw.length) throw Error("TRAILING_JSON_DATA");

  // Reject invalid Unicode and nonfinite values before returning.
  canonicalize(result);
  return result;
}

module.exports = { parseStrict };
