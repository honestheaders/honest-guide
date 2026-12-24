# Honest Page Watch

Get notified when a web page changes. A small, private Chrome extension: no account, no cloud, one site permission at a time.

- Watch the whole page, **only the part that contains a word** (for example "Out of stock"), or a CSS selector
- Ignore changes in numbers (clocks, counters, today's date) to avoid false alerts
- See exactly what changed (added lines in green, removed lines struck through)
- Can read Japanese pages in Shift_JIS / EUC-JP
- Backup and restore your list as a file

### Pro (one-time purchase, optional)

- Up to 200 pages (free: 5)
- Checks as often as every 5 minutes (free: every hour or less often)
- Alert only when a word **appears** or **disappears** ("In stock", "Applications open")
- Keep the last 10 versions and compare any two

Pro is unlocked with a key you type in the options page. The key is checked on your own computer (SHA-256 compare in `lib/license.js`); nothing is sent anywhere. Keys are sold in the Honest Tools shop on [Gumroad](https://honesttools.gumroad.com/).

## What it does on the network

The only network code is in `lib/fetcher.js`. It downloads the pages **you added**, from sites **you allowed** one by one (Chrome asks you each time). There is no other server: no analytics, no telemetry, no ads, no remotely hosted code. Cookies are not sent unless you switch on "Send my login cookies" for that watch.

## How it works

| File | What it does |
|---|---|
| `background.js` | Every 5 minutes, checks the watches that are due and shows a notification when one changed |
| `lib/fetcher.js` | Downloads one page (the only network code) |
| `lib/extract.js` + `offscreen.*` | Turns the downloaded HTML into plain text, in a hidden page with no access to your tabs |
| `lib/core.js` | Text clean-up, change detection, line diff, limits |
| `lib/state.js` | Saving to `chrome.storage.local` on your computer |
| `popup.*` / `options.*` | The user interface |

It reads the page as the server sends it. Pages that build all their text with JavaScript after loading can't be read; the extension tells you when it finds almost no text.

## Permissions

- `storage` – to save your list and the last text of each page on your computer
- `alarms` – to check on a schedule
- `notifications` – to tell you when a page changed
- `offscreen` – a hidden page that turns HTML into text (Chrome's `DOMParser` is not available in the background worker)
- `activeTab` – so "Watch this page" in the popup can read the address of the tab you are on, only when you click it
- Optional host access (`https://*/*`, `http://*/*`) – **nothing is granted at install.** When you add a page, Chrome asks you to allow just that one site. Deleting the last watch for a site gives the permission back.

## Privacy

See [PRIVACY.md](PRIVACY.md).

## License

MIT
