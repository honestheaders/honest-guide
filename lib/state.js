// Everything is kept in chrome.storage.local on this computer.
const KEY = "hpw";

export function emptyState() {
  return { version: 1, watches: [], proKey: "", settings: { notify: true } };
}

export async function loadState() {
  const got = await chrome.storage.local.get(KEY);
  const s = got[KEY];
  if (!s || typeof s !== "object" || !Array.isArray(s.watches)) return emptyState();
  s.settings = { notify: true, ...(s.settings || {}) };
  return s;
}

export async function saveState(state) {
  await chrome.storage.local.set({ [KEY]: state });
}

// Read-modify-write in one place so two checks do not overwrite each other.
let chain = Promise.resolve();
export function updateState(fn) {
  const run = chain.then(async () => {
    const s = await loadState();
    const r = await fn(s);
    await saveState(s);
    return r;
  });
  chain = run.catch(() => {});
  return run;
}
