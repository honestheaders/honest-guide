// Offscreen document: only turns downloaded HTML into text. It has no access to your tabs.
import { extract } from "./lib/extract.js";

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (!msg || msg.to !== "offscreen" || msg.type !== "extract") return;
  try {
    sendResponse({ ok: true, ...extract(msg.html, msg.mode, msg.target, msg.url) });
  } catch (e) {
    sendResponse({ ok: false, error: String(e && e.message || e) });
  }
  return true;
});
