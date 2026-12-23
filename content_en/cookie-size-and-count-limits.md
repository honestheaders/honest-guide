---
title: Cookie size and count limits: what the 4 KB rule means, and why a cookie silently disappears
description: RFC 6265 asks browsers to support at least 4096 bytes per cookie and 50 cookies per domain. Why those are minimums, what counts toward the bytes, and what to store instead.
updated: 2026-12-23
---

Plan on about 4 KB per cookie, counting the name, value and attributes together, and keep the number of cookies per domain low. RFC 6265 asks browsers to support at least 4096 bytes per cookie, 50 cookies per domain and 3000 cookies in total. MDN describes real browsers as allowing a number per domain that "varies by browser, generally in the hundreds", and a size per cookie that is "usually 4KB".

Those two statements sound alike but mean different things, and the difference matters when a cookie goes missing without any error.

## The RFC numbers are minimums

Section 6.1 of RFC 6265 is titled "Limits". It says general-use user agents should provide at least these capabilities:

| Limit | RFC 6265 minimum |
|---|---|
| Size of one cookie | 4096 bytes |
| Cookies per domain | 50 |
| Cookies in total | 3000 |

Read the wording closely. The RFC does not say a cookie may be at most 4096 bytes. It says a browser should handle cookies of at least that size. A browser can accept more, or set its own ceiling near that figure, which is why MDN gives "usually 4KB" as the practical size.

The safe conclusion is the plain one: keep each cookie well under 4 KB, and treat anything above that as something that may work in one browser and fail in another. A 6 KB cookie that works in your own browser proves nothing about the others.

## What counts toward the 4096 bytes

The RFC measures the 4096 bytes as "the sum of the length of the cookie's name, value, and attributes". So the budget is not only your value. A long name, a long `Path`, an `Expires` date and the attribute names themselves all count. If the value is a long token or an encoded blob, measure the whole `Set-Cookie` line, not just the part after the equals sign.

Encoding adds up too. Every layer of encoding makes the stored string longer than the data it stands for, and the limit counts bytes, not meaning.

In Chrome DevTools, the **Application** panel's cookie table has a **Size** column. Chrome's documentation describes it as "The cookie's size, in bytes." and says it updates automatically. [How to view and edit cookies in Chrome](/honest-guide/en/edit-cookies-in-chrome/) shows where to find it.

## How many cookies per domain

The RFC floor is 50 per domain. MDN says the real maximum varies by browser and is generally in the hundreds. So the honest answer to "how many cookies can one domain set?" is: a browser that follows the RFC should support at least 50, current browsers probably allow more, and there is no exact number to design against.

There is a second reason to stay well below any limit. Section 5.3 of the RFC says the browser "MAY" remove excess cookies when its store passes an upper bound, and it gives an order: expired cookies go first, then cookies from domains that have more than a set number of cookies, then any cookie. Within the same group, the one used least recently goes first. Nothing reports an error when this happens. What you see is a user who is suddenly logged out, or a setting that resets.

## The cost on every request

MDN explains that on each new request, the browser usually sends the stored cookies for that domain back to the server in a `Cookie` header, and that because cookies are sent with every request, they "can worsen performance", especially when a site sets a lot of them. RFC 6265 gives the same advice to servers: use "as few and as small cookies as possible".

The arithmetic is quick. The `Cookie` header carries each cookie's name and value, not its attributes, as MDN's example `Cookie: yummy_cookie=chocolate; tasty_cookie=strawberry` shows. Even so, ten cookies with 2 KB of name and value each add about 20 KB to every matching request, including requests for images, scripts and API calls. Your own server and any proxy in front of it also have a limit on header size, set in their configuration. Check that documentation instead of assuming the browser limit is the only one.

## What to store instead

A cookie is a good place for a small identifier and a poor place for data. The common pattern is an opaque session ID in the cookie, with the session data kept on the server, where the size is your decision. MDN notes that cookies were once used for general client-side storage, and that modern storage APIs such as `localStorage`, `sessionStorage` and IndexedDB are now recommended. Those are not sent to the server with each request.

If the server really needs to read some client data on every request, keep it small, keep the count low, and decide ahead of time what your app does when the cookie is missing.

## When a cookie will not stick

1. Measure the full `Set-Cookie` line, name and attributes included.
2. Count the cookies already stored for the domain.
3. Check the size of the `Cookie` header the browser actually sends, in the **Network** panel.
4. Check the cookie's other attributes. Size is not the only reason a cookie is refused: for example, MDN says an insecure `http:` site cannot set a cookie with `Secure`. See [HttpOnly and Secure cookie attributes](/honest-guide/en/httponly-secure-cookie-attributes/).

{{product:cookies}}

## Who this is not for

If your site sets one or two short cookies, such as a session ID and a language choice, you are nowhere near these limits and can skip this page. If you need exact per-browser maximums, this page does not list them: the sources here give the RFC minimums and MDN's general range, not a table for each browser.

## Sources (checked 2026-12-23)

- RFC 6265, HTTP State Management Mechanism (sections 5.3 and 6.1): <https://www.rfc-editor.org/rfc/rfc6265.html>
- MDN, Using HTTP cookies: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies>
- Chrome for Developers, View, add, edit, and delete cookies: <https://developer.chrome.com/docs/devtools/application/cookies>
