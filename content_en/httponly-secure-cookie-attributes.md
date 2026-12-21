---
title: HttpOnly and Secure cookie attributes: what each one blocks, and what it leaves open
description: HttpOnly hides a cookie from JavaScript and Secure keeps it on HTTPS. Here is what MDN says each one does, what neither one stops, and a header to start from.
updated: 2026-12-22
---

`HttpOnly` stops page JavaScript from reading a cookie. `Secure` sends a cookie only over HTTPS. Both are worth setting on a session cookie, but neither is a complete defense: an `HttpOnly` cookie is still sent with requests that JavaScript makes, and a `Secure` cookie can still be read by someone with access to the device. The details below follow MDN.

## HttpOnly: hidden from scripts, not from requests

MDN says `HttpOnly` "forbids JavaScript from accessing the cookie, for example, through the Document.cookie property." That is why it "mitigates attacks against cross-site scripting (XSS)": injected script cannot read the cookie value and copy it elsewhere.

The limit is in the next sentence of the same page: a cookie created with `HttpOnly` "will still be sent with JavaScript-initiated requests", for example when calling `XMLHttpRequest.send()` or `fetch()`. So `HttpOnly` protects the cookie's value. It does not stop script on your page from making a request that carries the cookie.

MDN's cookie guide gives the rule of thumb: set `HttpOnly` on all cookies that do not need access from JavaScript, and cookies that contain session identifiers should not have JavaScript access.

## Secure: HTTPS only, with two details

MDN describes `Secure` as sending the cookie "only when a request is made with the https: scheme (except on localhost)", which makes it "more resistant to manipulator in the middle (MITM) attacks".

- Insecure `http:` sites cannot set cookies with the `Secure` attribute.
- The HTTPS requirement is ignored when `Secure` is set by localhost, so local development still works.

MDN also warns: "Do not assume that Secure prevents all access to sensitive information in cookies". Cookies with it can still be read or modified with access to the client's hard disk, or from JavaScript if `HttpOnly` is not set. That is the reason to use the two attributes together.

## What each attribute covers

| Concern | HttpOnly | Secure |
|---|---|---|
| Script reading `document.cookie` | Blocked | Not covered |
| Cookie sent over plain `http:` | Not covered | Not sent |
| Script triggering a request that carries the cookie | Not blocked | Not covered |
| Someone with access to the device's disk | Not covered | Not covered |

For cross-site request forgery, MDN points to `SameSite`, which it says provides "some protection against certain cross-site attacks, including cross-site request forgery (CSRF) attacks". See [SameSite cookies: Strict, Lax and None](/honest-guide/en/samesite-cookie-attribute/) for those values.

## A header to start from

MDN's secure-configuration guide gives this example for a session cookie:

```http
Set-Cookie: __Host-BMOSESSIONID=YnVnemlsbGE=; Max-Age=2592000; Path=/; Secure; HttpOnly; SameSite=Strict
```

The `__Host-` prefix adds rules: the cookie must be set with `Secure` by an HTTPS page, must have no `Domain` attribute, and must have `Path=/`. MDN's guide says to use `__Host-` for cookies needed only on one specific domain, and `__Secure-` for the others. Its warning: on browsers that do not support prefixes, prefixed cookies are always accepted, so you cannot count on those extra rules everywhere.

## Check what your site sets

In Chrome DevTools, open **Application**, then **Cookies**, and look at the HttpOnly and Secure columns for each cookie. [How to view and edit cookies in Chrome](/honest-guide/en/edit-cookies-in-chrome/) shows where. Honest Cookies is a free extension for viewing and editing cookies; it installs with no site access and asks for one site at a time.

{{product:cookies}}

## Who this is not for

If a cookie must be read by your own front-end code (for example a theme or language choice), it cannot be `HttpOnly`, and that is a normal choice. If you are looking for a fix for XSS itself, cookie attributes limit the damage but do not remove the hole; this page does not cover output encoding or CSP. I did not open the OWASP Session Management Cheat Sheet for this article, so it is not a source here.

## Sources (checked 2026-12-22)

- MDN, Set-Cookie header: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie>
- MDN, Secure cookie configuration: <https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/Cookies>
