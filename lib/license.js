// Pro license check. Works offline: the key you type is hashed on this device and compared
// with the list below. Nothing is sent anywhere.
const PRO_HASHES = [
  "5b2178e9b911d4b4c233845b61df5aa751d56b3ef1a5f4479f1b9a8eedd666d2"
];

export function normalizeKey(key) {
  return String(key || "").toUpperCase().replace(/[\s　]/g, "").replace(/[ー－–—]/g, "-");
}

export async function sha256Hex(text) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

export async function keyIsValid(key) {
  const k = normalizeKey(key);
  return !!k && PRO_HASHES.includes(await sha256Hex(k));
}

export async function isPro(state) {
  return keyIsValid(state && state.proKey);
}

// Where people can buy a key (the Honest Tools shop on Gumroad).
export const BUY_URL = "https://honesttools.gumroad.com/";
