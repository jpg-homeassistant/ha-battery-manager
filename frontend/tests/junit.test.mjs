import assert from "node:assert/strict";
import test from "node:test";
import { junit } from "./junit.mjs";

test("JUnit keeps readable diagnostics and removes terminal/XML controls", () => {
  const failure = '\x1b[31mError: Óptica\x1b[0m\x00\x0b\uD800\uFFFE <x> & "msg"\nsegunda';
  assert.equal(junit("synthetic", [{name: "grouping.html", seconds: 1, assertions: 16, failure}]),
    '<testsuite tests="1" failures="1"><testcase classname="synthetic" name="grouping.html" ' +
    'time="1" assertions="16"><failure message="Error: Óptica &lt;x> &amp; &quot;msg&quot;' +
    '&#10;segunda"/></testcase></testsuite>\n');
});

test("Chromium startup keeps the missing library and exit code only", async () => {
  const { launchDiagnostic } = await import("./browser-readiness.mjs");
  const detail = launchDiagnostic(new Error(
    "Target closed\n<launching> /private/path --some-private-option\n" +
    "error while loading shared libraries: libnspr4.so: cannot open shared object file\n" +
    "[pid=10] <process did exit: exitCode=127, signal=null>"
  ));
  assert.match(detail, /libnspr4\.so.*exit 127/);
  assert.doesNotMatch(detail, /private|launching/);
  assert.match(launchDiagnostic(new Error("Executable doesn't exist at /private")), /missing/);
  assert.match(launchDiagnostic(new Error("Target closed")), /could not start/);
});
