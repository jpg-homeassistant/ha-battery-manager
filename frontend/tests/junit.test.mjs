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
