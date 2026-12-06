import { stripVTControlCharacters } from "node:util";

function attribute(value) {
  return stripVTControlCharacters(String(value))
    .replace(/[^\u0009\u000A\u000D\u0020-\uD7FF\uE000-\uFFFD\u{10000}-\u{10FFFF}]/gu, "")
    .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll('"', "&quot;")
    .replaceAll("\r", "&#13;").replaceAll("\n", "&#10;").replaceAll("\t", "&#9;");
}

export function junit(mode, records) {
  const cases = records.map(({name, failure, seconds, assertions}) =>
    '<testcase classname="' + attribute(mode) + '" name="' + attribute(name) +
    '" time="' + attribute(seconds) + '" assertions="' + attribute(assertions ?? 0) + '">' +
    (failure ? '<failure message="' + attribute(failure) + '"/>' : "") + "</testcase>");
  const failed = records.filter((row) => row.failure).length;
  return '<testsuite tests="' + records.length + '" failures="' + failed + '">' +
    cases.join("") + "</testsuite>\n";
}
