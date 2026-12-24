// Turns an HTML string into plain text lines. Runs in the offscreen document (it needs DOMParser).
// Nothing here runs on the pages you browse.
const BLOCK = new Set([
  "ADDRESS", "ARTICLE", "ASIDE", "BLOCKQUOTE", "BR", "DD", "DIV", "DL", "DT", "FIELDSET", "FIGCAPTION", "FIGURE",
  "FOOTER", "FORM", "H1", "H2", "H3", "H4", "H5", "H6", "HEADER", "HR", "LI", "MAIN", "NAV", "OL", "P", "PRE",
  "SECTION", "TABLE", "TBODY", "THEAD", "TFOOT", "TR", "TD", "TH", "UL", "OPTION", "BUTTON", "LABEL", "CAPTION",
]);
const CONTAINER = new Set([
  "SECTION", "ARTICLE", "ASIDE", "MAIN", "DIV", "LI", "UL", "OL", "DL", "TR", "TABLE", "TBODY", "TD", "FORM", "FIELDSET", "P", "DD",
]);
const SKIP = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE", "SVG", "IFRAME", "OBJECT", "CANVAS", "HEAD"]);

export function textOf(node) {
  const parts = [];
  (function walk(n) {
    if (n.nodeType === 3) { parts.push(n.nodeValue); return; }
    if (n.nodeType !== 1 && n.nodeType !== 9 && n.nodeType !== 11) return;
    const tag = n.nodeName ? n.nodeName.toUpperCase() : "";
    if (SKIP.has(tag)) return;
    if (tag === "INPUT" && n.getAttribute && /^(submit|button)$/i.test(n.getAttribute("type") || "")) {
      parts.push("\n" + (n.getAttribute("value") || "") + "\n");
      return;
    }
    if (tag === "IMG" && n.getAttribute && n.getAttribute("alt")) parts.push(" " + n.getAttribute("alt") + " ");
    const block = BLOCK.has(tag);
    if (block) parts.push("\n");
    for (const c of n.childNodes) walk(c);
    if (block) parts.push("\n");
  })(node);
  return parts.join("");
}

// The smallest part of the page that contains `phrase`, widened a little so nearby text is included.
export function partContaining(doc, phrase) {
  const body = doc.body || doc.documentElement;
  if (!body || !phrase) return null;
  const all = body.querySelectorAll("*");
  let best = null;
  for (const el of all) {
    if (SKIP.has(el.nodeName.toUpperCase())) continue;
    // first place on the page that contains the phrase, as deep as possible
    if ((el.textContent || "").includes(phrase) && (!best || best.contains(el))) best = el;
  }
  if (!best) return null;
  // Widen to the nearest box (section, list item, table row, div…) that holds more than the phrase itself,
  // so a heading or a label brings its content with it.
  const need = phrase.replace(/\s+/g, "").length + 5;
  let el = best;
  while (el.parentElement && el !== body &&
    (!CONTAINER.has(el.nodeName.toUpperCase()) || (el.textContent || "").replace(/\s+/g, "").length < need)) {
    el = el.parentElement;
  }
  return el;
}

export function extract(html, mode, target, baseUrl) {
  const doc = new DOMParser().parseFromString(html, "text/html");
  const title = (doc.querySelector("title") && doc.querySelector("title").textContent.trim()) || "";
  let text = "";
  let found = true;
  if (mode === "selector") {
    let nodes = [];
    try { nodes = [...doc.querySelectorAll(target)]; } catch { return { title, text: "", found: false, badSelector: true }; }
    found = nodes.length > 0;
    text = nodes.map(textOf).join("\n");
  } else if (mode === "contains") {
    const el = partContaining(doc, target);
    found = !!el;
    text = el ? textOf(el) : "";
  } else {
    text = textOf(doc.body || doc.documentElement);
  }
  return { title, text, found, baseUrl };
}
