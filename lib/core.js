// Pure helpers (no Chrome APIs) so they can be tested with `node --test`.

export const FREE_MAX_WATCHES = 5;
export const PRO_MAX_WATCHES = 200;
export const FREE_INTERVALS = [60, 180, 360, 720, 1440];
export const PRO_INTERVALS = [5, 10, 15, 30, ...FREE_INTERVALS];
export const MAX_TEXT = 50000;      // characters kept per snapshot
export const PRO_HISTORY = 10;      // snapshots kept for Pro
export const LITTLE_TEXT = 120;     // below this, the page probably builds its text with JavaScript

export function originPattern(url) {
  const u = new URL(url);
  if (u.protocol !== "https:" && u.protocol !== "http:") throw new Error("errOnlyWeb");
  return `${u.protocol}//${u.hostname}/*`;
}

export function isWebUrl(url) {
  try {
    const u = new URL(url);
    return u.protocol === "https:" || u.protocol === "http:";
  } catch {
    return false;
  }
}

// Lines trimmed, inner spaces collapsed, empty lines dropped.
export function normalizeText(text, { ignoreNumbers = false } = {}) {
  let lines = String(text || "")
    .replace(/\r\n?/g, "\n")
    .split("\n")
    .map((l) => l.replace(/[\s\u00a0\u3000]+/g, " ").trim())
    .filter(Boolean);
  if (ignoreNumbers) lines = lines.map((l) => l.replace(/[0-9０-９]+([.,:/-][0-9０-９]+)*/g, "#"));
  const out = lines.join("\n");
  return out.length > MAX_TEXT ? out.slice(0, MAX_TEXT) : out;
}

// Small, stable hash (FNV-1a 32-bit) so we can compare snapshots quickly.
export function hashText(text) {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(16).padStart(8, "0");
}

// Line diff (LCS). Returns [{type: "same"|"add"|"del", text}]
export function diffLines(oldText, newText, maxLines = 3000) {
  const a = String(oldText || "").split("\n").filter((l) => l !== "").slice(0, maxLines);
  const b = String(newText || "").split("\n").filter((l) => l !== "").slice(0, maxLines);
  // trim common head/tail first (fast path)
  let start = 0;
  while (start < a.length && start < b.length && a[start] === b[start]) start++;
  let endA = a.length, endB = b.length;
  while (endA > start && endB > start && a[endA - 1] === b[endB - 1]) { endA--; endB--; }
  const midA = a.slice(start, endA), midB = b.slice(start, endB);
  const n = midA.length, m = midB.length;
  const out = a.slice(0, start).map((text) => ({ type: "same", text }));
  if (n * m > 4_000_000) {
    // too big for LCS: show everything removed / added
    midA.forEach((text) => out.push({ type: "del", text }));
    midB.forEach((text) => out.push({ type: "add", text }));
  } else {
    const dp = Array.from({ length: n + 1 }, () => new Uint32Array(m + 1));
    for (let i = n - 1; i >= 0; i--)
      for (let j = m - 1; j >= 0; j--)
        dp[i][j] = midA[i] === midB[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    let i = 0, j = 0;
    while (i < n && j < m) {
      if (midA[i] === midB[j]) { out.push({ type: "same", text: midA[i] }); i++; j++; }
      else if (dp[i + 1][j] >= dp[i][j + 1]) { out.push({ type: "del", text: midA[i] }); i++; }
      else { out.push({ type: "add", text: midB[j] }); j++; }
    }
    while (i < n) out.push({ type: "del", text: midA[i++] });
    while (j < m) out.push({ type: "add", text: midB[j++] });
  }
  a.slice(endA).forEach((text) => out.push({ type: "same", text }));
  return out;
}

// Only the changed lines plus a little context, for display.
export function diffSummary(rows, context = 2) {
  const keep = new Set();
  rows.forEach((r, i) => {
    if (r.type !== "same") for (let k = i - context; k <= i + context; k++) keep.add(k);
  });
  const out = [];
  let gap = false;
  rows.forEach((r, i) => {
    if (keep.has(i)) { out.push(r); gap = false; }
    else if (!gap) { out.push({ type: "gap", text: "…" }); gap = true; }
  });
  return out;
}

// Character set of an HTML response: header first, then <meta> in the first bytes.
export function detectCharset(contentType, headBytesAscii) {
  const fromHeader = /charset\s*=\s*["']?([\w.:-]+)/i.exec(contentType || "");
  if (fromHeader) return cleanCharset(fromHeader[1]);
  const meta = /<meta[^>]+charset\s*=\s*["']?([\w.:-]+)/i.exec(headBytesAscii || "");
  if (meta) return cleanCharset(meta[1]);
  return "utf-8";
}

function cleanCharset(c) {
  const v = c.toLowerCase();
  if (v === "sjis" || v === "x-sjis" || v === "shift-jis" || v === "ms932" || v === "windows-31j") return "shift_jis";
  if (v === "eucjp" || v === "x-euc-jp") return "euc-jp";
  return v;
}

// Should we tell the user? (keyword condition is a Pro feature)
export function shouldNotify(oldText, newText, keyword, keywordMode) {
  if (oldText === newText) return false;
  const k = String(keyword || "").trim();
  if (!k) return true;
  const had = oldText.includes(k), has = newText.includes(k);
  if (keywordMode === "disappears") return had && !has;
  return has && !had; // "appears"
}

export function isDue(watch, now) {
  if (!watch.enabled) return false;
  if (!watch.lastCheck) return true;
  return now - watch.lastCheck >= watch.intervalMin * 60000 - 30000;
}

export function allowedInterval(min, pro) {
  const list = pro ? PRO_INTERVALS : FREE_INTERVALS;
  return list.includes(min) ? min : list.reduce((best, v) => (Math.abs(v - min) < Math.abs(best - min) ? v : best), list[0]);
}

export function newId() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
}

// Validate a watch coming from the form or from an imported file.
export function cleanWatch(w, pro) {
  if (!w || typeof w !== "object") throw new Error("errBadWatch");
  const url = String(w.url || "").trim();
  if (!isWebUrl(url)) throw new Error("errOnlyWeb");
  const mode = ["page", "contains", "selector"].includes(w.mode) ? w.mode : "page";
  const target = String(w.target || "").trim().slice(0, 500);
  if (mode !== "page" && !target) throw new Error("errNeedTarget");
  return {
    id: typeof w.id === "string" && w.id ? w.id.slice(0, 40) : newId(),
    url,
    title: String(w.title || new URL(url).hostname).trim().slice(0, 120),
    mode,
    target: mode === "page" ? "" : target,
    ignoreNumbers: !!w.ignoreNumbers,
    useCookies: !!w.useCookies,
    keyword: pro ? String(w.keyword || "").trim().slice(0, 200) : "",
    keywordMode: w.keywordMode === "disappears" ? "disappears" : "appears",
    intervalMin: allowedInterval(Number(w.intervalMin) || 60, pro),
    enabled: w.enabled !== false,
  };
}
