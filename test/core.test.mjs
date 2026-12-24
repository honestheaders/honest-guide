import test from "node:test";
import assert from "node:assert/strict";
import {
  normalizeText, hashText, diffLines, diffSummary, detectCharset, shouldNotify, isDue, allowedInterval,
  originPattern, cleanWatch, isWebUrl, FREE_INTERVALS,
} from "../lib/core.js";

test("normalizeText trims, collapses, drops empty lines", () => {
  assert.equal(normalizeText("  a   b \n\n\t c\u3000d \r\n"), "a b\nc d");
});
test("normalizeText ignoreNumbers", () => {
  assert.equal(normalizeText("Updated 2026-12-24 10:30, 1,234 views", { ignoreNumbers: true }), "Updated # #, # views");
  assert.equal(normalizeText("残り３個", { ignoreNumbers: true }), "残り#個");
});
test("hashText stable and different", () => {
  assert.equal(hashText("abc"), hashText("abc"));
  assert.notEqual(hashText("abc"), hashText("abd"));
});
test("diffLines finds added and removed lines", () => {
  const rows = diffLines("a\nb\nc", "a\nB\nc\nd");
  assert.deepEqual(rows.filter((r) => r.type !== "same").map((r) => r.type + r.text), ["delb", "addB", "addd"]);
});
test("diffSummary keeps context and gaps", () => {
  const old = Array.from({ length: 20 }, (_, i) => "l" + i).join("\n");
  const neu = old.replace("l10", "X");
  const s = diffSummary(diffLines(old, neu), 1);
  assert.ok(s.some((r) => r.type === "gap"));
  assert.ok(s.some((r) => r.type === "add" && r.text === "X"));
  assert.ok(s.length < 10);
});
test("detectCharset header, meta, aliases", () => {
  assert.equal(detectCharset("text/html; charset=Shift_JIS", ""), "shift_jis");
  assert.equal(detectCharset("text/html", '<meta charset="EUC-JP">'), "euc-jp");
  assert.equal(detectCharset("text/html", '<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">'), "shift_jis");
  assert.equal(detectCharset("", ""), "utf-8");
});
test("Shift_JIS decodes in node's TextDecoder (sanity)", () => {
  const sjis = new Uint8Array([0x82, 0xa0]); // あ
  assert.equal(new TextDecoder("shift_jis").decode(sjis), "あ");
});
test("shouldNotify keyword appears / disappears", () => {
  assert.equal(shouldNotify("a", "a", "", "appears"), false);
  assert.equal(shouldNotify("a", "b", "", "appears"), true);
  assert.equal(shouldNotify("Sold out", "In stock", "In stock", "appears"), true);
  assert.equal(shouldNotify("Sold out x", "Sold out y", "In stock", "appears"), false);
  assert.equal(shouldNotify("Sold out", "In stock", "Sold out", "disappears"), true);
});
test("isDue respects interval and pause", () => {
  const now = 10_000_000;
  assert.equal(isDue({ enabled: true, intervalMin: 60 }, now), true);
  assert.equal(isDue({ enabled: true, intervalMin: 60, lastCheck: now - 30 * 60000 }, now), false);
  assert.equal(isDue({ enabled: true, intervalMin: 60, lastCheck: now - 60 * 60000 }, now), true);
  assert.equal(isDue({ enabled: false, intervalMin: 60 }, now), false);
});
test("allowedInterval clamps free plan", () => {
  assert.equal(allowedInterval(5, false), 60);
  assert.equal(allowedInterval(5, true), 5);
  assert.ok(FREE_INTERVALS.includes(allowedInterval(999, false)));
});
test("originPattern and isWebUrl", () => {
  assert.equal(originPattern("https://www.example.com/a/b?c=1"), "https://www.example.com/*");
  assert.throws(() => originPattern("file:///etc/passwd"));
  assert.equal(isWebUrl("chrome://extensions"), false);
});
test("cleanWatch validates and strips Pro fields on free plan", () => {
  const w = cleanWatch({ url: "https://example.com", mode: "contains", target: " 在庫 ", keyword: "x", intervalMin: 5 }, false);
  assert.equal(w.target, "在庫");
  assert.equal(w.keyword, "");
  assert.equal(w.intervalMin, 60);
  assert.throws(() => cleanWatch({ url: "https://example.com", mode: "selector", target: "" }, true));
  assert.throws(() => cleanWatch({ url: "javascript:alert(1)" }, true));
});
