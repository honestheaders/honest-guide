---
title: Send an Authorization header on every API test request: curl, fetch and a browser header profile
description: How to set Authorization once for API testing, which scheme to use, why a bearer token should stay out of URLs and logs, and how to read a 401 response.
updated: 2026-12-23
---

Put the credential in the `Authorization` request header, for a bearer token as `Authorization: Bearer YOUR_TOKEN`, and set it once in the tool you test with instead of pasting it into each request. Scope it to the API host you are testing, keep it on HTTPS, and keep it out of URLs and logs. The details below follow MDN and RFC 6750.

```http
GET /resource HTTP/1.1
Host: api.example.com
Authorization: Bearer YOUR_TOKEN
```

## Which scheme does the API expect?

MDN gives the general form as `Authorization: <auth-scheme> <authorization-parameters>`, and lists `Basic`, `Digest`, `Negotiate` and `AWS4-HMAC-SHA256` among the common schemes, noting that scheme names are case-insensitive.

For `Basic`, MDN explains that the username and password are joined with a colon and then base64-encoded. Its warning is worth repeating: base64 "can easily be reversed", so `Basic` "offers no cryptographic security", and HTTPS matters even more than usual.

`Bearer` comes from RFC 6750, the OAuth 2.0 bearer token specification. Its syntax is the word `Bearer`, a space, and the token. The RFC defines a bearer token as one that "any party in possession of the token" can use, without proving possession of any key. That single property explains every rule further down: whoever holds the string holds the access.

If you are not sure which scheme the server wants, let it tell you. MDN's `401 Unauthorized` page says the response comes with a `WWW-Authenticate` header that names the scheme the server expects. Its example response contains `WWW-Authenticate: Bearer`.

## Option 1: curl

For one request, add the header with `-H`:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.example.com/resource
```

For repeated tests, keep the token in an environment variable for your shell session, so you are not typing it into every command:

```bash
export API_TOKEN="YOUR_TOKEN"
curl -H "Authorization: Bearer $API_TOKEN" https://api.example.com/resource
```

Do not commit that variable to a script, and do not paste a real token into a shared document, a screenshot or a bug report. A leaked test token keeps working until it expires or is revoked.

## Option 2: fetch in the browser or in code

In JavaScript, the header goes in the `headers` option:

```js
const response = await fetch("https://api.example.com/resource", {
  headers: { Authorization: `Bearer ${token}` },
});
```

If the page calls an API on a different origin, CORS applies. MDN's `Access-Control-Allow-Headers` page says the `Authorization` header "doesn't accept wildcard and always needs to be listed explicitly". So a request that works in curl can still fail in the browser when the API server has not listed `Authorization` for your origin. That is a server setting, not a sign that your token is wrong. [CORS response headers that matter](/honest-guide/en/cors-response-headers-that-matter/) covers the rest of the preflight.

## Option 3: a header profile in the browser

When you click through a web app that calls your API, you cannot edit each request by hand. A header extension can add `Authorization` to the requests that match a URL pattern, and you switch it off when you are done.

Two details matter here:

- **Scope it.** In Honest Headers, an active profile with no URL filter applies its headers to every request, on every site. Because a bearer token works for whoever receives it, add a URL filter for your API host before you paste a real token.
- **Use `set`, not `append`.** Chrome's declarativeNetRequest only allows `append` on a short list of request headers, and `authorization` is not on it. [Why append fails on some request headers](/honest-guide/en/move-modheader-rules-append-not-supported/) has the list.

Check the result in DevTools: open the **Network** panel, click a request to your API and read **Request Headers**.

{{product:headers}}

## What not to do

- **Do not put the token in the URL.** RFC 6750 allows three ways to send a bearer token and says clients "MUST NOT use more than one method" per request. The query parameter method "SHOULD NOT be used unless it is impossible" to use the others, because of "the high likelihood that the URL containing the access token will be logged". The header method is the one that resource servers "MUST support".
- **Do not send it over plain HTTP.** RFC 6750 section 5.3 says clients "MUST always use TLS" (that is, https) or equivalent transport security when they make requests with bearer tokens.
- **Do not log it.** If your test tooling prints request headers, redact the `Authorization` value before the output is shared. A log line holding the token is as good as the token.

## Reading a 401

1. Read the `WWW-Authenticate` header in the `401` response to confirm the scheme the server expects.
2. Check the exact value: the scheme word, a space, then the token. Common mistakes are quotes around the token, or `Bearer` pasted twice.
3. Check that the token is current. An expired or revoked token fails just like a missing one, and no header format fixes that.
4. If curl works but the browser does not, look at CORS and whether the server lists `Authorization` in `Access-Control-Allow-Headers`.

## Who this is not for

If your API uses cookies for sessions instead of an `Authorization` header, this page is the wrong starting point. If you need a header on requests made by a server or a scheduled script, set it in that code, not in a browser extension. And if you are handling production credentials, a browser profile is a poor place to keep them; use a short-lived test token.

## Sources (checked 2026-12-23)

- MDN, Authorization header: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Authorization>
- MDN, 401 Unauthorized: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/401>
- MDN, Access-Control-Allow-Headers: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Headers>
- RFC 6750, The OAuth 2.0 Authorization Framework: Bearer Token Usage: <https://www.rfc-editor.org/rfc/rfc6750.html>
- Chrome for Developers, declarativeNetRequest: <https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest>
- Honest Headers source (URL filter behavior): <https://github.com/honestheaders/honest-headers>
