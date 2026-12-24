import {
  FREE_MAX_WATCHES, PRO_HISTORY, LITTLE_TEXT, normalizeText, hashText, diffLines, shouldNotify, isDue,
  allowedInterval, originPattern, cleanWatch,
} from "./lib/core.js";
import { loadState, updateState } from "./lib/state.js";
import { isPro } from "./lib/license.js";
import { downloadPage } from "./lib/fetcher.js";

const t = (key, subs) => chrome.i18n.getMessage(key, subs) || key;
const TICK = "hpw-tick";

async function ensureAlarm() {
  const a = await chrome.alarms.get(TICK);
  if (!a) await chrome.alarms.create(TICK, { periodInMinutes: 5, delayInMinutes: 1 });
}
chrome.runtime.onInstalled.addListener(async (details) => {
  await ensureAlarm();
  await refreshBadge();
  if (details.reason === "install") chrome.runtime.openOptionsPage();
});
chrome.runtime.onStartup.addListener(async () => { await ensureAlarm(); await refreshBadge(); });
chrome.alarms.onAlarm.addListener((a) => { if (a.name === TICK) runDue().catch(() => {}); });

// ---------- offscreen document (turns HTML into text) ----------
let creating = null;
async function ensureOffscreen() {
  if (chrome.runtime.getContexts) {
    const ctx = await chrome.runtime.getContexts({ contextTypes: ["OFFSCREEN_DOCUMENT"] });
    if (ctx.length) return;
  } else if (chrome.offscreen.hasDocument && (await chrome.offscreen.hasDocument())) return;
  if (!creating) {
    creating = chrome.offscreen.createDocument({
      url: "offscreen.html",
      reasons: ["DOM_PARSER"],
      justification: "Read the text of the pages the user chose to watch.",
    }).catch((e) => { if (!String(e.message).includes("single offscreen")) throw e; })
      .finally(() => { creating = null; });
  }
  await creating;
}
async function extractText(html, mode, target, url) {
  await ensureOffscreen();
  const r = await chrome.runtime.sendMessage({ to: "offscreen", type: "extract", html, mode, target, url });
  if (!r || !r.ok) throw new Error("errParse");
  return r;
}

// ---------- one check ----------
async function readWatch(w) {
  const pattern = originPattern(w.url);
  if (!(await chrome.permissions.contains({ origins: [pattern] }))) throw new Error("errNoPermission");
  const page = await downloadPage(w.url, { useCookies: w.useCookies });
  const r = await extractText(page.html, w.mode, w.target, page.finalUrl);
  if (r.badSelector) throw new Error("errBadSelector");
  const text = normalizeText(r.text, { ignoreNumbers: w.ignoreNumbers });
  return { text, title: r.title, found: r.found };
}

async function checkOne(id, pro) {
  const state = await loadState();
  const w = state.watches.find((x) => x.id === id);
  if (!w) return;
  let result, error = null;
  try { result = await readWatch(w); } catch (e) { error = e; }
  const now = Date.now();
  let notify = null;
  await updateState((s) => {
    const x = s.watches.find((y) => y.id === id);
    if (!x) return;
    x.lastCheck = now;
    if (error) {
      x.status = "error";
      x.error = error.message && error.message.startsWith("err") ? error.message : "errNetwork";
      x.errorDetail = error.detail || "";
      x.errors = (x.errors || 0) + 1;
      return;
    }
    x.errors = 0;
    x.error = "";
    x.errorDetail = "";
    x.status = !result.found ? "notFound" : (x.mode === "page" && result.text.length < LITTLE_TEXT ? "littleText" : "ok");
    if (!x.pageTitle && result.title) x.pageTitle = result.title.slice(0, 120);
    const hash = hashText(result.text);
    if (x.lastHash === undefined) {
      x.lastHash = hash;
      x.lastText = result.text;
      x.firstCheck = now;
      return;
    }
    if (hash === x.lastHash) return;
    const old = x.lastText || "";
    x.prevText = old;
    x.lastText = result.text;
    x.lastHash = hash;
    x.lastChange = now;
    x.changes = (x.changes || 0) + 1;
    if (pro) {
      x.history = [{ t: now, text: result.text }, ...(x.history || [])].slice(0, PRO_HISTORY);
    }
    if (shouldNotify(old, result.text, pro ? x.keyword : "", x.keywordMode)) {
      x.unseen = true;
      if (s.settings.notify) {
        const added = diffLines(old, result.text).find((r) => r.type === "add");
        notify = { id: x.id, title: x.title, line: added ? added.text : "" };
      }
    }
  });
  if (notify) {
    chrome.notifications.create("hpw:" + notify.id + ":" + now, {
      type: "basic",
      iconUrl: "icons/icon128.png",
      title: t("notifTitle", [notify.title]),
      message: notify.line ? notify.line.slice(0, 180) : t("notifChanged"),
      priority: 1,
    });
  }
}

let running = null;
async function runDue(force = false, onlyId = null) {
  if (running) return running;
  running = (async () => {
    const state = await loadState();
    const pro = await isPro(state);
    const now = Date.now();
    const enabled = state.watches.filter((w) => w.enabled);
    const allowed = pro ? enabled : enabled.slice(0, FREE_MAX_WATCHES);
    for (const w of allowed) {
      if (onlyId && w.id !== onlyId) continue;
      const interval = allowedInterval(w.intervalMin, pro);
      if (force || isDue({ ...w, intervalMin: interval }, now)) await checkOne(w.id, pro);
    }
    await refreshBadge();
  })().finally(() => { running = null; });
  return running;
}

async function refreshBadge() {
  const s = await loadState();
  const n = s.watches.filter((w) => w.unseen).length;
  await chrome.action.setBadgeBackgroundColor({ color: "#0f766e" });
  await chrome.action.setBadgeText({ text: n ? String(n) : "" });
}

chrome.notifications.onClicked.addListener((nid) => {
  const id = nid.split(":")[1];
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html#w=" + id) });
  chrome.notifications.clear(nid);
});

// ---------- messages from the popup / options page ----------
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || msg.to !== "bg" || sender.id !== chrome.runtime.id) return;
  (async () => {
    switch (msg.type) {
      case "preview": {
        const state = await loadState();
        const w = cleanWatch(msg.watch, await isPro(state));
        const r = await readWatch(w);
        return { ok: true, text: r.text.slice(0, 4000), length: r.text.length, title: r.title, found: r.found };
      }
      case "checkNow":
        await runDue(true, msg.id || null);
        return { ok: true };
      case "badge":
        await refreshBadge();
        return { ok: true };
      default:
        return { ok: false };
    }
  })().then(sendResponse, (e) => sendResponse({ ok: false, error: e.message || "errNetwork", detail: e.detail || "" }));
  return true;
});

ensureAlarm();
