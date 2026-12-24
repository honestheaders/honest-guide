// The ONLY place this extension talks to the network: it downloads the pages YOU added,
// from the sites YOU allowed. No other server, no analytics, no remote code.
import { detectCharset } from "./core.js";

export async function downloadPage(url, { useCookies = false, timeoutMs = 30000 } = {}) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, {
      method: "GET",
      credentials: useCookies ? "include" : "omit",
      cache: "no-store",
      redirect: "follow",
      signal: ctrl.signal,
    });
    if (!res.ok) throw Object.assign(new Error("errHttp"), { detail: String(res.status) });
    const buf = await res.arrayBuffer();
    if (buf.byteLength > 8 * 1024 * 1024) throw new Error("errTooBig");
    const head = new TextDecoder("latin1").decode(new Uint8Array(buf.slice(0, 4096)));
    let charset = detectCharset(res.headers.get("content-type"), head);
    let html;
    try {
      html = new TextDecoder(charset).decode(buf);
    } catch {
      charset = "utf-8";
      html = new TextDecoder("utf-8").decode(buf);
    }
    return { html, finalUrl: res.url || url, charset };
  } catch (e) {
    if (e.name === "AbortError") throw new Error("errTimeout");
    if (e.message && e.message.startsWith("err")) throw e;
    throw Object.assign(new Error("errNetwork"), { detail: String(e.message || e).slice(0, 120) });
  } finally {
    clearTimeout(timer);
  }
}
