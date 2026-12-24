// Small helpers shared by the popup and the options page.
export const t = (key, subs) => chrome.i18n.getMessage(key, subs) || key;

export function applyI18n(root = document) {
  root.querySelectorAll("[data-i18n]").forEach((el) => (el.textContent = t(el.dataset.i18n)));
  root.querySelectorAll("[data-i18n-placeholder]").forEach((el) => (el.placeholder = t(el.dataset.i18nPlaceholder)));
}

export function ago(ts) {
  if (!ts) return t("never");
  const min = Math.round((Date.now() - ts) / 60000);
  if (min < 1) return t("justNow");
  if (min < 60) return t("minutesAgo", [String(min)]);
  const h = Math.round(min / 60);
  if (h < 48) return t("hoursAgo", [String(h)]);
  return new Date(ts).toLocaleDateString();
}

export function statusLine(w) {
  if (!w.enabled) return { text: t("statusPaused"), cls: "" };
  if (w.status === "error") return { text: t(w.error || "errNetwork") + (w.errorDetail ? ` (${w.errorDetail})` : ""), cls: "err" };
  if (w.status === "notFound") return { text: t("statusNotFound"), cls: "warn" };
  if (w.status === "littleText") return { text: t("statusLittleText"), cls: "warn" };
  if (w.unseen) return { text: t("statusChanged", [ago(w.lastChange)]), cls: "" };
  if (!w.lastCheck) return { text: t("statusWaiting"), cls: "" };
  return { text: t("statusChecked", [ago(w.lastCheck)]), cls: "" };
}

export function send(msg) {
  return chrome.runtime.sendMessage({ to: "bg", ...msg });
}
