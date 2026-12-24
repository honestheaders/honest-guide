import { loadState, saveState, updateState } from "./lib/state.js";
import { isPro, keyIsValid, normalizeKey, BUY_URL } from "./lib/license.js";
import {
  FREE_MAX_WATCHES, PRO_MAX_WATCHES, FREE_INTERVALS, PRO_INTERVALS, originPattern, cleanWatch, diffLines, diffSummary,
} from "./lib/core.js";
import { t, applyI18n, statusLine, send } from "./lib/ui.js";

const $ = (id) => document.getElementById(id);
applyI18n();
$("ver").textContent = chrome.runtime.getManifest().version;
$("buyPro").href = BUY_URL;

let pro = false;
let editingId = null;

function result(el, msg, ok) {
  el.textContent = msg;
  el.className = "result " + (ok ? "ok" : "err");
}

function intervalLabel(min) {
  if (min < 60) return t("everyMinutes", [String(min)]);
  if (min === 1440) return t("everyDay");
  return t("everyHours", [String(min / 60)]);
}

function fillIntervals(selected) {
  const sel = $("fInterval");
  sel.textContent = "";
  for (const min of PRO_INTERVALS) {
    const o = document.createElement("option");
    o.value = String(min);
    const locked = !pro && !FREE_INTERVALS.includes(min);
    o.textContent = intervalLabel(min) + (locked ? " (Pro)" : "");
    o.disabled = locked;
    sel.append(o);
  }
  sel.value = String(selected && (pro || FREE_INTERVALS.includes(selected)) ? selected : 60);
}

function mode() {
  return document.querySelector('input[name="mode"]:checked').value;
}
function updateTargetField() {
  const m = mode();
  const f = $("fTarget"), help = $("targetHelp");
  f.hidden = help.hidden = m === "page";
  if (m === "contains") { f.placeholder = t("phContains"); help.textContent = t("containsHelp"); }
  if (m === "selector") { f.placeholder = t("phSelector"); help.textContent = t("selectorHelp"); }
}
document.querySelectorAll('input[name="mode"]').forEach((r) => r.addEventListener("change", updateTargetField));

function readForm() {
  return {
    id: editingId || undefined,
    url: $("fUrl").value.trim(),
    title: $("fTitle").value.trim(),
    mode: mode(),
    target: $("fTarget").value,
    intervalMin: Number($("fInterval").value),
    ignoreNumbers: $("fNumbers").checked,
    keyword: $("fKeyword").value,
    keywordMode: $("fKeywordMode").value,
    useCookies: $("fCookies").checked,
  };
}

function resetForm() {
  editingId = null;
  $("formTitle").textContent = t("addTitle");
  $("saveBtn").textContent = t("startWatching");
  $("cancelEdit").hidden = true;
  ["fUrl", "fTitle", "fTarget", "fKeyword"].forEach((id) => ($(id).value = ""));
  $("fNumbers").checked = $("fCookies").checked = false;
  document.querySelector('input[name="mode"][value="page"]').checked = true;
  $("previewBox").hidden = true;
  fillIntervals(60);
  updateTargetField();
}

function fillForm(w) {
  editingId = w.id;
  $("formTitle").textContent = t("editTitle");
  $("saveBtn").textContent = t("save");
  $("cancelEdit").hidden = false;
  $("fUrl").value = w.url;
  $("fTitle").value = w.title;
  document.querySelector(`input[name="mode"][value="${w.mode}"]`).checked = true;
  $("fTarget").value = w.target || "";
  $("fNumbers").checked = !!w.ignoreNumbers;
  $("fCookies").checked = !!w.useCookies;
  $("fKeyword").value = w.keyword || "";
  $("fKeywordMode").value = w.keywordMode || "appears";
  fillIntervals(w.intervalMin);
  updateTargetField();
  $("formCard").scrollIntoView({ behavior: "smooth" });
}

// Chrome asks you to allow just this one site. Must run straight from the click.
function askSite(url) {
  let pattern;
  try { pattern = originPattern(url); } catch { return Promise.resolve(false); }
  return chrome.permissions.request({ origins: [pattern] });
}

$("previewBtn").addEventListener("click", async () => {
  const f = readForm();
  const box = $("previewBox"), r = $("formResult");
  const granted = await askSite(f.url).catch(() => false);
  if (!granted) { result(r, t("errNoPermission"), false); return; }
  result(r, t("checking"), true);
  const res = await send({ type: "preview", watch: f });
  if (!res || !res.ok) { result(r, t(res && res.error || "errNetwork") + (res && res.detail ? ` (${res.detail})` : ""), false); box.hidden = true; return; }
  if (!$("fTitle").value && res.title) $("fTitle").value = res.title.slice(0, 120);
  if (!res.found) result(r, t("previewNotFound"), false);
  else if (f.mode === "page" && res.length < 120) result(r, t("statusLittleText"), false);
  else result(r, t("previewOk", [String(res.length)]), true);
  box.textContent = res.text || "—";
  box.hidden = false;
});

$("saveBtn").addEventListener("click", async () => {
  const f = readForm();
  const r = $("formResult");
  const granted = await askSite(f.url).catch(() => false);
  if (!granted) { result(r, t("errNoPermission"), false); return; }
  let w;
  try { w = cleanWatch(f, pro); } catch (e) { result(r, t(e.message), false); return; }
  const err = await updateState((s) => {
    const i = s.watches.findIndex((x) => x.id === w.id);
    if (i >= 0) {
      const old = s.watches[i];
      const sameTarget = old.url === w.url && old.mode === w.mode && old.target === w.target && old.ignoreNumbers === w.ignoreNumbers;
      // If what you watch changed, start again from a fresh snapshot.
      s.watches[i] = sameTarget ? { ...old, ...w } : { ...w, createdAt: old.createdAt };
      return null;
    }
    const max = pro ? PRO_MAX_WATCHES : FREE_MAX_WATCHES;
    if (s.watches.length >= max) return pro ? "errProLimit" : "errFreeLimit";
    s.watches.push({ ...w, createdAt: Date.now() });
    return null;
  });
  if (err) { result(r, t(err, [String(FREE_MAX_WATCHES)]), false); return; }
  result(r, editingId ? t("saved") : t("added"), true);
  const id = w.id;
  resetForm();
  await send({ type: "checkNow", id });
  render();
});
$("cancelEdit").addEventListener("click", resetForm);

// ---------- list ----------
async function render() {
  const state = await loadState();
  pro = await isPro(state);
  $("plan").textContent = pro ? "Pro" : t("planFree");
  $("plan").className = "badge" + (pro ? " on" : "");
  $("proState").textContent = pro ? t("proOn") : t("proOff");
  $("proState").className = "badge" + (pro ? " on" : "");
  if (pro && !$("proKey").value) $("proKey").value = state.proKey;
  $("fKeyword").disabled = $("fKeywordMode").disabled = !pro;
  $("sNotify").checked = state.settings.notify !== false;
  $("limitNote").textContent = pro ? "" : t("freeLimitNote", [String(state.watches.length), String(FREE_MAX_WATCHES)]);
  const list = $("watchList");
  list.textContent = "";
  $("emptyNote").hidden = state.watches.length > 0;
  state.watches.forEach((w, i) => {
    const row = document.createElement("div");
    row.className = "watch" + (w.unseen ? " changed" : "");
    const top = document.createElement("div");
    top.className = "row-between";
    const name = document.createElement("a");
    name.href = w.url;
    name.target = "_blank";
    name.rel = "noopener noreferrer";
    name.className = "wname";
    name.textContent = w.title;
    const st = statusLine(w);
    const meta = document.createElement("span");
    meta.className = "meta " + st.cls;
    meta.textContent = st.text;
    top.append(name, meta);
    const info = document.createElement("div");
    info.className = "muted";
    const what = w.mode === "page" ? t("modePage") : (w.mode === "contains" ? t("modeContainsShort", [w.target]) : t("modeSelectorShort", [w.target]));
    info.textContent = `${intervalLabel(w.intervalMin)} · ${what}` + (w.keyword ? ` · ${t("kwShort", [w.keyword])}` : "");
    if (!pro && i >= FREE_MAX_WATCHES) info.textContent += " · " + t("overFreeLimit");
    const actions = document.createElement("div");
    actions.className = "actions small";
    const btn = (label, fn, cls = "") => {
      const b = document.createElement("button");
      b.className = "btn " + cls;
      b.textContent = label;
      b.addEventListener("click", fn);
      actions.append(b);
      return b;
    };
    if (w.lastChange) btn(t("seeChanges"), () => openChanges(w.id), w.unseen ? "primary" : "");
    btn(t("checkNow"), async (e) => { await askSite(w.url).catch(() => false); e.target.disabled = true; e.target.textContent = t("checking"); await send({ type: "checkNow", id: w.id }); render(); });
    btn(w.enabled ? t("pause") : t("resume"), async () => { await updateState((s) => { const x = s.watches.find((y) => y.id === w.id); if (x) x.enabled = !x.enabled; }); render(); });
    btn(t("edit"), () => fillForm(w));
    const del = btn(t("delete"), async () => {
      if (!del.dataset.sure) { del.dataset.sure = "1"; del.textContent = t("confirmDelete"); return; }
      await removeWatch(w.id);
      render();
    }, "danger");
    row.append(top, info, actions);
    list.append(row);
  });
}

// Delete, and give back the site permission if no other watch uses that site.
async function removeWatch(id) {
  let pattern = null;
  await updateState((s) => {
    const w = s.watches.find((x) => x.id === id);
    s.watches = s.watches.filter((x) => x.id !== id);
    if (w) {
      const p = originPattern(w.url);
      if (!s.watches.some((x) => originPattern(x.url) === p)) pattern = p;
    }
  });
  if (pattern) await chrome.permissions.remove({ origins: [pattern] }).catch(() => {});
  await send({ type: "badge" });
}

// ---------- changes view ----------
function drawDiff(container, oldText, newText) {
  container.textContent = "";
  const rows = diffSummary(diffLines(oldText, newText));
  if (!rows.some((r) => r.type === "add" || r.type === "del")) { container.textContent = t("noDiff"); return; }
  for (const r of rows) {
    const d = document.createElement("div");
    d.className = "line " + r.type;
    d.textContent = (r.type === "add" ? "+ " : r.type === "del" ? "− " : "  ") + r.text;
    container.append(d);
  }
}

async function openChanges(id) {
  const state = await loadState();
  const w = state.watches.find((x) => x.id === id);
  if (!w) return;
  $("changes").hidden = false;
  $("chTitle").textContent = w.title;
  $("chMeta").textContent = t("changedAt", [w.lastChange ? new Date(w.lastChange).toLocaleString() : "—"]);
  $("chOpen").href = w.url;
  drawDiff($("chDiff"), w.prevText || "", w.lastText || "");
  const hist = (w.history || []);
  $("chHistoryWrap").hidden = !(pro && hist.length > 1);
  const ul = $("chHistory");
  ul.textContent = "";
  hist.slice(1).forEach((h, i) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.className = "btn small";
    b.textContent = t("compareWith", [new Date(h.t).toLocaleString()]);
    b.addEventListener("click", () => drawDiff($("chDiff"), h.text, hist[i].text));
    li.append(b);
    ul.append(li);
  });
  await updateState((s) => { const x = s.watches.find((y) => y.id === id); if (x) x.unseen = false; });
  await send({ type: "badge" });
  $("changes").scrollIntoView({ behavior: "smooth" });
  render();
}
$("chClose").addEventListener("click", () => { $("changes").hidden = true; history.replaceState(null, "", "options.html"); });

$("checkAll").addEventListener("click", async () => {
  $("checkAll").disabled = true;
  $("checkAll").textContent = t("checking");
  await send({ type: "checkNow" });
  $("checkAll").disabled = false;
  $("checkAll").textContent = t("checkAllNow");
  render();
});

$("sNotify").addEventListener("change", () => updateState((s) => { s.settings.notify = $("sNotify").checked; }));

// ---------- backup ----------
$("exportBtn").addEventListener("click", async () => {
  const state = await loadState();
  const data = {
    app: "honest-page-watch",
    version: 1,
    watches: state.watches.map(({ id, url, title, mode, target, ignoreNumbers, useCookies, keyword, keywordMode, intervalMin, enabled }) =>
      ({ id, url, title, mode, target, ignoreNumbers, useCookies, keyword, keywordMode, intervalMin, enabled })),
  };
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `honest-page-watch-${new Date().toISOString().slice(0, 10)}.json`;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});

$("importFile").addEventListener("change", async (e) => {
  const file = e.target.files && e.target.files[0];
  e.target.value = "";
  const r = $("backupResult");
  if (!file) return;
  if (file.size > 2 * 1024 * 1024) { result(r, t("importTooBig"), false); return; }
  let data;
  try { data = JSON.parse(await file.text()); } catch { result(r, t("importBad"), false); return; }
  if (!data || data.app !== "honest-page-watch" || !Array.isArray(data.watches)) { result(r, t("importBad"), false); return; }
  const added = await updateState((s) => {
    const max = pro ? PRO_MAX_WATCHES : FREE_MAX_WATCHES;
    let n = 0;
    for (const raw of data.watches) {
      if (s.watches.length >= max) break;
      let w;
      try { w = cleanWatch({ ...raw, id: undefined }, pro); } catch { continue; }
      if (s.watches.some((x) => x.url === w.url && x.mode === w.mode && x.target === w.target)) continue;
      // Imported watches wait until you allow each site (press "Check now" or "Edit").
      s.watches.push({ ...w, createdAt: Date.now() });
      n++;
    }
    return n;
  });
  result(r, t("importDone", [String(added)]), true);
  render();
});

// ---------- Pro ----------
$("proActivate").addEventListener("click", async () => {
  const key = normalizeKey($("proKey").value);
  const r = $("proResult");
  if (!(await keyIsValid(key))) { result(r, t("proBadKey"), false); return; }
  const state = await loadState();
  state.proKey = key;
  await saveState(state);
  result(r, t("proDone"), true);
  await render();
  fillIntervals(Number($("fInterval").value));
});

// ---------- start ----------
function readHash() {
  const h = new URLSearchParams(location.hash.slice(1));
  if (h.get("add")) {
    resetForm();
    $("fUrl").value = h.get("add");
    $("fTitle").value = (h.get("title") || "").slice(0, 120);
    $("fUrl").focus();
  }
  if (h.get("w")) openChanges(h.get("w"));
  if (location.hash === "#pro") $("pro").scrollIntoView();
}

(async () => {
  await render();
  resetForm();
  readHash();
})();
window.addEventListener("hashchange", readHash);
chrome.storage.onChanged.addListener(() => render());
