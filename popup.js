import { loadState } from "./lib/state.js";
import { isPro } from "./lib/license.js";
import { isWebUrl } from "./lib/core.js";
import { t, applyI18n, statusLine, send } from "./lib/ui.js";

const $ = (id) => document.getElementById(id);
applyI18n();

async function render() {
  const state = await loadState();
  const pro = await isPro(state);
  $("plan").textContent = pro ? "Pro" : t("planFree");
  $("plan").className = "plan" + (pro ? " pro" : "");
  const list = $("list");
  list.textContent = "";
  $("empty").hidden = state.watches.length > 0;
  for (const w of state.watches) {
    const li = document.createElement("li");
    if (w.unseen) li.className = "changed";
    const name = document.createElement("div");
    name.className = "name";
    name.textContent = w.title;
    const meta = document.createElement("div");
    const st = statusLine(w);
    meta.className = "meta " + st.cls;
    meta.textContent = st.text;
    li.append(name, meta);
    li.addEventListener("click", () => {
      chrome.tabs.create({ url: chrome.runtime.getURL("options.html#w=" + w.id) });
      window.close();
    });
    list.append(li);
  }
}

// The address of the current tab is available because you clicked the toolbar button (activeTab).
async function currentTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab;
}

$("watchTab").addEventListener("click", async () => {
  const tab = await currentTab();
  if (!tab || !isWebUrl(tab.url || "")) { $("tabNote").hidden = false; return; }
  const q = new URLSearchParams({ add: tab.url, title: tab.title || "" });
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html#" + q.toString()) });
  window.close();
});
$("checkAll").addEventListener("click", async () => {
  $("checkAll").disabled = true;
  $("checkAll").textContent = t("checking");
  await send({ type: "checkNow" });
  $("checkAll").disabled = false;
  $("checkAll").textContent = t("checkAllNow");
  render();
});
$("openOptions").addEventListener("click", () => { chrome.runtime.openOptionsPage(); window.close(); });
chrome.storage.onChanged.addListener(render);
render();
