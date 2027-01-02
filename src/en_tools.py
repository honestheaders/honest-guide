"""Free tools for the English section (/en/tools/...). They run only in the visitor's browser.
Every rule shown by a tool comes from the sources listed on its page (checked dates included)."""
import html

TOOLS = [
    ("clickjacking-checker", "Clickjacking checker (X-Frame-Options and frame-ancestors)",
     "Paste your page's response headers to see which sites can load it in a frame, what is ignored (ALLOW-FROM, meta tags, report-only) and the line to add. Runs in your browser."),
    ("coop-coep-checker", "COOP/COEP checker (cross-origin isolation)",
     "Paste your page's response headers to see whether it is cross-origin isolated (needed for SharedArrayBuffer), what may break, and which cross-origin files need a CORP header. Runs in your browser."),
    ("cache-control-checker", "Cache-Control checker for logged-in pages",
     "Paste the response headers of a logged-in page and see whether a CDN or proxy may store it and show it to other visitors. Runs in your browser."),
    ("referrer-policy-picker", "Referrer-Policy picker (what other sites see)",
     "Enter one of your page addresses and pick a Referrer-Policy to see exactly what your own site, other HTTPS sites and plain HTTP sites receive, or compare all eight policies."),
    ("permissions-policy-builder", "Permissions-Policy builder and checker",
     "Pick which browser features (camera, microphone, location, USB and more) your site may use and get a Permissions-Policy header for nginx, Apache and PHP, or check the header you already send."),
    ("robots-txt-tester", "robots.txt tester (allowed or blocked, and which rule)",
     "Paste a robots.txt, a crawler name and paths. See if each path is allowed or blocked and the exact rule that decided it, following RFC 9309 and Google's rules."),
    ("cors-error-checker", "CORS error checker (why the browser blocks it)",
     "Describe the request and paste the preflight and response headers. See which CORS rule fails, such as * with credentials or a header the preflight does not allow, and the header to add."),
    ("set-cookie-audit", "Set-Cookie audit (paste all your cookies)",
     "Paste the Set-Cookie lines your site sends. See which cookies lack Secure, HttpOnly or SameSite, and which a browser will reject because of prefix or SameSite rules."),
    ("hsts-preload-checker", "HSTS preload readiness checker",
     "Paste your Strict-Transport-Security header, or click a bookmark on your own site, to see what the HSTS preload list still needs: max-age, includeSubDomains, preload and the HTTPS checks."),
    ("security-txt-generator", "security.txt generator and checker (RFC 9116)",
     "Fill in a form to get a security.txt with the required Contact and Expires fields, or check your own site's file with one click. Runs only in your browser."),
    ("certificate-expiry-reminder", "Certificate expiry reminder (paste PEM, get a calendar alert)",
     "Paste your site's certificate to see its expiry date, days left and the names it covers, then download a calendar reminder for before it runs out. Runs only in your browser."),
    ("sri-hash-generator", "SRI hash generator (integrity for CDN scripts)",
     "Choose a script or stylesheet file and get its integrity=\"sha384-...\" value and the full tag with crossorigin. A bookmark lists which CDN files on your own page have no integrity. Nothing is uploaded."),
    ("csp-builder", "CSP builder (Report-Only first, then enforce)",
     "List where your scripts, styles and images come from, or click a bookmark on your own page to fill it in. Get a Report-Only header to test first, then the enforcing one, for nginx, Apache and PHP."),
    ("mixed-content-finder", "Mixed content finder (http:// on an HTTPS page)",
     "Click a bookmark on your own page, or paste its HTML. See every http:// address, which ones browsers block, and the https:// versions to copy."),
    ("php-version-checker", "PHP version checker (CVE-2026-109618/109619)",
     "Paste php -v or an X-Powered-By header. See if your PHP is at or above the 21 October 2026 fixed release for its branch, and which interim settings php.ini has."),
    ("security-headers-checker", "Security headers checker (paste your headers)",
     "Paste response headers from DevTools or curl. See which of the 7 recommended security headers are missing and which 5 old headers to remove."),
    ("set-cookie-builder", "Set-Cookie builder and checker",
     "Build a Set-Cookie header with Secure, HttpOnly, SameSite, Partitioned and prefixes, and see which combinations browsers reject."),
    ("cookie-converter", "Cookie JSON to cookies.txt converter (both ways)",
     "Paste a cookie editor's JSON export and get a Netscape cookies.txt for curl or wget, or turn a cookies.txt back into JSON. Runs only in your browser."),
    ("xpath-tester", "XPath tester (paste HTML, see what matches)",
     "Paste some HTML and an XPath expression. See the match count, the text of each match, and copy the results, one per line."),
]

TOOL_CSS = ('.tool textarea,.tool input[type=text],.tool input[type=number],.tool select{display:block;width:100%;font:15px ui-monospace,Menlo,Consolas,monospace;padding:10px;margin-top:4px;border:1px solid #bbb;border-radius:6px;background:#fff}'
            '.tool textarea{min-height:180px}.tool .row{display:flex;flex-wrap:wrap;gap:8px 16px}.tool .row label{display:flex;align-items:center;gap:6px;font-size:15px;color:#222}'
            '.btn{font:600 15px system-ui,sans-serif;background:#1f4e79;color:#fff;border:0;border-radius:8px;padding:10px 16px;cursor:pointer}.btn.ghost{background:#fff;color:#1f4e79;border:1px solid #1f4e79}'
            '.res{list-style:none;padding:0;margin:8px 0}.res li{background:#fff;border:1px solid #ddd;border-radius:8px;padding:8px 12px;margin:6px 0;font-size:15px}.res li b{display:block}'
            '.res .ok{border-left:5px solid #2e7d4f}.res .ng{border-left:5px solid #b3261e}.res .info{border-left:5px solid #b38600}.score{font-size:18px;font-weight:700;margin:12px 0 4px}'
            'main code{overflow-wrap:anywhere}.res li{overflow-wrap:anywhere}#out{font:15px ui-monospace,Menlo,Consolas,monospace;background:#f1f1ec;padding:12px;border-radius:8px;overflow-wrap:anywhere}')

CHECKER = r'''<h1>Security headers checker</h1>
<div class="answer"><p class="ah">HOW IT WORKS</p><p>Paste the response headers of one page. The checker looks for the 7 headers we recommend adding and the 5 we recommend removing, and says what to change. It runs only in your browser: nothing you paste is sent anywhere.</p></div>
<div class="tool"><label for="h">Response headers (from DevTools or <code>curl -sI https://your-site.example</code>)</label>
<textarea id="h" spellcheck="false" placeholder="HTTP/2 200&#10;content-type: text/html&#10;strict-transport-security: max-age=31536000"></textarea>
<div class="row"><button class="btn" id="go" type="button">Check headers</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">Check your own site in one click</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="javascript:(function(){fetch(location.href,{cache:'no-store'}).then(function(r){var t='Checked: '+location.origin+'\n';r.headers.forEach(function(v,k){t+=k+': '+v+'\n'});window.open('https://honestheaders.github.io/honest-guide/en/tools/security-headers-checker/#h='+encodeURIComponent(t))}).catch(function(e){alert('Could not read this page\'s headers: '+e)})})()">Check my headers</a></li>
<li>Open your own site and click the bookmark. It reads the headers your browser already received for that page and opens this checker with them, plus a copy-ready fix for nginx, Apache or PHP.</li></ol>
<p>The headers travel after the <code>#</code> in the address, which browsers do not send to any server. Nothing goes to Honest Tools. Cookies (<code>Set-Cookie</code>) are not readable this way and are not checked.</p>
<h2 id="where">Where to copy the headers from</h2>
<ul><li><b>Chrome DevTools:</b> Network panel, reload, click the first (document) request, then in <b>Response Headers</b> turn on <b>Raw</b> and copy.</li>
<li><b>Command line:</b> <code>curl -sI https://your-site.example</code> prints only the headers.</li></ul>
<p>What each header does, and example values: <a href="BASE/security-headers-checklist/">Security headers checklist: the 7 to add and the 5 to remove</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>This only looks at whether headers are present and at a few obvious values. It does not judge whether your Content-Security-Policy is strict enough, and it is not a security audit.</li>
<li>If you want a site scanned from the internet by URL, Mozilla's HTTP Observatory does that.</li></ul>
<h2 id="sources">Sources (checked 2026-10-12; server snippets checked 2026-10-22)</h2>
<ul><li>nginx, add_header (always, inheritance): <a href="https://nginx.org/en/docs/http/ngx_http_headers_module.html">https://nginx.org/en/docs/http/ngx_http_headers_module.html</a></li>
<li>nginx, server_tokens: <a href="https://nginx.org/en/docs/http/ngx_http_core_module.html#server_tokens">https://nginx.org/en/docs/http/ngx_http_core_module.html#server_tokens</a> and fastcgi_hide_header: <a href="https://nginx.org/en/docs/http/ngx_http_fastcgi_module.html#fastcgi_hide_header">https://nginx.org/en/docs/http/ngx_http_fastcgi_module.html#fastcgi_hide_header</a></li>
<li>Apache, mod_headers (Header set/unset, always): <a href="https://httpd.apache.org/docs/2.4/mod/mod_headers.html">https://httpd.apache.org/docs/2.4/mod/mod_headers.html</a></li>
<li>PHP manual, header_remove() and expose_php: <a href="https://www.php.net/manual/en/function.header-remove.php">https://www.php.net/manual/en/function.header-remove.php</a>, <a href="https://www.php.net/manual/en/ini.core.php">https://www.php.net/manual/en/ini.core.php</a></li>
<li>OWASP HTTP Headers Cheat Sheet: <a href="https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html">https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html</a></li>
<li>MDN, Strict-Transport-Security: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security</a></li>
<li>MDN, X-Content-Type-Options: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options</a></li></ul>
<script>
(function(){
var EX="HTTP/2 200\nserver: nginx/1.24.0\ncontent-type: text/html; charset=utf-8\nx-powered-by: Express\nx-frame-options: SAMEORIGIN\nx-xss-protection: 1; mode=block\nstrict-transport-security: max-age=31536000; includeSubDomains\nreferrer-policy: strict-origin-when-cross-origin";
function parse(t){var h={},L=t.split(/\r?\n/).map(function(s){return s.trim()}).filter(Boolean);
for(var i=0;i<L.length;i++){var m=L[i].match(/^([A-Za-z0-9-]+)\s*:\s*(.*)$/);
if(m){h[m[1].toLowerCase()]=m[2];continue}
if(/^[a-z0-9-]+$/i.test(L[i])&&i+1<L.length&&!/^[A-Za-z0-9-]+\s*:/.test(L[i+1])){h[L[i].toLowerCase()]=L[i+1];i++}}
return h}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function li(c,t,d){return '<li class="'+c+'"><b>'+t+'</b>'+d+'</li>'}
var VAL={"strict-transport-security":"max-age=31536000; includeSubDomains","content-security-policy":"frame-ancestors 'self'; object-src 'none'; base-uri 'self'","x-frame-options":"SAMEORIGIN","x-content-type-options":"nosniff","referrer-policy":"strict-origin-when-cross-origin","permissions-policy":"geolocation=(), camera=(), microphone=()","cross-origin-opener-policy":"same-origin"};
var NAME={"strict-transport-security":"Strict-Transport-Security","content-security-policy":"Content-Security-Policy","x-frame-options":"X-Frame-Options","x-content-type-options":"X-Content-Type-Options","referrer-policy":"Referrer-Policy","permissions-policy":"Permissions-Policy","cross-origin-opener-policy":"Cross-Origin-Opener-Policy","x-powered-by":"X-Powered-By","x-xss-protection":"X-XSS-Protection","public-key-pins":"Public-Key-Pins","expect-ct":"Expect-CT","server":"Server"};
function fixes(miss,rmv,h){if(!miss.length&&!rmv.length)return "";
var ng=["# nginx: inside the server { } block. If a location { } has its own add_header,","# it does not inherit these, so repeat them there."],ap=["# Apache (mod_headers): server config, virtual host or .htaccess"],ph=["<?php","// PHP: before any output (only covers pages PHP sends)"];
miss.forEach(function(m){var v=VAL[m];ng.push("add_header "+NAME[m]+' "'+v+'" always;');ap.push("Header always set "+NAME[m]+' "'+v+'"');ph.push("header(\""+NAME[m]+": "+v.replace(/"/g,'\\"')+"\");")});
rmv.forEach(function(m){if(m==="server"){ng.push("server_tokens off;   # hides the nginx version");ap.push("# Server version: see ServerTokens in the Apache core docs");return}
if(m==="x-powered-by"){ng.push("fastcgi_hide_header X-Powered-By;   # when it comes from PHP-FPM");ap.push("Header unset X-Powered-By","Header always unset X-Powered-By");ph.push("// Best: expose_php = Off in php.ini","header_remove(\"X-Powered-By\");");return}
ng.push("# "+NAME[m]+": delete the line in your config that sets it");ap.push("Header unset "+NAME[m],"Header always unset "+NAME[m]);ph.push("header_remove(\""+NAME[m]+"\");")});
function blk(t,id,L){return '<h3>'+t+'</h3><pre id="'+id+'">'+esc(L.join("\n"))+'</pre><button class="btn ghost cpy" type="button" data-t="'+id+'">Copy</button>'}
return '<h2 id="fix">Copy-ready fix (pick your server)</h2><p class="note">Change one thing at a time, reload the server, and run this check again. HSTS only belongs on HTTPS; test CSP and COOP before you keep them.</p>'+blk("nginx","fx-ng",ng)+blk("Apache","fx-ap",ap)+(h["x-powered-by"]&&/php/i.test(h["x-powered-by"])||miss.length?blk("PHP","fx-ph",ph):"")}
document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".cpy");if(!b)return;navigator.clipboard.writeText(document.getElementById(b.getAttribute("data-t")).textContent).then(function(){b.textContent="Copied";setTimeout(function(){b.textContent="Copy"},1500)})});
function run(){var h=parse(document.getElementById("h").value),add=[],rem=[],n=0,k=0,miss=[],rmv=[];
if(!Object.keys(h).length){document.getElementById("r").innerHTML='<p class="score">No headers found. Paste lines like <code>name: value</code>.</p>';return}
function want(name,ok,fix,hint){var v=h[name];if(v===undefined){miss.push(name);add.push(li("ng","✕ "+name+" is missing",fix));return}
if(ok&&!ok(v)){add.push(li("info","△ "+name+": "+esc(v),hint));return}n++;add.push(li("ok","✓ "+name,esc(v)))}
want("strict-transport-security",function(v){return /max-age=\d+/i.test(v)},"Add it on HTTPS responses, e.g. <code>max-age=31536000; includeSubDomains</code>.","Needs a <code>max-age</code> value.");
want("content-security-policy",null,"Start with <code>frame-ancestors 'self'; object-src 'none'; base-uri 'self'</code> and test before tightening.");
want("x-frame-options",function(v){return /^(deny|sameorigin)$/i.test(v.trim())},"Add <code>DENY</code> or <code>SAMEORIGIN</code> (or use CSP <code>frame-ancestors</code>).","Use <code>DENY</code> or <code>SAMEORIGIN</code>.");
want("x-content-type-options",function(v){return v.trim().toLowerCase()==="nosniff"},"Add <code>nosniff</code>.","The only valid value is <code>nosniff</code>.");
want("referrer-policy",null,"Set it explicitly, e.g. <code>strict-origin-when-cross-origin</code>.");
want("permissions-policy",null,"Turn off features you never use, e.g. <code>geolocation=(), camera=(), microphone=()</code>.");
want("cross-origin-opener-policy",null,"Add <code>same-origin</code> (or <code>same-origin-allow-popups</code> if you use sign-in or payment popups).");
function drop(name,bad,fix){var v=h[name];if(v!==undefined&&bad(v)){k++;rmv.push(name);rem.push(li("ng","✕ Remove: "+name+": "+esc(v),fix))}}
drop("x-powered-by",function(){return true},"OWASP: remove all X-Powered-By headers. It tells visitors which framework you run."+(/php/i.test(h["x-powered-by"]||"")?' PHP: set <code>expose_php = Off</code>, and <a href="BASE/tools/php-version-checker/">check this PHP version against the October 2026 fixes</a>.':''));
drop("server",function(v){return /\d/.test(v)},"Hide the version number (nginx: <code>server_tokens off;</code>).");
drop("x-xss-protection",function(v){return v.trim()!=="0"},"OWASP: do not set it, or turn it off with <code>0</code>. Use CSP instead.");
drop("public-key-pins",function(){return true},"OWASP: do not use.");
drop("expect-ct",function(){return true},"OWASP: do not use it.");
document.getElementById("r").innerHTML='<p class="score">'+n+' of 7 recommended headers look right. '+(k?k+' header'+(k>1?'s':'')+' to remove.':'Nothing to remove.')+'</p>'+
(rem.length?'<h2>Remove first (usually one-line changes)</h2><ul class="res">'+rem.join("")+'</ul>':'')+'<h2>The 7 to add</h2><ul class="res">'+add.join("")+'</ul>'+
'<p class="note">Add CSP, COOP and HSTS one at a time and test: they can break parts of a site.</p>'+fixes(miss,rmv,h)}
document.getElementById("go").onclick=run;
document.getElementById("ex").onclick=function(){document.getElementById("h").value=EX;run()};
if(location.hash.indexOf("#h=")===0){try{document.getElementById("h").value=decodeURIComponent(location.hash.slice(3))}catch(e){}history.replaceState(null,"",location.pathname);run()}
})();
</script>'''

COOKIE = r'''<h1>Set-Cookie builder and checker</h1>
<div class="answer"><p class="ah">HOW IT WORKS</p><p>Fill in the cookie and pick its attributes. You get the <code>Set-Cookie</code> line to copy, and a warning for each combination that browsers reject or that is easy to get wrong. It runs only in your browser.</p></div>
<div class="tool">
<div><label for="cn">Name</label><input type="text" id="cn" value="session" spellcheck="false"></div>
<div><label for="cv">Value</label><input type="text" id="cv" value="abc123" spellcheck="false"></div>
<div><label for="cp">Path</label><input type="text" id="cp" value="/" spellcheck="false"></div>
<div><label for="cd">Domain (leave empty for this host only)</label><input type="text" id="cd" value="" spellcheck="false" placeholder="example.com"></div>
<div><label for="cm">Max-Age in seconds (leave empty for a session cookie)</label><input type="number" id="cm" value="" min="0" placeholder="86400 = 1 day"></div>
<div><label for="cs">SameSite</label><select id="cs"><option value="">(not set)</option><option>Strict</option><option selected>Lax</option><option>None</option></select></div>
<div class="row"><label><input type="checkbox" id="sec" checked> Secure</label><label><input type="checkbox" id="ho" checked> HttpOnly</label><label><input type="checkbox" id="pt"> Partitioned</label></div>
</div>
<p class="score">Your header</p><div id="out"></div><p><button class="btn ghost" id="copy" type="button">Copy</button></p>
<ul class="res" id="warn" aria-live="polite"></ul>
<h2 id="rules">The rules this checks</h2>
<ul><li><code>SameSite=None</code> needs <code>Secure</code>. MDN: "The <code>Secure</code> attribute must also be set when using this value."</li>
<li><code>Partitioned</code> needs <code>Secure</code>.</li>
<li>A name starting with <code>__Secure-</code> needs <code>Secure</code>. A name starting with <code>__Host-</code> needs <code>Secure</code>, <code>Path=/</code> and no <code>Domain</code>.</li>
<li>Without <code>SameSite</code>, Chrome treats the cookie as <code>Lax</code>.</li>
<li>If both <code>Expires</code> and <code>Max-Age</code> are set, <code>Max-Age</code> wins, so this tool only uses <code>Max-Age</code>.</li></ul>
<p>More on the three SameSite values: <a href="BASE/samesite-cookie-attribute/">SameSite cookies explained</a>. To see and edit the cookies a site has already set: <a href="BASE/edit-cookies-in-chrome/">How to view and edit cookies in Chrome</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>This builds one header line. It does not check what your server or framework actually sends; look at the real response in DevTools for that.</li>
<li>It does not encode special characters in the value for you. Keep values to letters, numbers and <code>-_.</code>, or encode them in your code.</li></ul>
<h2 id="sources">Sources (checked 2026-10-12)</h2>
<ul><li>MDN, Set-Cookie: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie</a></li>
<li>web.dev, SameSite cookies explained: <a href="https://web.dev/articles/samesite-cookies-explained">https://web.dev/articles/samesite-cookies-explained</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function li(c,t){return '<li class="'+c+'">'+t+'</li>'}
function run(){var n=$("cn").value.trim(),v=$("cv").value.trim(),p=$("cp").value.trim(),d=$("cd").value.trim(),m=$("cm").value.trim(),s=$("cs").value,sec=$("sec").checked,ho=$("ho").checked,pt=$("pt").checked,w=[];
var a=[n+"="+v];if(p)a.push("Path="+p);if(d)a.push("Domain="+d);if(m!=="")a.push("Max-Age="+m);if(sec)a.push("Secure");if(ho)a.push("HttpOnly");if(s)a.push("SameSite="+s);if(pt)a.push("Partitioned");
var line="Set-Cookie: "+a.join("; ");$("out").textContent=line;
if(!n)w.push(li("ng","✕ The cookie needs a name."));
if(/[\s;,\\"]/.test(v))w.push(li("ng","✕ The value contains a space, comma, semicolon, quote or backslash. Encode it first."));
if(s==="None"&&!sec)w.push(li("ng","✕ SameSite=None without Secure: browsers reject this cookie. Turn on Secure."));
if(pt&&!sec)w.push(li("ng","✕ Partitioned without Secure: turn on Secure."));
if(/^__Secure-/.test(n)&&!sec)w.push(li("ng","✕ A __Secure- name needs Secure."));
if(/^__Host-/.test(n)){if(!sec)w.push(li("ng","✕ A __Host- name needs Secure."));if(d)w.push(li("ng","✕ A __Host- name must not have a Domain."));if(p!=="/")w.push(li("ng","✕ A __Host- name needs Path=/."))}
if(!s)w.push(li("info","△ No SameSite: Chrome treats the cookie as Lax. Set the value you mean."));
if(!ho)w.push(li("info","△ No HttpOnly: page JavaScript can read this cookie through document.cookie. Turn it on unless your scripts need to read it."));
if(!sec&&s!=="None")w.push(li("info","△ No Secure: the cookie is also sent on plain http:// requests."));
if(d)w.push(li("info","△ With Domain set, the cookie is also sent to subdomains. Leave it empty to keep it to this host only."));
if(m==="")w.push(li("info","△ No Max-Age: this is a session cookie."));
if(m!==""&&Number(m)<=0)w.push(li("info","△ Max-Age of 0 or less expires the cookie immediately (this is how you delete one)."));
if(!w.length)w.push(li("ok","✓ No problems found with these attributes."));
$("warn").innerHTML=w.join("")}
["cn","cv","cp","cd","cm","cs","sec","ho","pt"].forEach(function(i){$(i).addEventListener("input",run);$(i).addEventListener("change",run)});
$("copy").onclick=function(){navigator.clipboard.writeText($("out").textContent).then(function(){$("copy").textContent="Copied";setTimeout(function(){$("copy").textContent="Copy"},1500)})};
run()})();
</script>'''

XPATH = r'''<h1>XPath tester</h1>
<div class="answer"><p class="ah">HOW IT WORKS</p><p>Paste HTML (for example, copied with <b>Copy outerHTML</b> in Chrome DevTools) and type an XPath. You see how many nodes match and the text of each one. It runs only in your browser: the HTML is parsed with <code>DOMParser</code>, which does not run its scripts, and nothing is sent anywhere.</p></div>
<div class="tool">
<label for="src">HTML</label><textarea id="src" spellcheck="false"></textarea>
<label for="xp">XPath</label><input type="text" id="xp" spellcheck="false" value="//li/a">
<div class="row"><button class="btn" id="go" type="button">Test</button><button class="btn ghost" id="ex" type="button">Try an example</button><button class="btn ghost" id="cp" type="button">Copy results</button></div>
</div>
<p class="score" id="cnt" aria-live="polite"></p><ul class="res" id="list"></ul>
<h2 id="examples">XPath you will use most</h2>
<ul><li><code>//li</code>: every <code>li</code> element in the page.</li>
<li><code>//ul[@id='news']/li</code>: the <code>li</code> children of the list whose id is <code>news</code>.</li>
<li><code>//a/@href</code>: the <code>href</code> value of every link (an attribute, not the element).</li>
<li><code>//table//tr[td]</code>: table rows that have data cells, which skips a header row made of <code>th</code>.</li>
<li><code>(//li)[1]</code>: the first <code>li</code> in the whole page. <code>//li[1]</code> is different: the first <code>li</code> inside each parent.</li>
<li><code>//h3[contains(., 'Price')]</code>: <code>h3</code> elements whose text contains "Price".</li>
<li><code>count(//li)</code>: a number instead of nodes.</li></ul>
<h2 id="in-chrome">Testing on a live page instead</h2>
<p>In Chrome DevTools, open the Console and type <code>$x("//li/a")</code>. Chrome's documentation says <code>$x(path)</code> "returns an array of DOM elements that match the given XPath expression". To pick an element and get every similar one as a table, our free extension Honest Scraper does that on the page itself.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>The HTML you paste is a snapshot. Content that a page adds later with JavaScript is only there if it was in the DOM when you copied it.</li>
<li>Browsers support XPath 1.0 through <code>document.evaluate</code>. XPath 2.0 and 3.1 functions such as <code>matches()</code> or <code>lower-case()</code> are not available here, and will not work in the browser either.</li></ul>
<h2 id="sources">Sources (checked 2026-10-14)</h2>
<ul><li>MDN, Document: evaluate() method: <a href="https://developer.mozilla.org/en-US/docs/Web/API/Document/evaluate">https://developer.mozilla.org/en-US/docs/Web/API/Document/evaluate</a></li>
<li>MDN, DOMParser: parseFromString() method: <a href="https://developer.mozilla.org/en-US/docs/Web/API/DOMParser/parseFromString">https://developer.mozilla.org/en-US/docs/Web/API/DOMParser/parseFromString</a></li>
<li>Chrome for Developers, Console Utilities API reference ($x): <a href="https://developer.chrome.com/docs/devtools/console/utilities">https://developer.chrome.com/docs/devtools/console/utilities</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
var EX='<ul id="news">\n  <li><a href="/post/1">First post</a> <span class="date">2026-10-01</span></li>\n  <li><a href="/post/2">Second post</a> <span class="date">2026-10-05</span></li>\n  <li><a href="/post/3">Third post</a> <span class="date">2026-10-09</span></li>\n</ul>';
var last=[];
function txt(n){if(n.nodeType===2)return n.value;return (n.textContent||"").replace(/\s+/g," ").trim()}
function label(n){if(n.nodeType===2)return "@"+n.name;if(n.nodeType===1)return "<"+n.localName+">";if(n.nodeType===3)return "text";return "node"}
function add(cls,head,body){var li=document.createElement("li");li.className=cls;var b=document.createElement("b");b.textContent=head;li.appendChild(b);if(body!==undefined){var s=document.createElement("span");s.textContent=body;li.appendChild(s)}$("list").appendChild(li)}
function run(){$("list").textContent="";last=[];
var doc=new DOMParser().parseFromString($("src").value,"text/html"),r;
try{r=doc.evaluate($("xp").value,doc,null,XPathResult.ANY_TYPE,null)}catch(e){$("cnt").textContent="This XPath has an error.";add("ng","✕ "+e.message);return}
if(r.resultType===XPathResult.NUMBER_TYPE){$("cnt").textContent="Number: "+r.numberValue;last=[String(r.numberValue)];return}
if(r.resultType===XPathResult.STRING_TYPE){$("cnt").textContent="Text result";add("ok",JSON.stringify(r.stringValue));last=[r.stringValue];return}
if(r.resultType===XPathResult.BOOLEAN_TYPE){$("cnt").textContent="True/false: "+r.booleanValue;last=[String(r.booleanValue)];return}
var nodes=[],n;while((n=r.iterateNext()))nodes.push(n);
$("cnt").textContent=nodes.length+(nodes.length===1?" match":" matches");
if(!nodes.length){add("info","△ Nothing matched. Check the spelling of element names and attribute values; HTML element names are lower case here.");return}
nodes.slice(0,500).forEach(function(x,i){var t=txt(x);last.push(t);add("ok",(i+1)+". "+label(x),t||"(empty)")});
if(nodes.length>500)add("info","△ Showing the first 500.")}
$("go").onclick=run;
$("xp").addEventListener("keydown",function(e){if(e.key==="Enter")run()});
$("ex").onclick=function(){$("src").value=EX;$("xp").value="//ul[@id='news']/li/a/@href";run()};
$("cp").onclick=function(){navigator.clipboard.writeText(last.join("\n")).then(function(){$("cp").textContent="Copied";setTimeout(function(){$("cp").textContent="Copy results"},1500)})};
})();
</script>'''

CONVERTER = r'''<h1>Cookie JSON to cookies.txt converter</h1>
<div class="answer"><p class="ah">HOW IT WORKS</p><p>Paste a JSON list of cookies (the property names Chrome's <code>chrome.cookies</code> API uses, which many cookie editors export) to get a cookies.txt file with the seven TAB-separated fields curl expects. Or paste a cookies.txt to get JSON back. It runs only in your browser: nothing you paste is sent anywhere.</p></div>
<div class="tool">
<div class="row"><label><input type="radio" name="dir" id="d1" checked> JSON to cookies.txt</label><label><input type="radio" name="dir" id="d2"> cookies.txt to JSON</label></div>
<label for="in">Input</label><textarea id="in" spellcheck="false"></textarea>
<div class="row"><button class="btn" id="go" type="button">Convert</button><button class="btn ghost" id="ex" type="button">Try an example</button><button class="btn ghost" id="cp" type="button">Copy result</button><button class="btn ghost" id="dl" type="button">Save as file</button></div>
</div>
<ul class="res" id="msg" aria-live="polite"></ul>
<label for="out">Result</label><textarea id="out" spellcheck="false" readonly></textarea>
<h2 id="mapping">The mapping it uses</h2>
<table><tr><th>cookies.txt field</th><th>JSON property</th></tr>
<tr><td>Domain (with <code>#HttpOnly_</code> in front when HttpOnly)</td><td><code>domain</code>, <code>httpOnly</code></td></tr>
<tr><td>Include subdomains (TRUE/FALSE)</td><td>the opposite of <code>hostOnly</code> (our reading)</td></tr>
<tr><td>Path</td><td><code>path</code></td></tr>
<tr><td>HTTPS only (TRUE/FALSE)</td><td><code>secure</code></td></tr>
<tr><td>Expiry (seconds since 1970, or 0)</td><td><code>expirationDate</code>; 0 when it is missing (session cookie)</td></tr>
<tr><td>Name, value</td><td><code>name</code>, <code>value</code></td></tr></table>
<p>The reasons, and a Python version of the same converter: <a href="BASE/cookie-editor-json-to-cookies-txt-for-curl/">Cookie editor export to cookies.txt: the 7 fields curl expects</a>. Try the result with <code>curl -v -b cookies.txt https://your-test-site.example/</code>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>cookies.txt has no place for <code>SameSite</code> or partition keys, so converting to cookies.txt drops them, and converting back cannot restore them.</li>
<li>If your export uses other property names, the converter tells you which are missing instead of guessing.</li>
<li>The files hold live session values. Keep them out of Git and bug reports, and delete them after testing. Only use cookies for sites you are allowed to test.</li></ul>
<h2 id="sources">Sources (checked 2026-10-22)</h2>
<ul><li>curl, HTTP cookies (file structure and the seven fields): <a href="https://curl.se/docs/http-cookies.html">https://curl.se/docs/http-cookies.html</a></li>
<li>Chrome for Developers, chrome.cookies (cookie properties): <a href="https://developer.chrome.com/docs/extensions/reference/api/cookies">https://developer.chrome.com/docs/extensions/reference/api/cookies</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
var EXJ='[\n  {"domain": ".example.com", "hostOnly": false, "path": "/", "secure": true, "httpOnly": true, "expirationDate": 1798761600, "name": "session", "value": "abc123", "sameSite": "lax"},\n  {"domain": "app.example.com", "hostOnly": true, "path": "/", "secure": true, "httpOnly": false, "session": true, "name": "theme", "value": "dark"}\n]';
function li(c,t){var e=document.createElement("li");e.className=c;e.textContent=t;$("msg").appendChild(e)}
function toTxt(text){var a;try{a=JSON.parse(text)}catch(e){li("ng","✕ This is not valid JSON: "+e.message);return ""}
if(!Array.isArray(a)){if(a&&Array.isArray(a.cookies))a=a.cookies;else{li("ng","✕ Expected a JSON list of cookies ([ ... ]).");return ""}}
var out=["# Netscape HTTP Cookie File"],skip=0,drop=0;
a.forEach(function(c,i){var miss=["domain","name","path"].filter(function(k){return typeof(c&&c[k])!=="string"});
if(miss.length||c.value===undefined){skip++;li("ng","✕ Cookie "+(i+1)+" skipped: missing "+(miss.concat(c&&c.value!==undefined?[]:["value"]).join(", ")));return}
if(/[\t\r\n]/.test(c.name+c.value+c.domain+c.path)){skip++;li("ng","✕ Cookie "+(i+1)+" skipped: a field contains a TAB or line break.");return}
if(c.sameSite||c.partitionKey)drop++;
var d=(c.httpOnly?"#HttpOnly_":"")+c.domain,sub=c.hostOnly?"FALSE":"TRUE",sec=c.secure?"TRUE":"FALSE",exp=(typeof c.expirationDate==="number"&&!c.session)?String(Math.floor(c.expirationDate)):"0";
out.push([d,sub,c.path,sec,exp,c.name,String(c.value)].join("\t"))});
li(skip?"info":"ok",(skip?"△ ":"✓ ")+(out.length-1)+" cookie"+(out.length===2?"":"s")+" converted"+(skip?", "+skip+" skipped.":"."));
if(drop)li("info","△ SameSite and partition keys have no place in cookies.txt and were left out.");
return out.join("\n")+"\n"}
function toJson(text){var out=[],bad=0;
text.split(/\r?\n/).forEach(function(line,i){if(!line.trim())return;var ho=false;
if(line.indexOf("#HttpOnly_")===0){ho=true;line=line.slice(10)}else if(line.charAt(0)==="#")return;
var f=line.split("\t");if(f.length!==7){bad++;li("ng","✕ Line "+(i+1)+" skipped: it has "+f.length+" TAB-separated fields, not 7.");return}
var c={domain:f[0],hostOnly:f[1]!=="TRUE",path:f[2],secure:f[3]==="TRUE",httpOnly:ho,name:f[5],value:f[6]};
var e=Number(f[4]);if(e>0)c.expirationDate=e;else c.session=true;out.push(c)});
li(bad?"info":"ok",(bad?"△ ":"✓ ")+out.length+" cookie"+(out.length===1?"":"s")+" read"+(bad?", "+bad+(bad===1?" line":" lines")+" skipped.":"."));
return JSON.stringify(out,null,2)}
function run(){$("msg").textContent="";var t=$("in").value;if(!t.trim()){li("info","△ Paste something first.");$("out").value="";return}
$("out").value=$("d1").checked?toTxt(t):toJson(t)}
$("go").onclick=run;
$("ex").onclick=function(){$("d1").checked=true;$("in").value=EXJ;run()};
$("cp").onclick=function(){navigator.clipboard.writeText($("out").value).then(function(){$("cp").textContent="Copied";setTimeout(function(){$("cp").textContent="Copy result"},1500)})};
$("dl").onclick=function(){if(!$("out").value)return;var a=document.createElement("a");a.href=URL.createObjectURL(new Blob([$("out").value],{type:"text/plain"}));a.download=$("d1").checked?"cookies.txt":"cookies.json";a.click();setTimeout(function(){URL.revokeObjectURL(a.href)},5000)};
})();
</script>'''

PHPCHECK = r'''<h1>PHP version checker for CVE-2026-109618 and CVE-2026-109619</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>On 21 October 2026 php.net released PHP 8.5.12, 8.4.27, 8.3.36 and 8.2.35 to fix two critical remote code execution bugs (CVSS v4.0 9.2). Paste your <code>php -v</code> output, a <code>X-Powered-By</code> header, or <code>php -i</code> lines below to see whether your version is at or above the fixed release for its branch. It runs only in your browser: nothing you paste is sent anywhere.</p></div>
<div class="tool"><label for="h">Paste <code>php -v</code>, response headers, or <code>php -i</code> output</label>
<textarea id="h" spellcheck="false" placeholder="PHP 8.3.30 (cli) (built: ...)&#10;or&#10;X-Powered-By: PHP/8.3.30"></textarea>
<div class="row"><button class="btn" id="go" type="button">Check</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="fixed">Fixed versions by branch</h2>
<table><tr><th>Branch</th><th>Fixed in</th></tr>
<tr><td>8.5</td><td>8.5.12</td></tr><tr><td>8.4</td><td>8.4.27</td></tr><tr><td>8.3</td><td>8.3.36</td></tr><tr><td>8.2</td><td>8.2.35</td></tr>
<tr><td>7.4, 8.0, 8.1</td><td>No php.net release. Source backports only; ask your vendor or upgrade.</td></tr>
<tr><td>Older</td><td>No fix from php.net. Upgrade to a supported branch.</td></tr></table>
<h2 id="own-site">Check your own site by opening it</h2>
<p>A web page cannot read another site's headers on its own, so this works as a bookmark you click while your site is open (on a computer):</p>
<ol><li>Drag this link to your bookmarks bar: <a class="btn ghost" href="javascript:(function(){fetch(location.href,{cache:'no-store'}).then(function(r){var t='Checked: '+location.origin+'\n';r.headers.forEach(function(v,k){t+=k+': '+v+'\n'});window.open('https://honestheaders.github.io/honest-guide/en/tools/php-version-checker/#h='+encodeURIComponent(t))}).catch(function(e){alert('Could not read this page\'s headers: '+e)})})()">Check PHP headers</a></li>
<li>Open your own site and click the bookmark. It reads the headers your browser already received from that page and opens this checker with them.</li></ol>
<p>The headers travel after the <code>#</code> in the address, which browsers do not send to any server. The bookmark sends nothing to Honest Tools.</p>
<p><b>What headers can and cannot tell you:</b> they show a PHP version only while <code>expose_php</code> is on. Many sites hide it, and distribution packages may carry the fix under an older number. If no version shows, check on the server with <code>php -v</code> or ask your host.</p>
<h2 id="where">Where to get the version</h2>
<ul><li><b>On the server:</b> <code>php -v</code>. The web server can run a different PHP than the command line, so also check the version your site reports (for example a <code>phpinfo()</code> page you then delete).</li>
<li><b>From outside:</b> <code>curl -sI https://your-site.example</code> shows <code>X-Powered-By: PHP/…</code> only while <code>expose_php</code> is on.</li>
<li><b>Settings:</b> <code>php -i | grep -E "memory_limit|post_max_size|upload_progress.enabled|fatal_error_backtraces"</code></li></ul>
<h2 id="interim">If you cannot update today</h2>
<p>php.net says only an update is a complete fix. These settings reduce some attack paths but "do not make an installation safe":</p>
<ul><li><code>session.upload_progress.enabled=0</code> in php.ini, an FPM pool or server config (not <code>ini_set()</code> or <code>.user.ini</code>), then restart every worker.</li>
<li>PHP 8.5 only: <code>fatal_error_backtraces=0</code>, then restart every worker.</li>
<li><code>memory_limit=-1</code>, set where applications cannot override it (for example <code>php_admin_value</code>), and a low <code>post_max_size</code> (8M without uploads, 32M with uploads).</li>
<li>Hiding errors with <code>display_errors</code> or <code>@</code> does not help.</li></ul>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Linux distribution packages (Debian, Ubuntu, Red Hat and others) often fix bugs without changing the upstream version number. If your version has a suffix like <code>-1ubuntu</code> or <code>deb12</code>, the number alone cannot tell you; check your distribution's security notice.</li>
<li>This tool does not scan a site, test for the bug, or tell you whether you were attacked. For a hosted site, ask your host which PHP build they run.</li></ul>
<h2 id="sources">Sources (checked 2026-10-22)</h2>
<ul><li>php.net, Security advisory, 21 Oct 2026: <a href="https://www.php.net/archive/2026.php#2026-10-21-5">https://www.php.net/archive/2026.php#2026-10-21-5</a></li>
<li>PHP security advisory GHSA-w8hw-w9fx-j79w (CVE-2026-109618): <a href="https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w">https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w</a></li>
<li>PHP security advisory GHSA-6wmf-4rv5-p3rp (CVE-2026-109619): <a href="https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp">https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp</a></li>
<li>PHP manual, expose_php: <a href="https://www.php.net/manual/en/ini.core.php">https://www.php.net/manual/en/ini.core.php</a></li></ul>
<script>
(function(){
var FIX={"8.5":12,"8.4":27,"8.3":36,"8.2":35},EX="X-Powered-By: PHP/8.3.30\nmemory_limit => 128M => 128M\npost_max_size => 64M => 64M\nsession.upload_progress.enabled => On => On";
function esc(s){return s.replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function li(c,t,d){return '<li class="'+c+'"><b>'+t+'</b>'+(d||"")+'</li>'}
function ini(t,k){var m=t.match(new RegExp("^\\s*"+k.replace(/\./g,"\\.")+"\\s*(?:=>|=)\\s*([^\\n]*)$","mi"));if(!m)return null;var v=m[1].split("=>").pop().trim().replace(/^"|"$/g,"");return v}
function off(v){return /^(0|off|false|no|)$/i.test(v)}
function mb(v){var m=String(v).trim().match(/^(-?\d+)\s*([kmg]?)/i);if(!m)return null;var n=+m[1],u=m[2].toLowerCase();return u==="g"?n*1024:u==="m"?n:u==="k"?n/1024:n/1048576}
function run(){var t=document.getElementById("h").value,out=[],head="";
var m=t.match(/PHP[\/ ](\d+)\.(\d+)\.(\d+)([^\s;,)]*)/i);
if(m){var br=m[1]+"."+m[2],p=+m[3],full=m[1]+"."+m[2]+"."+m[3]+m[4],v=esc(full),dist=/ubuntu|deb|el\d|\+|~|-\d/i.test(m[4]);
if(FIX[br]!==undefined){if(p>=FIX[br]){head="PHP "+v+": at or above the fixed release "+br+"."+FIX[br]+".";out.push(li("ok","✓ "+head,"Restart PHP-FPM or the web server so the running workers use it."))}
else{head="PHP "+v+": "+(dist?"the number is below "+br+"."+FIX[br]+"; check your distribution.":"update to "+br+"."+FIX[br]+" or later.");out.push(li("ng","✕ "+head,dist?"Your version has a distribution suffix. The package may already carry the fix; check your distribution's security notice before deciding.":"php.net calls this the only complete fix. See the interim settings below if you cannot update today."))}}
else if(/^(7\.4|8\.0|8\.1)$/.test(br)){head="PHP "+v+": no php.net release for this branch.";out.push(li("ng","✕ "+head,"php.net published source backports for 7.4, 8.0 and 8.1 only. Ask your vendor or host for a patched build, or upgrade to 8.2 or later."))}
else if(+m[1]<8||(+m[1]===8&&+m[2]<2)){head="PHP "+v+": end of life, no fix from php.net.";out.push(li("ng","✕ "+head,"Upgrade to a supported branch (8.2 or later)."))}
else{head="PHP "+v+": this branch is not in the 21 October 2026 advisory.";out.push(li("info","△ "+head,"Check php.net for the current release of this branch."))}
if(/x-powered-by\s*:/i.test(t))out.push(li("info","△ Your PHP version is visible in X-Powered-By","Set <code>expose_php = Off</code> in php.ini to stop sending it. This hides the number; it does not fix anything."))}
else if(/^Checked: /.test(t))out.push(li("info","△ This site's headers do not show a PHP version","That is good practice (expose_php off), or the site does not run PHP. Headers cannot tell you whether it is patched: run <code>php -v</code> on the server or ask your host."));
else out.push(li("info","△ No PHP version found","Paste a line like <code>PHP 8.3.30 (cli)</code> or <code>X-Powered-By: PHP/8.3.30</code>."));
var up=ini(t,"session.upload_progress.enabled"),fb=ini(t,"fatal_error_backtraces"),ml=ini(t,"memory_limit"),pm=ini(t,"post_max_size");
if(up!==null)out.push(off(up)?li("ok","✓ session.upload_progress.enabled is off"):li("info","△ session.upload_progress.enabled is "+esc(up),"php.net suggests 0 if you do not use the feature, even after updating."));
if(fb!==null&&m&&m[1]+"."+m[2]==="8.5")out.push(off(fb)?li("ok","✓ fatal_error_backtraces is off"):li("info","△ fatal_error_backtraces is "+esc(fb),"Interim setting on 8.5: 0, then restart every worker."));
if(ml!==null)out.push(String(ml).trim()==="-1"?li("ok","✓ memory_limit is -1"):li("info","△ memory_limit is "+esc(ml),"Interim setting for CVE-2026-109618 is -1, set where apps cannot override it. Not needed once you are on a fixed release."));
if(pm!==null){var n=mb(pm);out.push(n!==null&&n<=32?li("ok","✓ post_max_size is "+esc(pm)):li("info","△ post_max_size is "+esc(pm),"php.net suggests 8M without file uploads, 32M with uploads, while you wait to update."))}
document.getElementById("r").innerHTML=(head?'<p class="score">'+head+'</p>':'')+'<ul class="res">'+out.join("")+'</ul>'}
document.getElementById("go").onclick=run;
document.getElementById("ex").onclick=function(){document.getElementById("h").value=EX;run()};
if(location.hash.indexOf("#h=")===0){try{document.getElementById("h").value=decodeURIComponent(location.hash.slice(3))}catch(e){}history.replaceState(null,"",location.pathname);run()}
})();
</script>'''

MIXED = r'''<h1>Mixed content finder</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>An HTTPS page that loads anything over <code>http://</code> has mixed content. Browsers upgrade images, audio and video to HTTPS and block the rest (scripts, stylesheets, iframes, fonts, <code>srcset</code> images). Click the bookmark on your own page, or paste its HTML, to list every <code>http://</code> address and see which ones get blocked. It runs only in your browser.</p></div>
<h2 id="own-site">Check a page of your own site</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="javascript:(function(){function x(d){var o=[];function a(e,at,u,pic){if(u&&/^\s*http:\/\//i.test(u))o.push([e.tagName.toLowerCase(),at,u.trim(),pic?1:0])}d.querySelectorAll('img,script,link,iframe,audio,video,source,object,embed,a[download]').forEach(function(e){var t=e.tagName.toLowerCase(),pic=e.parentNode&&e.parentNode.tagName&&e.parentNode.tagName.toLowerCase()==='picture';if(t==='link'||t==='a')a(e,'href',e.getAttribute('href'));else if(t==='object')a(e,'data',e.getAttribute('data'));else a(e,'src',e.getAttribute('src'),pic);var ss=e.getAttribute('srcset');if(ss)ss.split(',').forEach(function(c){a(e,'srcset',c.trim().split(/\s+/)[0],1)})});return o.slice(0,300)}var r={p:location.protocol,h:location.hostname,l:x(document)};window.open('https://honestheaders.github.io/honest-guide/en/tools/mixed-content-finder/#m='+encodeURIComponent(JSON.stringify(r)))})()">Find mixed content</a></li>
<li>Open a page of your site and click the bookmark. It lists the <code>http://</code> addresses in that page's HTML and opens this tool with the list. The list travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<div class="tool"><label for="h">Or paste the page's HTML (View source, select all, copy)</label>
<textarea id="h" spellcheck="false" placeholder="&lt;img src=&quot;http://example.com/logo.png&quot;&gt;"></textarea>
<div class="row"><button class="btn" id="go" type="button">Find http:// addresses</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="kinds">What browsers do with each kind</h2>
<table><tr><th>In the page</th><th>What happens</th></tr>
<tr><td><code>&lt;img src&gt;</code>, <code>&lt;audio&gt;</code>, <code>&lt;video&gt;</code>, their <code>&lt;source&gt;</code></td><td>Upgraded to <code>https://</code>. Breaks if that server has no HTTPS. Not upgraded (blocked) when the host is an IP address.</td></tr>
<tr><td><code>&lt;script&gt;</code>, <code>&lt;link&gt;</code> (stylesheets), <code>&lt;iframe&gt;</code>, <code>&lt;object&gt;</code>, <code>srcset</code> and <code>&lt;picture&gt;</code> images, fonts</td><td>Blocked</td></tr>
<tr><td><code>&lt;a href="http://…" download&gt;</code></td><td>A mixed download. Browsers commonly block it and let the user keep or discard it.</td></tr></table>
<h2 id="fix">How to fix it</h2>
<ul><li>Change each address to <code>https://</code> after checking that it opens over HTTPS. For files on your own site, a path that starts with <code>/</code> works too.</li>
<li>For a site with many old addresses, the header <code>Content-Security-Policy: upgrade-insecure-requests</code> makes the browser request them over HTTPS. A file that is not available over HTTPS then fails; there is no fallback to HTTP.</li>
<li>That header does not upgrade links people click to other sites, and it does not replace HSTS. See <a href="BASE/hsts-rollout-max-age-preload/">HSTS max-age and preload: a safe rollout order</a>.</li></ul>
<h2 id="not-for">Who this is not for</h2>
<ul><li>It reads the HTML only. Addresses inside CSS files (<code>url(http://…)</code>), and requests made later by scripts (<code>fetch</code>, XHR), are not listed. For those, open DevTools Console on your page: Chrome shows a warning for each mixed request.</li>
<li>It checks one page at a time and does not crawl a site.</li></ul>
<h2 id="sources">Sources (checked 2026-10-22)</h2>
<ul><li>MDN, Mixed content: <a href="https://developer.mozilla.org/en-US/docs/Web/Security/Mixed_content">https://developer.mozilla.org/en-US/docs/Web/Security/Mixed_content</a></li>
<li>MDN, CSP upgrade-insecure-requests: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/upgrade-insecure-requests">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/upgrade-insecure-requests</a></li></ul>
<script>
(function(){
function x(d){var o=[];function a(e,at,u,pic){if(u&&/^\s*http:\/\//i.test(u))o.push([e.tagName.toLowerCase(),at,u.trim(),pic?1:0])}d.querySelectorAll('img,script,link,iframe,audio,video,source,object,embed,a[download]').forEach(function(e){var t=e.tagName.toLowerCase(),pic=e.parentNode&&e.parentNode.tagName&&e.parentNode.tagName.toLowerCase()==='picture';if(t==='link'||t==='a')a(e,'href',e.getAttribute('href'));else if(t==='object')a(e,'data',e.getAttribute('data'));else a(e,'src',e.getAttribute('src'),pic);var ss=e.getAttribute('srcset');if(ss)ss.split(',').forEach(function(c){a(e,'srcset',c.trim().split(/\s+/)[0],1)})});return o.slice(0,300)}
var EX='<img src="http://example.com/logo.png">\n<img src="http://192.0.2.10/banner.png">\n<script src="http://cdn.example.net/lib.js"><\/script>\n<link rel="stylesheet" href="http://example.com/style.css">\n<picture><source srcset="http://example.com/hero.webp"><img src="https://example.com/hero.jpg"></picture>\n<a href="http://example.com/manual.pdf" download>Manual</a>\n<a href="http://example.org/">a normal link (not mixed content)</a>';
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function host(u){var m=u.match(/^\s*http:\/\/([^\/?#:]+|\[[^\]]+\])/i);return m?m[1].toLowerCase():""}
function kind(r){var t=r[0],at=r[1],u=r[2],ip=/^(\d{1,3}(\.\d{1,3}){3}|\[.*\])$/.test(host(u));
if(t==="a")return["info","Mixed download","Browsers commonly block it and ask the user."];
if(at==="srcset")return["ng","Blocked","srcset and picture images are not upgraded."];
if((t==="img"&&!r[3])||t==="audio"||t==="video"||(t==="source"&&!r[3])){if(ip)return["ng","Blocked","The host is an IP address, so it is not upgraded."];return["info","Upgraded to https://","Breaks if "+esc(host(u))+" has no HTTPS."]}
if(t==="img"&&r[3])return["ng","Blocked","Images inside picture are not upgraded."];
return["ng","Blocked","&lt;"+t+"&gt; is blockable content."]}
function show(list,proto,h){var out=[],fixed=[],nb=0,pre="";
if(proto==="http:")pre=('<p class="score">This page itself is on http://. Move the whole site to HTTPS first; mixed content is about HTTPS pages.</p>');
if(!list.length){document.getElementById("r").innerHTML=pre+'<p class="score">No http:// addresses found in the HTML.</p><p class="note">Also check the DevTools Console: addresses in CSS files and script requests are not in the HTML.</p>';return}
list.forEach(function(r){var k=kind(r);if(k[0]==="ng")nb++;var own=h&&host(r[2])===h;
out.push('<li class="'+k[0]+'"><b>'+(k[0]==="ng"?"✕ ":"△ ")+k[1]+': &lt;'+esc(r[0])+' '+esc(r[1])+'&gt;</b><code>'+esc(r[2])+'</code><br>'+k[2]+(own?" It is on your own site: use a path starting with /.":"")+'</li>');
fixed.push(r[2].replace(/^\s*http:\/\//i,"https://"))});
document.getElementById("r").innerHTML=pre+'<p class="score">'+list.length+' http:// address'+(list.length>1?'es':'')+', '+nb+' blocked.</p><ul class="res">'+out.join("")+'</ul>'+
'<h3>The same addresses with https:// (open each one to check it works)</h3><pre id="fx">'+esc(fixed.filter(function(v,i,a){return a.indexOf(v)===i}).join("\n"))+'</pre><button class="btn ghost" id="cp" type="button">Copy</button>';
document.getElementById("cp").onclick=function(){navigator.clipboard.writeText(document.getElementById("fx").textContent).then(function(){document.getElementById("cp").textContent="Copied"})}}
function run(){var t=document.getElementById("h").value;if(!t.trim()){document.getElementById("r").innerHTML='<p class="score">Paste some HTML first.</p>';return}
show(x(new DOMParser().parseFromString(t,"text/html")),"https:","")}
document.getElementById("go").onclick=run;
document.getElementById("ex").onclick=function(){document.getElementById("h").value=EX;run()};
if(location.hash.indexOf("#m=")===0){try{var d=JSON.parse(decodeURIComponent(location.hash.slice(3)));history.replaceState(null,"",location.pathname);show(d.l||[],d.p,d.h)}catch(e){document.getElementById("r").innerHTML='<p class="score">Could not read the list from the bookmark.</p>'}}
})();
</script>'''

CSP_BM = ("javascript:(function(){var q=String.fromCharCode(39),o=location.origin,S={script:{},style:{},img:{},font:{},connect:{},frame:{},media:{}};"
          "function add(k,u){try{var x=new URL(u,location.href);if(!/^(https?|wss?):$/.test(x.protocol))return;S[k][x.origin===o?q+'self'+q:x.origin]=1}catch(e){}}"
          "performance.getEntriesByType('resource').forEach(function(e){var t=e.initiatorType,n=e.name,f=/\\.(woff2?|ttf|otf|eot)([?#]|$)/i.test(n);"
          "if(t==='script')add('script',n);else if(t==='img'||t==='image'||t==='input'||t==='body')add('img',n);"
          "else if(t==='css'||t==='link'){if(f)add('font',n);else if(t==='link'&&/\\.css([?#]|$)/i.test(n))add('style',n);else if(t==='css')add('img',n)}"
          "else if(t==='fetch'||t==='xmlhttprequest'||t==='beacon')add('connect',n);else if(t==='iframe'||t==='frame')add('frame',n);"
          "else if(t==='audio'||t==='video'||t==='track')add('media',n)});"
          "document.querySelectorAll('script[src]').forEach(function(e){add('script',e.src)});"
          "document.querySelectorAll('link[rel~=stylesheet][href]').forEach(function(e){add('style',e.href)});"
          "document.querySelectorAll('iframe[src]').forEach(function(e){add('frame',e.src)});"
          "var i={s:0,h:0,y:document.querySelectorAll('style').length,a:document.querySelectorAll('[style]').length,j:0};"
          "document.querySelectorAll('script:not([src])').forEach(function(e){var t=(e.type||'').toLowerCase();if(!t||/javascript|ecmascript|module/.test(t))i.s++});"
          "document.querySelectorAll('a[href]').forEach(function(e){if(/^\\s*javascript:/i.test(e.getAttribute('href')))i.j++});"
          "document.querySelectorAll('*').forEach(function(e){for(var a=0;a<e.attributes.length;a++)if(/^on/i.test(e.attributes[a].name)){i.h++;break}});"
          "var r={o:o,i:i,s:{}};for(var k in S)r.s[k]=Object.keys(S[k]).slice(0,40);"
          "window.open('https://honestheaders.github.io/honest-guide/en/tools/csp-builder/#c='+encodeURIComponent(JSON.stringify(r)))})()")

CSP = r'''<h1>CSP builder</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>List where your page loads scripts, styles, images, fonts and API calls from, and this builder writes a <code>Content-Security-Policy-Report-Only</code> header to test first and the enforcing <code>Content-Security-Policy</code> header for later, with lines for nginx, Apache and PHP. A bookmark can fill in the list from a page of your own site. It runs only in your browser.</p></div>
<h2 id="own-site">Fill it in from your own page</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Collect my sources</a></li>
<li>Open a page of your site, use it for a moment (menus, forms, anything that loads more), then click the bookmark. It lists the origins that page loaded from and counts inline scripts and styles, then opens this builder with them. The list travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<div class="tool">
<p><b>Sources for each kind</b> (separate with spaces; same-site files are <code>'self'</code>). Anything left as only <code>'self'</code> falls back to <code>default-src 'self'</code>. An empty box becomes <code>'none'</code>.</p>
<div id="dirs"></div>
<div style="margin-top:10px">
<label style="display:block;margin:8px 0;text-align:left"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="dat"> Allow <code>data:</code> images</label>
<label style="display:block;margin:8px 0;text-align:left"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="us"> Allow inline styles</label>
<label style="display:block;margin:8px 0;text-align:left"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="ui"> Allow inline scripts</label>
<label style="display:block;margin:8px 0;text-align:left"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="fo" checked> <code>form-action 'self'</code></label>
<label style="display:block;margin:8px 0;text-align:left"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="up"> <code>upgrade-insecure-requests</code></label></div>
<label for="fa">Who may put this page in a frame (<code>frame-ancestors</code>)</label>
<select id="fa"><option value="'none'">Nobody: 'none'</option><option value="'self'">Only my own site: 'self'</option></select>
<label for="bu">The &lt;base&gt; tag (<code>base-uri</code>)</label>
<select id="bu"><option value="'none'">Not used: 'none'</option><option value="'self'">Used, same site only: 'self'</option></select>
<label for="rep">Report address (optional, a URL on your server that accepts POST)</label>
<input type="text" id="rep" spellcheck="false" placeholder="https://your-site.example/csp-reports">
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Build the headers</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="order">The order to roll it out</h2>
<ol><li>Send the <b>Report-Only</b> header. Nothing is blocked; violations are reported. MDN says the <code>report-to</code> directive must be there for reports to be sent, so add a report address.</li>
<li>Fix what the reports show: move inline scripts and <code>onclick</code>-style handlers into files, or add the missing origin.</li>
<li>Send the enforcing <code>Content-Security-Policy</code> header. You can keep the Report-Only one next to it while you try a stricter version; browsers honor both.</li></ol>
<p>More detail: <a href="BASE/content-security-policy-report-only-first/">Content-Security-Policy Report-Only: the safe way to send your first CSP</a>.</p>
<h2 id="limits">What the bookmark cannot see</h2>
<ul><li>Only what that one page loaded so far. Other pages, logged-in areas and rarely used buttons may load more, so collect on several pages and merge the lists.</li>
<li>A font or image loaded from CSS is sorted by its file name, so check the font and image boxes.</li>
<li>It does not read your server's current headers. For those, use the <a href="BASE/tools/security-headers-checker/">security headers checker</a>.</li></ul>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Sites that already use per-response nonces or hashes (<code>'nonce-…'</code>, <code>'strict-dynamic'</code>). This builder writes an allowlist of origins, which is easier to start with but looser than MDN's nonce-based strict CSP.</li>
<li>Anyone who needs a policy on a page they do not control. A CSP is set by the site that sends the page.</li></ul>
<h2 id="sources">Sources (checked 2026-10-23)</h2>
<ul><li>MDN, Content-Security-Policy header (fetch directives, fallback to default-src, keywords, multiple policies): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy</a></li>
<li>MDN, Content Security Policy guide (inline scripts and eval blocked, object-src 'none', base-uri, frame-ancestors, report-only): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP">https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP</a></li>
<li>MDN, Content-Security-Policy-Report-Only (report-to required, not in meta): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy-Report-Only">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy-Report-Only</a></li>
<li>MDN, CSP style-src (inline style elements and attributes blocked): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/style-src">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/style-src</a></li>
<li>W3C, Content Security Policy Level 3, section 3.3 (report-uri, frame-ancestors and sandbox not supported in meta): <a href="https://www.w3.org/TR/CSP3/">https://www.w3.org/TR/CSP3/</a></li>
<li>MDN, PerformanceResourceTiming initiatorType (how the bookmark sorts requests): <a href="https://developer.mozilla.org/en-US/docs/Web/API/PerformanceResourceTiming/initiatorType">https://developer.mozilla.org/en-US/docs/Web/API/PerformanceResourceTiming/initiatorType</a></li></ul>
<script>
(function(){
var Q="'",SELF="'self'",D=[["script","script-src","Scripts"],["style","style-src","Stylesheets"],["img","img-src","Images"],["font","font-src","Fonts"],["connect","connect-src","fetch, XHR, WebSocket"],["frame","frame-src","Iframes"],["media","media-src","Audio and video"]];
var KW=["'self'","'none'","'unsafe-inline'","'unsafe-eval'","'strict-dynamic'","'unsafe-hashes'","'wasm-unsafe-eval'","'report-sample'"];
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
$("dirs").innerHTML=D.map(function(d){return '<label for="d-'+d[0]+'">'+d[2]+' (<code>'+d[1]+'</code>)</label><input type="text" id="d-'+d[0]+'" spellcheck="false" value="'+SELF+'">'}).join("");
function check(dir,t,w){var l=t.toLowerCase();
if(/[;,]/.test(t)){w.push(["ng",dir+": "+t,"Remove ; and , inside a source list. Separate sources with spaces."]);return}
if(["self","none","unsafe-inline","unsafe-eval","strict-dynamic"].indexOf(l)>=0){w.push(["ng",dir+": "+t,"Keywords need single quotes: '"+l+"'."]);return}
if(l.charAt(0)===Q){if(KW.indexOf(l)<0&&!/^'(nonce-|sha(256|384|512)-)/.test(l))w.push(["ng",dir+": "+t,"Unknown keyword."]);
if(l==="'unsafe-inline'"||l==="'unsafe-eval'")w.push(["info",dir+": "+t,"MDN says to avoid it: it undoes much of what a CSP protects."]);return}
if(l==="*"){w.push(["info",dir+": *","Allows any host. List the hosts you use instead."]);return}
if(l==="http:"||/^http:\/\//.test(l)){w.push(["info",dir+": "+t,"Plain http. Use https:// for anything on an HTTPS page."]);return}
if(l==="https:"){w.push(["info",dir+": https:","Allows any HTTPS host. Fine as a first step, narrower is better."]);return}
if(l==="data:"&&dir==="script-src"){w.push(["ng",dir+": data:","data: in script-src lets injected code run."]);return}
if(/^[a-z][a-z0-9+.-]*:$/.test(l))return;
if(!/^([a-z][a-z0-9+.-]*:\/\/)?(\*\.)?[a-z0-9-]+(\.[a-z0-9-]+)*(:(\d+|\*))?(\/[^\s]*)?$/.test(l)&&!/^([a-z][a-z0-9+.-]*:\/\/)?\[[0-9a-f:]+\](:\d+)?$/.test(l))w.push(["ng",dir+": "+t,"Does not look like a host (example.com, https://cdn.example.com, *.example.com)."])}
function build(){var p=["default-src 'self'"],w=[];
D.forEach(function(d){var v=$("d-"+d[0]).value.trim(),t=v?v.split(/\s+/):[];
if(d[0]==="img"&&$("dat").checked&&t.indexOf("data:")<0)t.push("data:");
if(d[0]==="style"&&$("us").checked&&t.indexOf("'unsafe-inline'")<0)t.push("'unsafe-inline'");
if(d[0]==="script"&&$("ui").checked&&t.indexOf("'unsafe-inline'")<0)t.push("'unsafe-inline'");
t=t.filter(function(x,i,a){return a.indexOf(x)===i});
t.forEach(function(x){check(d[1],x,w)});
if(!t.length)p.push(d[1]+" 'none'");else if(!(t.length===1&&t[0]===SELF))p.push(d[1]+" "+t.join(" "))});
p.push("object-src 'none'","base-uri "+$("bu").value);if($("fo").checked)p.push("form-action 'self'");
p.push("frame-ancestors "+$("fa").value);if($("up").checked)p.push("upgrade-insecure-requests");
var rep=$("rep").value.trim(),rp=[];
if(rep){if(!/^https:\/\/[^\s"';,]+$/.test(rep))w.push(["ng","Report address","Use a full https:// address without spaces, quotes, ; or ,."]);else rp=["report-uri "+rep,"report-to csp-endpoint"]}
var pol=p.concat(rp).join("; "),meta=p.filter(function(x){return!/^frame-ancestors/.test(x)}).join("; ");
var ro=(rp.length?'Reporting-Endpoints: csp-endpoint="'+rep+'"\n':"")+"Content-Security-Policy-Report-Only: "+pol,en=(rp.length?'Reporting-Endpoints: csp-endpoint="'+rep+'"\n':"")+"Content-Security-Policy: "+pol;
function srv(name){var ng=[],ap=[],ph=[];if(rp.length){ng.push("add_header Reporting-Endpoints 'csp-endpoint=\""+rep+"\"' always;");ap.push("Header always set Reporting-Endpoints 'csp-endpoint=\""+rep+"\"'");ph.push("header('Reporting-Endpoints: csp-endpoint=\""+rep+"\"');")}
ng.push('add_header '+name+' "'+pol+'" always;');ap.push('Header always set '+name+' "'+pol+'"');ph.push("header(\""+name+": "+pol+"\");");
return "# nginx (server block)\n"+ng.join("\n")+"\n\n# Apache (mod_headers)\n"+ap.join("\n")+"\n\n# PHP (before any output)\n"+ph.join("\n")}
var h="";
if(!rp.length)h+='<p class="note"><b>No report address.</b> MDN says Report-Only needs <code>report-to</code> to send reports. Without one, test the enforcing header on a staging copy and watch the Issues panel in Chrome DevTools, which lists CSP violations.</p>';
h+='<p class="score">'+(w.filter(function(x){return x[0]==="ng"}).length?"Fix the red items first.":"Your headers")+'</p>';
if(w.length)h+='<ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>';
h+='<h3>Step 1: test with Report-Only</h3><pre id="o1">'+esc(ro)+'</pre><button class="btn ghost cpb" data-t="o1" type="button">Copy</button><pre id="o1s">'+esc(srv("Content-Security-Policy-Report-Only"))+'</pre><button class="btn ghost cpb" data-t="o1s" type="button">Copy</button>';
h+='<h3>Step 2: enforce, after the reports are clean</h3><pre id="o2">'+esc(en)+'</pre><button class="btn ghost cpb" data-t="o2" type="button">Copy</button><pre id="o2s">'+esc(srv("Content-Security-Policy"))+'</pre><button class="btn ghost cpb" data-t="o2s" type="button">Copy</button>';
h+='<h3>No access to headers? The meta tag (enforcing only)</h3><p class="note">A &lt;meta&gt; tag cannot carry Report-Only, <code>frame-ancestors</code> or <code>report-uri</code>, so they are left out here. Put it near the top of &lt;head&gt;.</p><pre id="o3">'+esc('<meta http-equiv="Content-Security-Policy" content="'+meta+'">')+'</pre><button class="btn ghost cpb" data-t="o3" type="button">Copy</button>';
$("r").innerHTML=h;
document.querySelectorAll(".cpb").forEach(function(b){b.onclick=function(){navigator.clipboard.writeText($(b.getAttribute("data-t")).textContent).then(function(){b.textContent="Copied"})}})}
$("go").onclick=build;
$("ex").onclick=function(){$("d-script").value="'self' https://www.googletagmanager.com";$("d-style").value="'self' https://fonts.googleapis.com";$("d-img").value="'self' https://www.googletagmanager.com";$("d-font").value="https://fonts.gstatic.com";$("d-connect").value="'self' https://www.google-analytics.com";$("d-frame").value="";$("d-media").value=SELF;$("dat").checked=true;$("rep").value="https://example.com/csp-reports";build()};
if(location.hash.indexOf("#c=")===0){try{var c=JSON.parse(decodeURIComponent(location.hash.slice(3))),i=c.i||{},n=[];history.replaceState(null,"",location.pathname);
D.forEach(function(d){var l=(c.s&&c.s[d[0]])||[];l=l.filter(function(x){return x===SELF||/^(https?|wss?):\/\/[^\s"'<>;,]+$/.test(x)});if(d[0]!=="frame"&&l.indexOf(SELF)<0)l.unshift(SELF);l.sort(function(a,b){return a===SELF?-1:b===SELF?1:0});$("d-"+d[0]).value=l.length?l.join(" "):SELF});
if(i.s)n.push(i.s+" inline &lt;script&gt; block"+(i.s>1?"s":""));if(i.h)n.push(i.h+" element"+(i.h>1?"s":"")+" with onclick-style handlers");if(i.j)n.push(i.j+" javascript: link"+(i.j>1?"s":""));
var m='<p class="score">Filled in from '+esc(c.o||"your page")+'. Check each box, then build.</p>';
if(n.length)m+='<ul class="res"><li class="info"><b>△ '+n.join(", ")+'</b>These are blocked once script-src is enforced. Move them into .js files (use addEventListener for handlers) before step 2. Ticking "Allow inline scripts" removes much of the protection.</li></ul>';
if(i.y||i.a)m+='<ul class="res"><li class="info"><b>△ '+(i.y||0)+' &lt;style&gt; block(s), '+(i.a||0)+' style="" attribute(s)</b>Blocked by style-src unless you tick "Allow inline styles". Move them into .css files, or tick it until you can.</li></ul>';
$("r").innerHTML=m}catch(e){$("r").innerHTML='<p class="score">Could not read the list from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(CSP_BM, quote=True))


SRI_BM = ("javascript:(function(){var o=location.origin,l=[];"
          "document.querySelectorAll('script[src],link[href]').forEach(function(e){var t=e.tagName.toLowerCase(),r=(e.getAttribute('rel')||'').toLowerCase();"
          "if(t==='link'&&!/(^|\\s)(stylesheet|preload|modulepreload)(\\s|$)/.test(r))return;var u;try{u=new URL(t==='script'?e.src:e.href)}catch(x){return}"
          "if(u.origin===o||!/^https?:$/.test(u.protocol))return;l.push([t,u.href,e.hasAttribute('integrity')?1:0,e.hasAttribute('crossorigin')?1:0])});"
          "window.open('https://honestheaders.github.io/honest-guide/en/tools/sri-hash-generator/#s='+encodeURIComponent(JSON.stringify({o:o,l:l.slice(0,100)})))})()")

SRI = r'''<h1>SRI hash generator</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>Subresource Integrity (SRI) lets the browser refuse a CDN script or stylesheet that has changed. Choose the exact file you load, and this page writes the <code>integrity="sha384-…"</code> value and the full <code>&lt;script&gt;</code> or <code>&lt;link&gt;</code> tag with <code>crossorigin="anonymous"</code>. The hash is made in your browser; the file is not uploaded.</p></div>
<div class="tool">
<label for="f">The file (most exact: the same bytes the CDN serves)</label>
<input type="file" id="f" style="display:block;margin-top:4px">
<label for="h" style="margin-top:10px;display:block">Or paste its text (hashed as UTF-8; line endings must match the real file)</label>
<textarea id="h" spellcheck="false" placeholder="alert('Hello, world.');"></textarea>
<label for="alg">Hash</label>
<select id="alg"><option value="SHA-384" selected>sha384 (common choice)</option><option value="SHA-256">sha256</option><option value="SHA-512">sha512</option></select>
<label for="u">The file's address (optional, to build the tag)</label>
<input type="text" id="u" spellcheck="false" placeholder="https://cdn.example.com/lib.min.js">
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Make the hash</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">Which tags on my page need it?</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">List my CDN files</a></li>
<li>Open a page of your own site and click it. It lists the scripts and stylesheets that page loads from other sites, and shows which ones have no <code>integrity</code> or no <code>crossorigin</code>. The list travels after the <code>#</code>, which browsers do not send to any server. It does not download the files.</li></ol>
<div id="b" aria-live="polite"></div>
<h2 id="rules">Rules that make SRI work</h2>
<ul><li>It works on <code>&lt;script&gt;</code> and on <code>&lt;link&gt;</code> with <code>rel="stylesheet"</code>, <code>"preload"</code> or <code>"modulepreload"</code>.</li>
<li>Allowed hashes: sha256, sha384, sha512. If you list several, the browser uses only the strongest kind and ignores the rest.</li>
<li>A file from another site needs <code>crossorigin="anonymous"</code> on the tag, and the server must send <code>Access-Control-Allow-Origin</code>. MDN says a <code>no-cors</code> request with <code>integrity</code> will always fail.</li>
<li>If the file does not match, the browser refuses it and returns a network error: the script does not run, the stylesheet is not applied. So pin an exact version (<code>lib@1.2.3</code>), not a "latest" address that changes.</li></ul>
<p>To also limit which sites may serve scripts at all, add a Content-Security-Policy: <a href="BASE/tools/csp-builder/">CSP builder</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Files that change on every request or are generated per user (analytics loaders, ad tags). A fixed hash will block them when they change.</li>
<li>Files on your own site only. SRI is mainly for files on servers you do not control.</li></ul>
<h2 id="sources">Sources (checked 2026-12-22)</h2>
<ul><li>MDN, Subresource Integrity: <a href="https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Subresource_Integrity">https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Subresource_Integrity</a></li>
<li>W3C, Subresource Integrity (Working Draft, 20 March 2026): <a href="https://www.w3.org/TR/sri-2/">https://www.w3.org/TR/sri-2/</a></li>
<li>MDN, SubtleCrypto.digest() (how this page makes the hash): <a href="https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest">https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function b64(buf){var s="",a=new Uint8Array(buf);for(var i=0;i<a.length;i++)s+=String.fromCharCode(a[i]);return btoa(s)}
function cp(id){var b=document.querySelector('[data-t="'+id+'"]');navigator.clipboard.writeText($(id).textContent).then(function(){b.textContent="Copied"})}
function out(bytes,name){var alg=$("alg").value;
if(!window.crypto||!crypto.subtle){$("r").innerHTML='<p class="score">This browser cannot make hashes here (it needs an https page).</p>';return}
crypto.subtle.digest(alg,bytes).then(function(d){var v=alg.toLowerCase().replace("-","")+"-"+b64(d),u=$("u").value.trim(),h='<p class="score">integrity value'+(name?' for '+esc(name):'')+'</p><pre id="o1">'+esc(v)+'</pre><button class="btn ghost" data-t="o1" type="button">Copy</button>';
if(u){var css=/\.css([?#]|$)/i.test(u),bad=!/^https:\/\//i.test(u),tag=css?'<link rel="stylesheet" href="'+u+'" integrity="'+v+'" crossorigin="anonymous">':'<script src="'+u+'" integrity="'+v+'" crossorigin="anonymous"></'+'script>';
if(bad)h+='<ul class="res"><li class="ng"><b>✕ Not an https:// address</b>Use the https:// address of the file.</li></ul>';
if(/latest|@\d+(\/|$)|@\d+\.\d+(\/|$)/i.test(u))h+='<ul class="res"><li class="info"><b>△ The address may change</b>It looks like a "latest" or partial version. When the file changes, the hash stops matching and the browser blocks it. Pin the full version.</li></ul>';
h+='<p class="score">The tag</p><pre id="o2">'+esc(tag)+'</pre><button class="btn ghost" data-t="o2" type="button">Copy</button>'}
h+='<p class="note">Check it with the command line too: <code>curl -s THE-URL | openssl dgst -'+alg.toLowerCase().replace("-","")+' -binary | openssl base64 -A</code></p>';
$("r").innerHTML=h;document.querySelectorAll("#r [data-t]").forEach(function(b){b.onclick=function(){cp(b.getAttribute("data-t"))}})})}
function run(){var f=$("f").files[0];if(f){f.arrayBuffer().then(function(a){out(a,f.name)});return}
var t=$("h").value;if(!t){$("r").innerHTML='<p class="score">Choose a file or paste its text first.</p>';return}
out(new TextEncoder().encode(t),"")}
$("go").onclick=run;
$("ex").onclick=function(){$("f").value="";$("h").value="alert('Hello, world.');";$("u").value="https://cdn.example.com/hello.js";$("alg").value="SHA-384";run()};
if(location.hash.indexOf("#s=")===0){try{var d=JSON.parse(decodeURIComponent(location.hash.slice(3))),l=d.l||[];history.replaceState(null,"",location.pathname);
var h='<p class="score">'+esc(d.o||"Your page")+' loads '+l.length+' script'+(l.length===1?'':'s')+' or stylesheet'+(l.length===1?'':'s')+' from other sites.</p>';
if(l.length){h+='<ul class="res">'+l.map(function(x){var ok=x[2]&&x[3];return '<li class="'+(ok?'ok':'ng')+'"><b>'+(ok?'✓ Has integrity and crossorigin':'✕ Missing '+[x[2]?'':'integrity',x[3]?'':'crossorigin'].filter(Boolean).join(' and '))+': &lt;'+esc(x[0])+'&gt;</b><code>'+esc(String(x[1]))+'</code></li>'}).join("")+'</ul><p class="note">For each red one: download that exact file, choose it above, and paste its address to get the tag. Skip files that change on their own (see below).</p>'}
$("b").innerHTML=h;$("b").scrollIntoView()}catch(e){$("b").innerHTML='<p class="score">Could not read the list from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(SRI_BM, quote=True))


CERT = r'''<h1>Certificate expiry reminder</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>Paste your site's certificate (the text between <code>-----BEGIN CERTIFICATE-----</code> and <code>-----END CERTIFICATE-----</code>). This page reads when it expires, how many days are left and which names it covers, then gives you a calendar file that reminds you before the date. It runs only in your browser.</p></div>
<div class="tool"><label for="h">Certificate in PEM form (one or several, for example a full chain)</label>
<textarea id="h" spellcheck="false" placeholder="-----BEGIN CERTIFICATE-----&#10;MIIF...&#10;-----END CERTIFICATE-----"></textarea>
<label for="d">Remind me this many days before</label>
<select id="d"><option>7</option><option selected>14</option><option>30</option></select>
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Read the certificate</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="get">How to get your certificate</h2>
<ul><li><b>Command line</b> (replace the name with your own site):<pre><code>openssl s_client -connect your-site.example:443 -servername your-site.example &lt;/dev/null 2&gt;/dev/null | openssl x509</code></pre>Copy everything it prints, including the BEGIN and END lines. Add <code>-noout -enddate</code> after <code>openssl x509</code> to see only the end date.</li>
<li><b>On the server:</b> the certificate file your web server uses (for example <code>fullchain.pem</code> or <code>cert.pem</code>) is already in this form. Paste only the certificate, never the private key file.</li></ul>
<h2 id="read">What the results mean</h2>
<ul><li><b>Not valid after</b> is the last moment the certificate works. The time is in UTC (GMT), as the certificate stores it.</li>
<li><b>Names covered</b> come from the Subject Alternative Name extension. A name not on the list gets a certificate error, even if the certificate is otherwise valid.</li>
<li>If you paste a full chain, the first certificate is normally your site's own; the others belong to the issuer and usually expire later.</li></ul>
<p>Also check the rest of your HTTPS setup: <a href="BASE/tools/mixed-content-finder/">mixed content finder</a> and <a href="BASE/hsts-rollout-max-age-preload/">HSTS max-age and preload: a safe rollout order</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Sites whose certificates renew automatically and are monitored already (many hosts and ACME clients do this). The reminder is for renewals that someone does by hand, or as a backup check.</li>
<li>It does not check whether the certificate is trusted, revoked, or matches your private key. It only reads the dates and names written in it.</li></ul>
<h2 id="sources">Sources (checked 2026-12-23)</h2>
<ul><li>RFC 5280, X.509 certificate profile: certificate structure (4.1), validity and UTCTime/GeneralizedTime rules (4.1.2.5), Subject Alternative Name (4.2.1.6): <a href="https://www.rfc-editor.org/rfc/rfc5280">https://www.rfc-editor.org/rfc/rfc5280</a></li>
<li>RFC 7468, textual encodings, the CERTIFICATE label: <a href="https://www.rfc-editor.org/rfc/rfc7468">https://www.rfc-editor.org/rfc/rfc7468</a></li>
<li>RFC 5545, iCalendar (the reminder file): <a href="https://www.rfc-editor.org/rfc/rfc5545">https://www.rfc-editor.org/rfc/rfc5545</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function tlv(b,p){var t=b[p],l=b[p+1],o=p+2;if(l&0x80){var n=l&0x7f;if(n<1||n>4)throw 0;l=0;for(var i=0;i<n;i++)l=l*256+b[o+i];o+=n}if(o+l>b.length)throw 0;return{t:t,s:o,e:o+l,n:o+l}}
function kids(b,x){var a=[],p=x.s;while(p<x.e){var c=tlv(b,p);a.push(c);p=c.n}return a}
function str(b,x){var s="";for(var i=x.s;i<x.e;i++)s+=String.fromCharCode(b[i]);if(x.t===0x0c){try{s=decodeURIComponent(escape(s))}catch(e){}}return s}
function oid(b,x){var a=[],v=0;for(var i=x.s;i<x.e;i++){v=v*128+(b[i]&0x7f);if(!(b[i]&0x80)){a.push(v);v=0}}var f=a.shift();return(f<80?Math.floor(f/40)+"."+(f%40):"2."+(f-80))+(a.length?"."+a.join("."):"")}
function time(b,x){var s=str(b,x),y,r;if(x.t===0x17){y=+s.slice(0,2);y+=y>=50?1900:2000;r=s.slice(2)}else{y=+s.slice(0,4);r=s.slice(4)}
return new Date(Date.UTC(y,+r.slice(0,2)-1,+r.slice(2,4),+r.slice(4,6),+r.slice(6,8),+(r.slice(8,10)||0)))}
function name(b,x){var o={};kids(b,x).forEach(function(set){kids(b,set).forEach(function(atv){var k=kids(b,atv),id=oid(b,k[0]);if(id==="2.5.4.3"&&!o.cn)o.cn=str(b,k[1]);if(id==="2.5.4.10"&&!o.o)o.o=str(b,k[1])})});return o}
function parse(b){var c=kids(b,tlv(b,0)),t=kids(b,c[0]),i=0;if(t[0].t===0xa0)i=1;
var iss=name(b,t[i+2]),v=kids(b,t[i+3]),sub=name(b,t[i+4]),san=[];
t.slice(i+6).forEach(function(x){if(x.t!==0xa3)return;kids(b,kids(b,x)[0]).forEach(function(ext){var k=kids(b,ext);if(oid(b,k[0])!=="2.5.29.17")return;var os=k[k.length-1];
kids(b,tlv(b,os.s)).forEach(function(g){if(g.t===0x82)san.push(str(b,g));else if(g.t===0x87){var a=[];for(var j=g.s;j<g.e;j++)a.push(b[j]);san.push(a.length===4?a.join("."):a.map(function(n){return("0"+n.toString(16)).slice(-2)}).join("").replace(/(.{4})(?!$)/g,"$1:"))}})})});
return{iss:iss,sub:sub,nb:time(b,v[0]),na:time(b,v[1]),san:san}}
function ymd(d){return d.toISOString().slice(0,10).replace(/-/g,"")}
function ics(c,days){var na=c.na,end=new Date(na.getTime()+864e5),who=c.sub.cn||c.san[0]||"certificate",now=new Date().toISOString().replace(/[-:]/g,"").replace(/\.\d+/,"");
return["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Honest Tools//Certificate reminder//EN","BEGIN:VEVENT","UID:"+ymd(na)+"-"+who.replace(/[^A-Za-z0-9.-]/g,"")+"@honest-guide","DTSTAMP:"+now,
"DTSTART;VALUE=DATE:"+ymd(na),"DTEND;VALUE=DATE:"+ymd(end),"SUMMARY:Certificate expires: "+who.replace(/[,;\\]/g," "),"DESCRIPTION:Not valid after "+na.toISOString().replace(".000","")+" (UTC). Renew before this date.",
"BEGIN:VALARM","ACTION:DISPLAY","DESCRIPTION:Renew the certificate for "+who.replace(/[,;\\]/g," "),"TRIGGER:-P"+days+"D","END:VALARM","END:VEVENT","END:VCALENDAR"].join("\r\n")+"\r\n"}
function run(){var t=$("h").value,blocks=t.match(/-----BEGIN CERTIFICATE-----[\s\S]*?-----END CERTIFICATE-----/g),days=+$("d").value;
if(/PRIVATE KEY-----/.test(t)){$("h").value="";$("r").innerHTML='<p class="score">That was a private key. It has been cleared from the box. Paste only the certificate, and keep the key secret.</p>';return}
if(!blocks){$("r").innerHTML='<p class="score">No certificate found. It must start with -----BEGIN CERTIFICATE-----.</p>';return}
var h="",now=Date.now();blocks.slice(0,10).forEach(function(bl,n){var c;
try{var raw=atob(bl.replace(/-----(BEGIN|END) CERTIFICATE-----/g,"").replace(/\s+/g,"")),b=new Uint8Array(raw.length);for(var i=0;i<raw.length;i++)b[i]=raw.charCodeAt(i);c=parse(b)}
catch(e){h+='<ul class="res"><li class="ng"><b>✕ Certificate '+(n+1)+' could not be read</b>Check that it was copied completely.</li></ul>';return}
var left=Math.floor((c.na-now)/864e5),life=Math.round((c.na-c.nb)/864e5),cls=left<0?"ng":left<=days?"info":"ok",
msg=left<0?"Expired "+(-left)+" day"+(left===-1?"":"s")+" ago":c.nb>now?"Not valid yet":left+" day"+(left===1?"":"s")+" left";
h+='<h3>'+(blocks.length>1?'Certificate '+(n+1)+(n===0?' (normally your site)':'')+': ':'')+esc(c.sub.cn||c.san[0]||"(no common name)")+'</h3><ul class="res">'+
'<li class="'+cls+'"><b>'+(cls==="ok"?"✓ ":cls==="ng"?"✕ ":"△ ")+msg+'</b>Not valid after '+esc(c.na.toISOString().replace(".000Z"," UTC").replace("T"," "))+'</li>'+
'<li><b>Valid from</b>'+esc(c.nb.toISOString().replace(".000Z"," UTC").replace("T"," "))+' (a '+life+'-day certificate)</li>'+
'<li><b>Issued by</b>'+esc([c.iss.cn,c.iss.o].filter(Boolean).join(", ")||"(not shown)")+'</li>'+
'<li><b>Names covered ('+c.san.length+')</b>'+(c.san.length?c.san.map(function(s){return '<code>'+esc(s)+'</code>'}).join(" "):(n===0?'None listed. Browsers check the Subject Alternative Name list, so this certificate will not work for a website.':'None. That is normal for an issuer (CA) certificate.'))+'</li></ul>';
if(left>=0&&n===0)h+='<button class="btn" id="ics" type="button">Download the reminder (.ics, '+days+' days before)</button><p class="note">Open the file to add it to Google Calendar, Apple Calendar or Outlook. It is made in your browser.</p>';
if(n===0)window.__c=c});
$("r").innerHTML=h;var btn=$("ics");if(btn)btn.onclick=function(){var a=document.createElement("a");a.href=URL.createObjectURL(new Blob([ics(window.__c,days)],{type:"text/calendar"}));a.download="certificate-reminder.ics";document.body.appendChild(a);a.click();a.remove()}}
$("go").onclick=run;
})();
</script>'''


SEC_BM = ("javascript:(function(){var u=location.origin+'/.well-known/security.txt';fetch(u,{cache:'no-store',redirect:'follow'}).then(function(r){return r.text().then(function(t){"
          "window.open('https://honestheaders.github.io/honest-guide/en/tools/security-txt-generator/#s='+encodeURIComponent(JSON.stringify({u:u,f:r.url,st:r.status,ct:r.headers.get('content-type')||'',t:t.slice(0,6000)})))})})"
          ".catch(function(e){alert('Could not read '+u+': '+e)})})()")

SECTXT = r'''<h1>security.txt generator and checker</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>A <code>security.txt</code> file tells people who find a security problem on your site how to reach you. RFC 9116 requires two fields, <code>Contact</code> and <code>Expires</code>, and the file goes at <code>https://your-site/.well-known/security.txt</code> as plain text. Fill in the form to get the file, or check the one you already have. It runs only in your browser.</p></div>
<div class="tool">
<label for="site">Your site (for the Canonical line)</label>
<input type="text" id="site" spellcheck="false" placeholder="https://your-site.example">
<label for="c">Contact, one per line, most preferred first (required): <code>mailto:</code>, <code>https://</code> or <code>tel:</code></label>
<textarea id="c" spellcheck="false" style="min-height:70px" placeholder="mailto:security@your-site.example"></textarea>
<label for="ex">Expires (required; RFC 9116 recommends less than a year ahead)</label>
<input type="text" id="ex" spellcheck="false" placeholder="2027-11-30">
<label for="po">Policy (optional, https:// page about how you handle reports)</label>
<input type="text" id="po" spellcheck="false">
<label for="en">Encryption (optional, https:// address of your OpenPGP key, not the key itself)</label>
<input type="text" id="en" spellcheck="false">
<label for="ac">Acknowledgments (optional, https://)</label>
<input type="text" id="ac" spellcheck="false">
<label for="la">Preferred-Languages (optional, for example <code>en, ja</code>)</label>
<input type="text" id="la" spellcheck="false">
<label for="hi">Hiring (optional, https://)</label>
<input type="text" id="hi" spellcheck="false">
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Make security.txt</button><button class="btn ghost" id="exb" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="check">Check the file you already have</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Check my security.txt</a></li>
<li>Open any page of your own site and click it. It reads <code>/.well-known/security.txt</code> from that same site, then opens this page with the file and its content type. The file travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<div class="tool"><label for="p">Or paste the file</label><textarea id="p" spellcheck="false" style="min-height:120px" placeholder="Contact: mailto:security@your-site.example&#10;Expires: 2027-11-30T00:00:00Z"></textarea>
<div class="row" style="margin-top:10px"><button class="btn" id="ck" type="button">Check it</button></div></div>
<div id="r2" aria-live="polite"></div>
<h2 id="rules">The rules, in short</h2>
<ul><li><b>Where:</b> <code>/.well-known/security.txt</code>, served over HTTPS with <code>Content-Type: text/plain; charset=utf-8</code>.</li>
<li><b>Contact</b> must be present; list several in order of preference. <b>Expires</b> must be present exactly once, as an RFC 3339 date and time. After that date the file is considered stale.</li>
<li>Every web address in the file must start with <code>https://</code>. Each field goes on its own line, one value per line. Lines starting with <code>#</code> are comments.</li>
<li><b>Encryption</b> points to a key; the key itself must not be in the file. <b>Preferred-Languages</b> may appear only once.</li>
<li>RFC 9116 recommends signing the file with an OpenPGP cleartext signature and, if you do, adding a <b>Canonical</b> line. This page does not sign files.</li></ul>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Anyone who wants the file to give permission to test a site. RFC 9116 says having or not having the file is not an authorization to test. Write your rules in a separate Policy page.</li>
<li>Teams who need a signed file: sign the output with your own OpenPGP key after you download it.</li></ul>
<h2 id="sources">Sources (checked 2026-12-24)</h2>
<ul><li>RFC 9116, A File Format to Aid in Security Vulnerability Disclosure: <a href="https://www.rfc-editor.org/rfc/rfc9116">https://www.rfc-editor.org/rfc/rfc9116</a></li>
<li>RFC 3339, Date and Time on the Internet (the Expires format): <a href="https://www.rfc-editor.org/rfc/rfc3339">https://www.rfc-editor.org/rfc/rfc3339</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var WEB={acknowledgments:1,canonical:1,contact:1,encryption:1,hiring:1,policy:1},KNOWN=["acknowledgments","canonical","contact","encryption","expires","hiring","policy","preferred-languages"];
function exp(s){var m=/^(\d{4})-(\d{2})-(\d{2})(?:[Tt](\d{2}):(\d{2}):(\d{2})(\.\d+)?([Zz]|[+-]\d{2}:\d{2}))?$/.exec(s.trim());if(!m)return null;var d=new Date(m[4]?s.trim().toUpperCase():s.trim()+"T23:59:59Z");return isNaN(d)?null:d}
function check(txt,meta){var w=[],f={},lines=txt.replace(/\r/g,"").split("\n"),signed=/^-----BEGIN PGP SIGNED MESSAGE-----/m.test(txt);
lines.forEach(function(l,i){if(!l.trim()||/^#/.test(l)||/^-----|^Hash:|^[A-Za-z0-9+\/=]{20,}$/.test(l.trim()))return;var m=/^([A-Za-z0-9-]+):\s?(.*)$/.exec(l);
if(!m){w.push(["ng","Line "+(i+1)+" is not a field","Use Field: value, or start comments with #."]);return}var k=m[1].toLowerCase(),v=m[2].trim();(f[k]=f[k]||[]).push(v);
if(KNOWN.indexOf(k)<0)w.push(["info","Unknown field: "+m[1],"Allowed, but researchers ignore fields they do not support."]);
if(WEB[k]&&/^http:\/\//i.test(v))w.push(["ng",m[1]+": "+v,"Web addresses must start with https://."]);
if(k==="contact"&&!/^(mailto:|https?:\/\/|tel:)/i.test(v))w.push(["ng","Contact: "+v,"Use a URI: mailto:, https:// or tel:."]);
if(k==="encryption"&&/BEGIN PGP PUBLIC KEY|^-----/i.test(v))w.push(["ng","Encryption contains a key","Put the key's https:// address here, not the key."]);
if(WEB[k]&&k!=="contact"&&k!=="encryption"&&!/^https:\/\//i.test(v))w.push(["ng",m[1]+": "+v,"Must be an https:// address."]);
if(v.indexOf(",")>=0&&WEB[k])w.push(["info",m[1]+" has a comma","One value per line: repeat the field instead of listing several."])});
if(/BEGIN PGP PUBLIC KEY/.test(txt))w.push(["ng","A public key block is in the file","Keys must not be in security.txt. Link to it with Encryption."]);
if(!f.contact)w.push(["ng","No Contact field","Contact is required."]);
if(!f.expires)w.push(["ng","No Expires field","Expires is required."]);else if(f.expires.length>1)w.push(["ng","Expires appears "+f.expires.length+" times","It must appear exactly once."]);else{var d=exp(f.expires[0]),now=Date.now();
if(!d)w.push(["ng","Expires: "+f.expires[0],"Use an RFC 3339 date and time, for example 2027-11-30T00:00:00Z."]);else if(d<now)w.push(["ng","Expired on "+d.toISOString().slice(0,10),"The file is considered stale. Update Expires (and the contacts)."]);
else{var days=Math.floor((d-now)/864e5);if(days>365)w.push(["info","Expires is "+days+" days away","RFC 9116 recommends less than a year, so the file is reviewed."]);else w.push(["ok","Expires in "+days+" days","Set a reminder to update it before then."])}}
if(f["preferred-languages"]&&f["preferred-languages"].length>1)w.push(["ng","Preferred-Languages appears more than once","It may appear only once."]);
if(f.contact)w.push(["ok",f.contact.length+" contact"+(f.contact.length>1?"s":""),"Listed in order of preference."]);
if(signed&&!f.canonical)w.push(["info","Signed but no Canonical","RFC 9116 recommends a Canonical line in a signed file."]);
if(!signed)w.push(["info","Not signed","Signing is recommended, not required."]);
if(meta){if(meta.st!==200)w.unshift(["ng","HTTP "+meta.st+" for "+meta.u,meta.st===404?"No file yet. Make one with the form above and upload it to /.well-known/.":"The file could not be read."]);
else{if(!/^text\/plain/i.test(meta.ct))w.unshift(["ng","Content-Type: "+(meta.ct||"(none)"),"It must be text/plain; charset=utf-8."]);else if(!/charset=utf-8/i.test(meta.ct))w.unshift(["info","Content-Type: "+meta.ct,"Add charset=utf-8."]);
if(meta.f&&meta.f!==meta.u)w.unshift(["info","Redirected to "+meta.f,"Allowed, but the /.well-known/ address should serve the file."]);
if(!/^https:/.test(meta.u))w.unshift(["ng","Not served over HTTPS","security.txt must be fetched with https."]);
if(f.canonical&&f.canonical.indexOf(meta.u)<0)w.unshift(["info","Canonical does not list "+meta.u,"RFC 9116 says such a file should not be trusted. Add this address as a Canonical line."])}}
var ng=w.filter(function(x){return x[0]==="ng"}).length;
return '<p class="score">'+(ng?ng+" problem"+(ng>1?"s":"")+" to fix":"No problems found")+'</p><ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ok"?"✓ ":x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>'}
function make(){var L=[],site=$("site").value.trim().replace(/\/+$/,""),c=$("c").value.split(/\n/).map(function(s){return s.trim()}).filter(Boolean),ex=$("ex").value.trim(),d=exp(ex);
c=c.map(function(v){return /^[^:\/\s]+@[^\s]+$/.test(v)?"mailto:"+v:v});
c.forEach(function(v){L.push("Contact: "+v)});
if(d)L.push("Expires: "+(/T/i.test(ex)?ex.toUpperCase():d.toISOString().replace(/\.\d+Z$/,"Z")));else if(ex)L.push("Expires: "+ex);
[["en","Encryption"],["ac","Acknowledgments"],["po","Policy"],["hi","Hiring"]].forEach(function(p){var v=$(p[0]).value.trim();if(v)L.push(p[1]+": "+v)});
var la=$("la").value.trim();if(la)L.push("Preferred-Languages: "+la.split(/[\s,]+/).filter(Boolean).join(", "));
if(/^https:\/\//i.test(site))L.push("Canonical: "+site+"/.well-known/security.txt");
var txt=L.join("\n")+"\n";
$("r").innerHTML='<pre id="out1">'+esc(txt)+'</pre><div class="row"><button class="btn" id="dl" type="button">Download security.txt</button><button class="btn ghost" id="cp1" type="button">Copy</button></div><p class="note">Upload it to <code>/.well-known/security.txt</code> on your site, then check it with the bookmark below.</p>'+check(txt);
$("cp1").onclick=function(){navigator.clipboard.writeText(txt).then(function(){$("cp1").textContent="Copied"})};
$("dl").onclick=function(){var a=document.createElement("a");a.href=URL.createObjectURL(new Blob([txt],{type:"text/plain;charset=utf-8"}));a.download="security.txt";document.body.appendChild(a);a.click();a.remove()}}
var dflt=new Date(Date.now()+330*864e5).toISOString().slice(0,10);$("ex").value=dflt;
$("go").onclick=make;
$("exb").onclick=function(){$("site").value="https://example.com";$("c").value="mailto:security@example.com\nhttps://example.com/report";$("ex").value=dflt;$("po").value="https://example.com/security-policy";$("en").value="";$("ac").value="";$("la").value="en, ja";$("hi").value="";make()};
$("ck").onclick=function(){var t=$("p").value;$("r2").innerHTML=t.trim()?check(t):'<p class="score">Paste the file first.</p>'};
if(location.hash.indexOf("#s=")===0){try{var m=JSON.parse(decodeURIComponent(location.hash.slice(3)));history.replaceState(null,"",location.pathname);$("p").value=m.st===200?m.t:"";
$("r2").innerHTML=m.st===200?'<p class="note">Read from '+esc(m.u)+'</p>'+check(m.t,m):'<p class="score">'+esc(m.u)+' answered HTTP '+esc(String(m.st))+'.</p><p class="note">'+(m.st===404?'There is no file yet. Make one with the form above and upload it to /.well-known/security.txt.':'The file could not be read.')+'</p>';$("r2").scrollIntoView()}catch(e){$("r2").innerHTML='<p class="score">Could not read the file from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(SEC_BM, quote=True))


HSTS_BM = ("javascript:(function(){fetch(location.href,{cache:'no-store'}).then(function(r){var v=r.headers.get('strict-transport-security');"
           "window.open('https://honestheaders.github.io/honest-guide/en/tools/hsts-preload-checker/#h='+encodeURIComponent(JSON.stringify({p:location.protocol,h:location.hostname,v:v})))})"
           ".catch(function(e){alert('Could not read this page\\'s headers: '+e)})})()")

HSTS = r'''<h1>HSTS preload readiness checker</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>To join the HSTS preload list, your base domain must send <code>Strict-Transport-Security: max-age=31536000; includeSubDomains; preload</code> (max-age at least one year) over HTTPS, redirect HTTP to HTTPS on the same host, and serve every subdomain over HTTPS. Paste your header, or click the bookmark on your own site, to see what is missing. It runs only in your browser.</p></div>
<div class="tool">
<label for="h">Your Strict-Transport-Security header</label>
<input type="text" id="h" spellcheck="false" placeholder="max-age=63072000; includeSubDomains; preload">
<label for="host">Domain (optional)</label>
<input type="text" id="host" spellcheck="false" placeholder="your-site.example">
<p style="margin:12px 0 4px"><b>Things only you can confirm</b></p>
<label style="display:block;margin:8px 0"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="q1">The certificate is valid (no browser warning)</label>
<label style="display:block;margin:8px 0"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="q2">http:// redirects to https:// on the same host (if port 80 is open)</label>
<label style="display:block;margin:8px 0"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="q3">www (if it has a DNS record) works over HTTPS</label>
<label style="display:block;margin:8px 0"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="q4">Every other subdomain works over HTTPS, internal ones included</label>
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Check</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">Read the header from your own site</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Check my HSTS</a></li>
<li>Open the home page of your base domain (for example <code>https://your-site.example/</code>) and click it. It reads the header your browser received for that page and opens this checker with it. The value travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<h2 id="rules">The requirements, from hstspreload.org</h2>
<ol><li>Serve a valid certificate.</li>
<li>Redirect from HTTP to HTTPS on the same host, if you listen on port 80.</li>
<li>Serve all subdomains over HTTPS, including <code>www</code> if it has a DNS record and internal subdomains that are not public.</li>
<li>Send the header on the base domain for HTTPS requests: <code>max-age</code> at least <code>31536000</code> (one year), <code>includeSubDomains</code>, and <code>preload</code>. If the HTTPS site redirects, the redirect itself must carry the header.</li></ol>
<p>Browsers ignore the header when it arrives over plain HTTP. <code>preload</code> is not part of the HSTS specification (RFC 6797); it is a signal for the preload list.</p>
<h2 id="careful">Before you submit</h2>
<ul><li>hstspreload.org warns that inclusion "cannot easily be undone": a removal takes months to reach users through Chrome updates, and other browsers may differ.</li>
<li>Raise <code>max-age</code> in steps and only add <code>preload</code> when every subdomain is ready: <a href="BASE/hsts-rollout-max-age-preload/">HSTS max-age and preload: a safe rollout order</a>.</li>
<li>Find leftover <code>http://</code> files first with the <a href="BASE/tools/mixed-content-finder/">mixed content finder</a>.</li></ul>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Sites with any subdomain that cannot move to HTTPS soon (old intranet tools, devices with built-in web pages). Preloading the base domain forces HTTPS on all of them.</li>
<li>It does not submit anything or test your subdomains. Submission is done at hstspreload.org by the domain owner.</li></ul>
<h2 id="sources">Sources (checked 2026-12-25)</h2>
<ul><li>HSTS Preload List Submission, Submission Requirements and Removal: <a href="https://hstspreload.org/">https://hstspreload.org/</a></li>
<li>MDN, Strict-Transport-Security: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security</a></li>
<li>RFC 6797, HTTP Strict Transport Security: <a href="https://www.rfc-editor.org/rfc/rfc6797">https://www.rfc-editor.org/rfc/rfc6797</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function dd(n){var d=Math.floor(n/86400);return d+" day"+(d===1?"":"s")}
function run(meta){var raw=$("h").value.trim().replace(/^strict-transport-security\s*:\s*/i,""),w=[],seen={},ma=null;
if(meta&&meta.p!=="https:")w.push(["ng","The page is on http://","Browsers ignore the header over HTTP. Open the https:// page and click the bookmark again."]);
if(!raw){w.push(["ng","No Strict-Transport-Security header","Add it on the base domain over HTTPS."])}
else raw.split(";").forEach(function(part){var d=part.trim();if(!d)return;var m=/^([A-Za-z-]+)\s*(?:=\s*"?([^"]*)"?)?$/.exec(d);if(!m){w.push(["ng","Cannot read: "+d,"Directives are separated by ; (for example max-age=31536000; includeSubDomains; preload)."]);return}
var k=m[1].toLowerCase();if(seen[k])w.push(["ng",m[1]+" appears twice","RFC 6797 says each directive may appear only once."]);seen[k]=1;
if(k==="max-age"){if(!/^\d+$/.test(m[2]||""))w.push(["ng","max-age="+(m[2]||""),"max-age must be a number of seconds."]);else ma=+m[2]}
else if(k!=="includesubdomains"&&k!=="preload")w.push(["info","Unknown directive: "+m[1],"Browsers ignore directives they do not know."])});
if(raw){if(ma===null&&!w.some(function(x){return /^max-age=/.test(x[1])}))w.push(["ng","No max-age","max-age is required."]);
else if(ma===0)w.push(["ng","max-age=0","This tells browsers to forget HSTS for the site. It cannot be preloaded."]);
else if(ma!==null&&ma<31536000)w.push(["ng","max-age="+ma+" ("+dd(ma)+")","Preload needs at least 31536000 (one year)."]);
else if(ma!==null)w.push(["ok","max-age="+ma+" ("+dd(ma)+")","At least one year."]);
w.push(seen.includesubdomains?["ok","includeSubDomains","Present."]:["ng","No includeSubDomains","Required for preload. It applies HSTS to every subdomain, so check them first."]);
w.push(seen.preload?["ok","preload","Present."]:["ng","No preload","Required for the preload list. Add it last, when everything else is ready."])}
var host=(meta&&meta.h)||$("host").value.trim().replace(/^https?:\/\//,"").replace(/[\/:].*$/,"");
if(host&&/^www\./i.test(host))w.push(["info","You checked "+host,"Preload is submitted for the base domain ("+esc(host.slice(4))+"). Check the header there too."]);
else if(host&&host.split(".").length>2)w.push(["info",host+" may be a subdomain","Preload is submitted for the base domain, and its header is what counts."]);
[["q1","Valid certificate"],["q2","HTTP to HTTPS redirect on the same host"],["q3","www over HTTPS"],["q4","All subdomains over HTTPS"]].forEach(function(q){w.push($(q[0]).checked?["ok",q[1],"You confirmed this."]:["info",q[1],"Not confirmed yet. Tick it once you have checked."])});
var ng=w.filter(function(x){return x[0]==="ng"}).length,un=w.filter(function(x){return x[0]==="info"&&/Not confirmed/.test(x[2])}).length;
var h='<p class="score">'+(ng?ng+" thing"+(ng>1?"s":"")+" to fix before preload":un?"The header is ready. Confirm the "+un+" item"+(un>1?"s":"")+" above.":"Ready to submit at hstspreload.org")+'</p>';
if(meta)h='<p class="note">Read from '+esc(meta.p+"//"+meta.h)+(meta.v?'':' (no header found)')+'</p>'+h;
h+='<ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ok"?"✓ ":x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+x[2]+'</li>'}).join("")+'</ul>';
if(ng)h+='<p class="score">A header that meets the preload rules</p><pre id="fx">Strict-Transport-Security: max-age=63072000; includeSubDomains; preload</pre><p class="note">This is the example from hstspreload.org (two years). Use it only after every subdomain works over HTTPS.</p>';
$("r").innerHTML=h}
$("go").onclick=function(){run()};
$("ex").onclick=function(){$("h").value="max-age=86400; includeSubDomains";$("host").value="www.example.com";run()};
if(location.hash.indexOf("#h=")===0){try{var m=JSON.parse(decodeURIComponent(location.hash.slice(3)));history.replaceState(null,"",location.pathname);$("h").value=m.v||"";$("host").value=m.h||"";run(m);$("r").scrollIntoView()}catch(e){$("r").innerHTML='<p class="score">Could not read the header from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(HSTS_BM, quote=True))


AUDIT = r'''<h1>Set-Cookie audit</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>Paste every <code>Set-Cookie</code> line your site sends. Each cookie gets a row: whether it has <code>Secure</code>, <code>HttpOnly</code> and <code>SameSite</code>, and which ones a browser will reject (for example <code>SameSite=None</code> without <code>Secure</code>, or a <code>__Host-</code> cookie with a <code>Domain</code>). Login and session cookies are flagged hardest. It runs only in your browser.</p></div>
<div class="tool"><label for="h">Set-Cookie lines (one per line, with or without the "Set-Cookie:" part)</label>
<textarea id="h" spellcheck="false" placeholder="set-cookie: sessionid=abc; Path=/; HttpOnly&#10;set-cookie: theme=dark; Max-Age=31536000"></textarea>
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Audit cookies</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="where">Where to copy the lines from</h2>
<ul><li><b>Command line:</b> <code>curl -sI https://your-site.example/login | grep -i '^set-cookie'</code>. Cookies set after logging in appear on the response to the login form, so check that response too.</li>
<li><b>Chrome DevTools:</b> Network panel, click the request, then copy the <code>set-cookie</code> lines from <b>Response Headers</b>. Pages cannot read these lines with JavaScript, so there is no bookmark for this tool.</li></ul>
<p>Values are not needed to audit a cookie. You can replace them with anything before pasting.</p>
<h2 id="rules">What each check is based on</h2>
<table><tr><th>Check</th><th>Rule</th></tr>
<tr><td><code>SameSite=None</code></td><td>Needs <code>Secure</code> (MDN).</td></tr>
<tr><td><code>Partitioned</code></td><td>Needs <code>Secure</code> (MDN).</td></tr>
<tr><td><code>__Secure-</code></td><td>Needs <code>Secure</code>, set from an HTTPS page.</td></tr>
<tr><td><code>__Host-</code></td><td>Needs <code>Secure</code>, no <code>Domain</code>, and <code>Path=/</code>.</td></tr>
<tr><td><code>__Http-</code>, <code>__Host-Http-</code></td><td>Also need <code>HttpOnly</code>; <code>__Host-Http-</code> has the <code>__Host-</code> rules too.</td></tr>
<tr><td>No <code>SameSite</code></td><td>Some browsers treat it as <code>Lax</code>; others may not. Set it yourself.</td></tr>
<tr><td><code>Max-Age</code> and <code>Expires</code></td><td><code>Max-Age</code> wins. Zero or negative deletes the cookie.</td></tr>
<tr><td><code>Domain=.example.com</code></td><td>The leading dot is ignored. A Domain sends the cookie to every subdomain too.</td></tr></table>
<p>To build a correct line from scratch, use the <a href="BASE/tools/set-cookie-builder/">Set-Cookie builder</a>. Why the two main flags matter: <a href="BASE/httponly-secure-cookie-attributes/">HttpOnly and Secure cookie attributes</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Anyone auditing a site they do not run. Paste the headers of your own site only.</li>
<li>It guesses which cookies are logins from their names (session, sid, token, auth and similar). A login cookie with an unusual name is not flagged as one; check those rows yourself.</li></ul>
<h2 id="sources">Sources (checked 2026-12-26)</h2>
<ul><li>MDN, Set-Cookie (prefixes, SameSite, Partitioned, Max-Age, Domain): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie</a></li>
<li>OWASP, Session Management Cheat Sheet (cookie attributes for session IDs): <a href="https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html">https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var SESS=/sess|sid|token|auth|jwt|login|remember|csrf|xsrf/i;
function audit(line){var parts=line.split(";"),nv=parts.shift(),eq=nv.indexOf("="),name=(eq<0?"":nv.slice(0,eq)).trim(),a={},w=[];
parts.forEach(function(p){var i=p.indexOf("="),k=(i<0?p:p.slice(0,i)).trim().toLowerCase(),v=i<0?"":p.slice(i+1).trim();if(k)a[k]=v});
var sec="secure" in a,ho="httponly" in a,ss=("samesite" in a)?a.samesite.toLowerCase():null,login=SESS.test(name)&&!/^csrf|xsrf/i.test(name.replace(/^__(host|secure|http)-/i,""));
if(!name){w.push(["ng","No cookie name","The part before the first = is the name."]);return{name:"(none)",w:w,sec:sec,ho:ho,ss:ss}}
if(ss==="none"&&!sec)w.push(["ng","SameSite=None without Secure","Rejected. Add Secure."]);
if(ss!==null&&["strict","lax","none"].indexOf(ss)<0)w.push(["ng","SameSite="+a.samesite,"Use Strict, Lax or None."]);
if("partitioned" in a&&!sec)w.push(["ng","Partitioned without Secure","Partitioned needs Secure."]);
var hh=/^__Host-Http-/.test(name),h=/^__Host-/.test(name),hp=/^__Http-/.test(name),sp=/^__Secure-/.test(name);
if((sp||h||hp)&&!sec)w.push(["ng",name.match(/^__[A-Za-z-]+?-/)[0]+" prefix without Secure","The browser rejects it."]);
if((hp||hh)&&!ho)w.push(["ng",(hh?"__Host-Http-":"__Http-")+" prefix without HttpOnly","The browser rejects it."]);
if(h&&"domain" in a)w.push(["ng","__Host- cookie with a Domain","Remove Domain; __Host- cookies stay on one host."]);
if(h&&a.path!=="/")w.push(["ng","__Host- cookie without Path=/","Add Path=/."]);
if(!sec)w.push([login?"ng":"info","No Secure",login?"A login cookie without Secure can be sent over plain HTTP.":"Add Secure if the site is HTTPS only."]);
if(!ho)w.push([login?"ng":"info","No HttpOnly",login?"Scripts on the page can read this login cookie. Add HttpOnly unless your own JavaScript must read it.":"Fine if your JavaScript reads it; otherwise add HttpOnly."]);
if(ss===null)w.push(["info","No SameSite","Some browsers default to Lax; set it yourself (Lax for most cookies)."]);
if("domain" in a){if(/^\./.test(a.domain))w.push(["info","Domain="+a.domain,"The leading dot is ignored."]);if(login)w.push(["info","Login cookie with Domain="+a.domain,"It is sent to every subdomain. Leave Domain out unless subdomains need it."])}
if("max-age" in a){if(!/^-?\d+$/.test(a["max-age"]))w.push(["ng","Max-Age="+a["max-age"],"Max-Age must be a whole number of seconds."]);else if(+a["max-age"]<=0)w.push(["info","Max-Age="+a["max-age"],"This deletes the cookie (expected on logout)."]);
if("expires" in a)w.push(["info","Both Max-Age and Expires","Max-Age wins."])}
else if("expires" in a&&isNaN(Date.parse(a.expires)))w.push(["ng","Expires="+a.expires,"Not a date the browser can read, for example Wed, 21 Oct 2026 07:28:00 GMT."]);
return{name:name,w:w,sec:sec,ho:ho,ss:ss,login:login}}
function run(){var lines=$("h").value.split(/\r?\n/).map(function(l){return l.replace(/^\s*set-cookie\s*:\s*/i,"").trim()}).filter(function(l){return l&&l.indexOf("=")>0});
if(!lines.length){$("r").innerHTML='<p class="score">Paste at least one Set-Cookie line.</p>';return}
var rs=lines.slice(0,100).map(audit),bad=rs.filter(function(x){return x.w.some(function(y){return y[0]==="ng"})}).length;
function mk(b){return b?'✓':'✕'}
var h='<p class="score">'+rs.length+' cookie'+(rs.length>1?'s':'')+', '+bad+' with problems to fix</p><table><tr><th>Cookie</th><th>Secure</th><th>HttpOnly</th><th>SameSite</th></tr>'+
rs.map(function(x){return '<tr><td><code>'+esc(x.name)+'</code>'+(x.login?' (login?)':'')+'</td><td>'+mk(x.sec)+'</td><td>'+mk(x.ho)+'</td><td>'+(x.ss?esc(x.ss):'—')+'</td></tr>'}).join("")+'</table>';
rs.forEach(function(x){if(!x.w.length){h+='<h3>'+esc(x.name)+'</h3><ul class="res"><li class="ok"><b>✓ No problems found</b></li></ul>';return}
h+='<h3>'+esc(x.name)+'</h3><ul class="res">'+x.w.map(function(y){return '<li class="'+y[0]+'"><b>'+(y[0]==="ng"?"✕ ":"△ ")+esc(y[1])+'</b>'+esc(y[2])+'</li>'}).join("")+'</ul>'});
$("r").innerHTML=h}
$("go").onclick=run;
$("ex").onclick=function(){$("h").value="set-cookie: sessionid=x; Path=/\nset-cookie: __Host-auth=x; Path=/app; Secure; HttpOnly; SameSite=Lax\nset-cookie: tracking=x; SameSite=None\nset-cookie: __Host-Http-sid=x; Path=/; Secure; HttpOnly; SameSite=Strict\nset-cookie: theme=dark; Max-Age=31536000; SameSite=Lax";run()};
})();
</script>'''


CORSCHK = r'''<h1>CORS error checker</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>Describe the request your page makes and paste the response headers your server sends. The checker follows the browser's CORS rules and tells you which one fails: a missing or wrong <code>Access-Control-Allow-Origin</code>, <code>*</code> with credentials, a method or header the preflight does not allow, and so on, with the header to add. It runs only in your browser.</p></div>
<div class="tool">
<label for="o">Your page's origin (where the JavaScript runs)</label>
<input type="text" id="o" spellcheck="false" placeholder="https://app.example.com">
<label for="m">Method</label>
<select id="m"><option>GET</option><option>POST</option><option>PUT</option><option>PATCH</option><option>DELETE</option><option>HEAD</option></select>
<label for="rh">Request headers your code sets (one per line, name: value)</label>
<textarea id="rh" spellcheck="false" style="min-height:80px" placeholder="Content-Type: application/json&#10;Authorization: Bearer ..."></textarea>
<label style="display:block;margin:8px 0"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="cr">Sends cookies or HTTP auth (<code>credentials: "include"</code> or <code>withCredentials = true</code>)</label>
<label for="pf">Response headers of the OPTIONS (preflight) request, if there is one</label>
<textarea id="pf" spellcheck="false" style="min-height:80px" placeholder="HTTP/2 204&#10;access-control-allow-origin: https://app.example.com&#10;access-control-allow-methods: GET, POST, PUT"></textarea>
<label for="ac">Response headers of the actual request</label>
<textarea id="ac" spellcheck="false" style="min-height:80px" placeholder="HTTP/2 200&#10;access-control-allow-origin: https://app.example.com"></textarea>
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Find the problem</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="where">Where to copy the headers from</h2>
<ul><li><b>Chrome DevTools:</b> Network panel, reproduce the error, click the request (and the <code>OPTIONS</code> request just before it, if listed), then copy <b>Response Headers</b>. The Console message names the rule that failed, too.</li>
<li><b>Command line</b> (your own API): <code>curl -si -X OPTIONS https://api.example.com/items -H "Origin: https://app.example.com" -H "Access-Control-Request-Method: PUT" -H "Access-Control-Request-Headers: content-type"</code></li></ul>
<h2 id="rules">The rules it checks</h2>
<ul><li><b>Preflight or not:</b> a request skips the preflight only if its method is GET, HEAD or POST, it sets only safelisted headers (Accept, Accept-Language, Content-Language, Content-Type, Range), and Content-Type is <code>application/x-www-form-urlencoded</code>, <code>multipart/form-data</code> or <code>text/plain</code>. <code>application/json</code> needs a preflight.</li>
<li><b>Allow-Origin:</b> one value, either <code>*</code> or the page's exact origin. <code>null</code> should not be used.</li>
<li><b>With credentials:</b> no <code>*</code> in Allow-Origin, Allow-Headers, Allow-Methods or Expose-Headers, and <code>Access-Control-Allow-Credentials: true</code> on both responses.</li>
<li><b>Authorization</b> is never covered by <code>Access-Control-Allow-Headers: *</code>; list it by name.</li>
<li>If the server picks the origin per request, it should send <code>Vary: Origin</code> so caches keep the answers apart.</li></ul>
<p>More on each header: <a href="BASE/cors-response-headers-that-matter/">CORS response headers that matter</a>. To try header changes in your own browser while you fix the server, an extension like Honest Headers can add them locally.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Anyone trying to read another site's data from their page. CORS is set by the server that owns the data; only that server can allow your origin.</li>
<li>Errors that are not CORS: mixed content, a blocked request in the Network panel with no response, or a Content-Security-Policy <code>connect-src</code> block. Check the Console message first.</li></ul>
<h2 id="sources">Sources (checked 2026-12-27)</h2>
<ul><li>MDN, Cross-Origin Resource Sharing (CORS) guide: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS">https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS</a></li>
<li>MDN, Access-Control-Allow-Origin: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Origin">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Origin</a></li>
<li>MDN, Access-Control-Allow-Headers: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Headers">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Access-Control-Allow-Headers</a></li>
</ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var SAFE=["accept","accept-language","content-language","content-type","range"],CT=["application/x-www-form-urlencoded","multipart/form-data","text/plain"];
function hdrs(t){var o={st:null,h:{}};t.split(/\r?\n/).forEach(function(l){var m=/^\s*HTTP\/[\d.]+\s+(\d{3})/i.exec(l);if(m){o.st=+m[1];return}var i=l.indexOf(":");if(i>0){var k=l.slice(0,i).trim().toLowerCase(),v=l.slice(i+1).trim();(o.h[k]=o.h[k]||[]).push(v)}});return o}
function list(v){return v?v.join(",").split(",").map(function(s){return s.trim().toLowerCase()}).filter(Boolean):[]}
function acao(r,origin,cred,w,label){var v=r.h["access-control-allow-origin"];
if(!v){w.push(["ng",label+": no Access-Control-Allow-Origin","Add Access-Control-Allow-Origin: "+(cred?origin:"* (or "+origin+")")]);return false}
if(v.length>1||/,|\s/.test(v[0].trim())){w.push(["ng",label+": Allow-Origin has more than one value ("+v.join(", ")+")","Send exactly one origin: the one in the request's Origin header."]);return false}
var a=v[0].trim();if(a==="null"){w.push(["ng",label+": Access-Control-Allow-Origin: null","MDN says not to use null. Send "+origin+"."]);return false}
if(a==="*"){if(cred){w.push(["ng",label+": Allow-Origin is * but the request sends credentials","With credentials the browser rejects *. Send "+origin+" and Vary: Origin."]);return false}w.push(["ok",label+": Allow-Origin *","Fine without credentials."]);return true}
if(a.replace(/\/$/,"")!==origin){w.push(["ng",label+": Allow-Origin is "+a+", the page is "+origin,"It must match exactly: scheme, host and port, no path."]);return false}
if(/\/$/.test(a)){w.push(["ng",label+": Allow-Origin ends with /","An origin has no path or trailing slash. Send "+origin+"."]);return false}
w.push(["ok",label+": Allow-Origin "+a,"Matches."]);if(!list(r.h["vary"]).some(function(x){return x==="origin"||x==="*"}))w.push(["info",label+": no Vary: Origin","Add it if the server picks the origin per request, so caches keep answers apart."]);return true}
function credchk(r,w,label){var v=(r.h["access-control-allow-credentials"]||[])[0];if(v!=="true"){w.push(["ng",label+": no Access-Control-Allow-Credentials: true","Required when the request sends cookies or HTTP auth."+(v?" The value must be exactly true.":"")]);return false}return true}
function run(){var origin=$("o").value.trim().replace(/\/$/,""),m=$("m").value,cred=$("cr").checked,w=[],need=[],ct=null;
if(!/^https?:\/\/[^\/\s]+$/.test(origin)){$("r").innerHTML='<p class="score">Enter the origin like https://app.example.com (no path).</p>';return}
$("rh").value.split(/\r?\n/).forEach(function(l){var i=l.indexOf(":");if(i<1)return;var k=l.slice(0,i).trim().toLowerCase(),v=l.slice(i+1).trim();if(k==="content-type"){ct=v.split(";")[0].trim().toLowerCase();if(CT.indexOf(ct)<0)need.push(k)}else if(SAFE.indexOf(k)<0)need.push(k)});
var simpleM=["GET","HEAD","POST"].indexOf(m)>=0,pre=!simpleM||need.length>0;
var why=[];if(!simpleM)why.push("method "+m);if(need.length)why.push("header"+(need.length>1?"s ":" ")+need.join(", ")+(ct&&need.indexOf("content-type")>=0?" ("+ct+")":""));
w.push(["info",pre?"This request needs a preflight":"No preflight needed",pre?"Because of the "+why.join(" and ")+". The browser sends OPTIONS first.":"It is a simple request, so only the actual response is checked."]);
var pf=hdrs($("pf").value),ac=hdrs($("ac").value);
if(pre){if(!$("pf").value.trim())w.push(["ng","No preflight response pasted","Copy the OPTIONS request's response headers from the Network panel. If there is no OPTIONS response at all, the server may not answer OPTIONS."]);
else{if(pf.st&&(pf.st<200||pf.st>299))w.push(["info","Preflight status "+pf.st,"MDN's preflight examples answer OPTIONS with 204 or 200. Check that OPTIONS is not blocked by a login check or an error page."+(pf.st>=300&&pf.st<400?" Redirects after a preflight fail in some browsers.":"")]);
acao(pf,origin,cred,w,"Preflight");if(cred)credchk(pf,w,"Preflight");
if(!simpleM){var am=list(pf.h["access-control-allow-methods"]);if(am.indexOf(m.toLowerCase())>=0)w.push(["ok","Preflight allows "+m,""]);else if(am.indexOf("*")>=0&&!cred)w.push(["ok","Preflight allows * methods",""]);else w.push(["ng","Preflight does not allow "+m,(am.indexOf("*")>=0?"* is not a wildcard with credentials. ":"")+"Add Access-Control-Allow-Methods: "+(am.filter(function(x){return x!=="*"}).map(function(x){return x.toUpperCase()}).concat(m).join(", "))])}
if(need.length){var ah=list(pf.h["access-control-allow-headers"]),miss=need.filter(function(h){return ah.indexOf(h)<0&&!(ah.indexOf("*")>=0&&!cred&&h!=="authorization")});
if(miss.length)w.push(["ng","Preflight does not allow: "+miss.join(", "),(ah.indexOf("*")>=0?(cred?"* is not a wildcard with credentials. ":"* never covers Authorization. "):"")+"Add Access-Control-Allow-Headers: "+ah.filter(function(x){return x!=="*"}).concat(miss).filter(function(v,i,a){return a.indexOf(v)===i}).join(", ")]);else w.push(["ok","Preflight allows your headers",need.join(", ")])}}}
if($("ac").value.trim()){acao(ac,origin,cred,w,"Response");if(cred)credchk(ac,w,"Response");if(cred&&list(ac.h["access-control-expose-headers"]).indexOf("*")>=0)w.push(["info","Expose-Headers: * with credentials","It is not a wildcard with credentials. List the headers your code reads."])}
else w.push(["info","No actual response pasted","Paste it too: it needs Access-Control-Allow-Origin as well."]);
var ng=w.filter(function(x){return x[0]==="ng"}).length;
$("r").innerHTML='<p class="score">'+(ng?ng+" rule"+(ng>1?"s":"")+" failing":"No CORS problem found in these headers")+'</p><ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ok"?"✓ ":x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>'}
$("go").onclick=run;
$("ex").onclick=function(){$("o").value="https://app.example.com";$("m").value="PUT";$("rh").value="Content-Type: application/json\nAuthorization: Bearer x";$("cr").checked=true;
$("pf").value="HTTP/2 204\naccess-control-allow-origin: *\naccess-control-allow-methods: GET, POST\naccess-control-allow-headers: *";$("ac").value="HTTP/2 200\naccess-control-allow-origin: *";run()};
})();
</script>'''


ROBOTS_BM = ("javascript:(function(){var u=location.origin+'/robots.txt';fetch(u,{cache:'no-store'}).then(function(r){return r.text().then(function(t){"
             "window.open('https://honestheaders.github.io/honest-guide/en/tools/robots-txt-tester/#r='+encodeURIComponent(JSON.stringify({u:u,st:r.status,t:t.slice(0,8000),p:location.pathname+location.search})))})})"
             ".catch(function(e){alert('Could not read '+u+': '+e)})})()")

ROBOTS = r'''<h1>robots.txt tester</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>Paste a robots.txt, a crawler name and some paths. For each path you see allowed or blocked, which group applied, and the exact rule that decided it. It follows RFC 9309 and Google's documented rules: the longest matching rule wins, and on a tie Allow wins. It runs only in your browser.</p></div>
<div class="tool">
<label for="t">robots.txt</label>
<textarea id="t" spellcheck="false" placeholder="User-agent: *&#10;Disallow: /admin/&#10;Allow: /admin/help"></textarea>
<label for="ua">Crawler name (the product token, for example Googlebot, Bingbot, or your own scraper's name)</label>
<input type="text" id="ua" spellcheck="false" value="Googlebot">
<label for="p">Paths to test, one per line (start with /; a full URL also works)</label>
<textarea id="p" spellcheck="false" style="min-height:90px" placeholder="/&#10;/admin/&#10;/admin/help&#10;/search?q=shoes"></textarea>
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Test paths</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">Load your own site's robots.txt</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Test my robots.txt</a></li>
<li>Open a page of your site and click it. It reads <code>/robots.txt</code> from that site, opens this tester with the file, and adds the page you were on as the first path to test. The file travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<h2 id="rules">How the decision is made</h2>
<ol><li><b>Pick the group.</b> The crawler name is matched without regard to case. All groups with that name are combined. If none matches, the <code>User-agent: *</code> group is used; specific groups and <code>*</code> are not merged. With no matching group at all, everything is allowed.</li>
<li><b>Pick the rule.</b> Among the group's Allow and Disallow rules that match the start of the path, the one with the longest path wins. If an Allow and a Disallow are equally long, Allow wins.</li>
<li><b>Wildcards.</b> <code>*</code> matches any run of characters; <code>$</code> at the end means the path must end there. Paths are case-sensitive. An empty <code>Disallow:</code> blocks nothing. <code>/robots.txt</code> itself is always allowed.</li></ol>
<p>Scraping a site for data? Check its robots.txt and terms first. Our free <a href="BASE/tools/xpath-tester/">XPath tester</a> helps you pick only the rows you need.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Anyone using robots.txt to hide pages. RFC 9309 says the rules are not access authorization, and listing a path makes it public. Google may still index a blocked URL (without its content). Use a login or <code>noindex</code> instead.</li>
<li>Exact Google percent-encoding and non-ASCII paths: this tester compares paths as you type them. Encode non-ASCII characters (<code>%E6%97%A5</code>) in both the file and the paths for the same result.</li></ul>
<h2 id="sources">Sources (checked 2026-12-28)</h2>
<ul><li>RFC 9309, Robots Exclusion Protocol: <a href="https://www.rfc-editor.org/rfc/rfc9309">https://www.rfc-editor.org/rfc/rfc9309</a></li>
<li>Google Search Central, How Google interprets the robots.txt specification: <a href="https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt">https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function parse(txt){var groups=[],cur=null,lastUA=false,skipped=0;txt.slice(0,512000).split(/\r\n|\r|\n/).forEach(function(line,i){var l=line.replace(/#.*$/,"").trim();if(!l)return;var m=/^([A-Za-z-]+)\s*:\s*(.*)$/.exec(l);if(!m){skipped++;return}
var k=m[1].toLowerCase(),v=m[2].trim();if(k==="user-agent"){if(!cur||!lastUA){cur={ua:[],rules:[]};groups.push(cur)}cur.ua.push(v.toLowerCase());lastUA=true}
else if(k==="allow"||k==="disallow"){lastUA=false;if(cur)cur.rules.push({allow:k==="allow",path:v,line:i+1,text:line.trim()})}else{if(k!=="sitemap")skipped++}});return{groups:groups,skipped:skipped}}
function rx(p){var end=/\$$/.test(p);if(end)p=p.slice(0,-1);return new RegExp("^"+p.split("*").map(function(s){return s.replace(/[.+?^${}()|[\]\\]/g,"\\$&")}).join(".*")+(end?"$":""))}
function decide(rules,path){if(path==="/robots.txt")return{allow:true,why:"/robots.txt is always allowed."};var best=null;
rules.forEach(function(r){if(r.path==="")return;if(!rx(r.path).test(path))return;var len=r.path.length;if(!best||len>best.path.length||(len===best.path.length&&r.allow&&!best.allow))best=r});
return best?{allow:best.allow,rule:best}:{allow:true,why:"No rule matches this path."}}
function run(){var P=parse($("t").value),ua=$("ua").value.trim().toLowerCase()||"*",G=P.groups.filter(function(g){return g.ua.indexOf(ua)>=0}),label;
if(G.length)label='User-agent: '+esc(ua)+(G.length>1?' ('+G.length+' groups combined)':'');else{G=P.groups.filter(function(g){return g.ua.indexOf("*")>=0});label=G.length?'User-agent: * (no group named '+esc(ua)+')':'none'}
var rules=[].concat.apply([],G.map(function(g){return g.rules})),paths=$("p").value.split(/\r?\n/).map(function(s){s=s.trim();var m=/^https?:\/\/[^\/]+(.*)$/i.exec(s);if(m)s=m[1]||"/";return s}).filter(Boolean);
if(!paths.length)paths=["/"];
var h='<p class="score">Group used: '+(label==="none"?'none (no matching group, so everything is allowed)':label)+'</p><ul class="res">';
paths.slice(0,50).forEach(function(p){if(p.charAt(0)!=="/"){h+='<li class="info"><b>△ '+esc(p)+'</b>Paths start with /.</li>';return}var d=decide(rules,p);
h+='<li class="'+(d.allow?'ok':'ng')+'"><b>'+(d.allow?'✓ Allowed: ':'✕ Blocked: ')+'<code>'+esc(p)+'</code></b>'+(d.rule?'Line '+d.rule.line+': <code>'+esc(d.rule.text)+'</code>':esc(d.why))+'</li>'});
h+='</ul>';if(P.skipped)h+='<p class="note">'+P.skipped+' line'+(P.skipped>1?'s were':' was')+' not a user-agent, allow, disallow or sitemap line and '+(P.skipped>1?'were':'was')+' ignored, as Google does.</p>';
if(rules.some(function(r){return r.path===""}))h+='<p class="note">An empty Disallow: blocks nothing.</p>';
$("r").innerHTML=h}
$("go").onclick=run;
$("ex").onclick=function(){$("t").value="User-agent: *\nDisallow: /admin/\nAllow: /admin/help\nDisallow: /*.pdf$\nDisallow: /search\n\nUser-agent: ExampleBot\nDisallow: /\n\nSitemap: https://example.com/sitemap.xml";$("ua").value="Googlebot";$("p").value="/\n/admin/settings\n/admin/help\n/files/guide.pdf\n/files/guide.pdf?v=2\n/search?q=shoes\n/robots.txt";run()};
if(location.hash.indexOf("#r=")===0){try{var m=JSON.parse(decodeURIComponent(location.hash.slice(3)));history.replaceState(null,"",location.pathname);
if(m.st>=400&&m.st<500){$("r").innerHTML='<p class="score">'+esc(m.u)+' answered HTTP '+esc(String(m.st))+'.</p><p class="note">Google treats a 4xx (except 429) as no robots.txt: no crawl restrictions.</p>'}
else if(m.st>=500||m.st===429){$("r").innerHTML='<p class="score">'+esc(m.u)+' answered HTTP '+esc(String(m.st))+'.</p><p class="note">RFC 9309 says crawlers must assume everything is disallowed while robots.txt returns a server error. Google pauses crawling and uses its last copy for a while.</p>'}
else{$("t").value=m.t;$("p").value=(m.p||"/")+"\n/";run()}$("r").scrollIntoView()}catch(e){$("r").innerHTML='<p class="score">Could not read the file from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(ROBOTS_BM, quote=True))


PP = r'''<h1>Permissions-Policy builder</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>To turn off browser features your site never uses, send for example <code>Permissions-Policy: camera=(), microphone=(), geolocation=()</code>. <code>()</code> turns a feature off for your pages and every iframe; <code>self</code> keeps it for your own origin only. Pick a setting for each feature below to get the header and the lines for nginx, Apache and PHP, or paste your current header to check it. It runs only in your browser.</p></div>
<div class="tool">
<p style="margin:0 0 6px"><b>Set each feature</b> (leave "Not set" for features you have not decided on)</p>
<div id="feats"></div>
<label for="org">Other origins for "Me + these origins" (space-separated, for example a payment or video provider)</label>
<input type="text" id="org" spellcheck="false" placeholder="https://pay.example.com https://www.youtube.com">
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Build the header</button><button class="btn ghost" id="ex" type="button">Turn off what most sites never use</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="check">Check a header you already send</h2>
<div class="tool"><label for="p">Permissions-Policy value</label><input type="text" id="p" spellcheck="false" placeholder="camera=(), geolocation=(self &quot;https://maps.example.com&quot;)">
<div class="row" style="margin-top:10px"><button class="btn" id="ck" type="button">Check it</button></div></div>
<div id="r2" aria-live="polite"></div>
<p>To read the headers your site sends now, use the <a href="BASE/tools/security-headers-checker/">security headers checker</a> (it has a one-click bookmark).</p>
<h2 id="syntax">The syntax in short</h2>
<ul><li><code>feature=()</code>: off for your page and all iframes. <code>feature=*</code>: on everywhere. <code>feature=self</code>: your origin only. <code>feature=(self "https://a.example.com")</code>: your origin and that one.</li>
<li>Origins are in double quotes and separated by spaces; features are separated by commas. <code>*</code> and <code>()</code> must stand alone.</li>
<li><code>"https://*.example.com"</code> does not match <code>https://example.com</code> itself.</li>
<li>Turning a feature off is one-way: an iframe's <code>allow</code> attribute cannot turn it back on. To give an iframe a feature, the header must include that origin, and the iframe must ask for it, for example <code>&lt;iframe src="https://maps.example.com" allow="geolocation"&gt;</code>.</li>
<li>The old <code>Feature-Policy</code> header used a different syntax (<code>camera 'none'</code>). Permissions-Policy replaces it; the iframe <code>allow</code> syntax stayed the same.</li></ul>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Sites whose pages or embedded widgets do use the camera, microphone, location or payments: choose "Only my site" or add the widget's origin, and test the page after the change.</li>
<li>Browsers without support. MDN marks the header as experimental with limited availability, so treat it as an extra layer, not your only protection.</li></ul>
<h2 id="sources">Sources (checked 2026-12-29)</h2>
<ul><li>MDN, Permissions-Policy header (syntax, allowlists, directive list): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy</a></li>
<li>MDN, Permissions Policy guide (iframes, inheritance, Feature-Policy): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Permissions_Policy">https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Permissions_Policy</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var F=[["camera","Camera"],["microphone","Microphone"],["geolocation","Location"],["display-capture","Screen capture"],["payment","Payment Request"],["usb","USB devices"],["serial","Serial ports"],["hid","HID devices"],["bluetooth","Bluetooth"],["midi","MIDI"],["accelerometer","Accelerometer"],["gyroscope","Gyroscope"],["magnetometer","Magnetometer"],["xr-spatial-tracking","VR/AR"],["browsing-topics","Topics API (ads interests)"],["publickey-credentials-get","Passkeys / WebAuthn sign-in"],["fullscreen","Fullscreen"],["autoplay","Autoplay"],["picture-in-picture","Picture-in-picture"],["clipboard-read","Clipboard read"],["clipboard-write","Clipboard write"],["screen-wake-lock","Keep screen on"],["web-share","Web Share"],["encrypted-media","Encrypted media (DRM video)"]];
var KNOWN="accelerometer ambient-light-sensor aria-notify attribution-reporting autoplay bluetooth browsing-topics camera captured-surface-control ch-ua-high-entropy-values clipboard-read clipboard-write compute-pressure cross-origin-isolated deferred-fetch deferred-fetch-minimal display-capture encrypted-media fullscreen gamepad geolocation gyroscope hid identity-credentials-get idle-detection language-detector language-model local-fonts local-network local-network-access loopback-network magnetometer microphone midi on-device-speech-recognition otp-credentials payment picture-in-picture private-state-token-issuance private-state-token-redemption publickey-credentials-create publickey-credentials-get screen-wake-lock serial speaker-selection storage-access summarizer translator unload usb web-app-installation web-share window-management xr-spatial-tracking".split(" ");
$("feats").innerHTML=F.map(function(f){return '<label for="f-'+f[0]+'" style="display:block;margin-top:8px">'+f[1]+' (<code>'+f[0]+'</code>)</label><select id="f-'+f[0]+'"><option value="">Not set</option><option value="()">Off: ()</option><option value="self">Only my site: self</option><option value="list">Me + these origins</option></select>'}).join("");
function origins(w){return $("org").value.trim().split(/\s+/).filter(Boolean).filter(function(o){var ok=/^https?:\/\/(\*\.)?[A-Za-z0-9.-]+(:\d+)?$/.test(o.replace(/\/$/,""));if(!ok)w.push(["ng","Origin "+o,"Use scheme and host only, like https://pay.example.com (no path)."]);return ok}).map(function(o){return '"'+o.replace(/\/$/,"")+'"'})}
function build(){var w=[],parts=[],os=null;F.forEach(function(f){var v=$("f-"+f[0]).value;if(!v)return;if(v==="list"){if(os===null)os=origins(w);parts.push(f[0]+"=("+["self"].concat(os).join(" ")+")");if(!os.length)w.push(["info",f[0]+": no origins entered","Same as self. Add origins in the box above."])}else parts.push(f[0]+"="+v)});
if(!parts.length){$("r").innerHTML='<p class="score">Choose a setting for at least one feature.</p>';return}
var val=parts.join(", "),h='<p class="score">Your header</p><pre id="o1">Permissions-Policy: '+esc(val)+'</pre><button class="btn ghost cpb" data-t="o1" type="button">Copy</button>';
var ng='add_header Permissions-Policy \''+val+'\' always;',ap='Header always set Permissions-Policy \''+val+'\'',ph="header('Permissions-Policy: "+val.replace(/'/g,"\\'")+"');";
h+='<pre id="o2"># nginx (server block)\n'+esc(ng)+'\n\n# Apache (mod_headers)\n'+esc(ap)+'\n\n# PHP (before any output)\n'+esc(ph)+'</pre><button class="btn ghost cpb" data-t="o2" type="button">Copy</button>';
if(/=\(self "/.test(val))h+='<p class="note">An iframe from one of those origins also needs <code>allow="feature"</code> on the iframe tag to get the feature.</p>';
if(w.length)h+='<ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>';
h+='<p class="note">After adding it, open your pages and test anything that uses these features (maps, video, sign-in, payments).</p>';
$("r").innerHTML=h;document.querySelectorAll("#r .cpb").forEach(function(b){b.onclick=function(){navigator.clipboard.writeText($(b.getAttribute("data-t")).textContent).then(function(){b.textContent="Copied"})}})}
function check(){var v=$("p").value.trim().replace(/^permissions-policy\s*:\s*/i,""),w=[],seen={};if(!v){$("r2").innerHTML='<p class="score">Paste the value first.</p>';return}
if(/'none'|'self'|;/.test(v)&&!/=/.test(v.split(/[;,]/)[0]))w.push(["ng","This looks like the old Feature-Policy syntax","Permissions-Policy uses camera=() and commas, not camera 'none' and semicolons."]);
else v.split(",").forEach(function(e){e=e.trim();if(!e)return;var m=/^([a-z0-9-]+)\s*=\s*(.*)$/i.exec(e);if(!m){w.push(["ng","Cannot read: "+e,"Each entry is feature=allowlist, separated by commas."]);return}
var k=m[1].toLowerCase(),a=m[2].trim();if(seen[k])w.push(["info",k+" appears twice","Keep one entry per feature."]);seen[k]=1;
if(KNOWN.indexOf(k)<0)w.push(["info","Unknown feature: "+k,k==="interest-cohort"?"interest-cohort (FLoC) is not in MDN's current list. Remove it or use browsing-topics.":"Not in MDN's list. Check the spelling."]);
if(a==="*"||a==="()"||a==="self"){w.push(["ok",k+"="+a,a==="()"?"Off everywhere.":a==="self"?"Your origin only.":"On for every origin, iframes included."]);return}
if(!/^\(.*\)$/.test(a)&&!/^"[^"]+"$/.test(a)){w.push(["ng",k+"="+a,"Wrap several values in parentheses and quote origins: (self \"https://a.example.com\")."]);return}
var items=a.replace(/^\(|\)$/g,"").trim().split(/\s+/).filter(Boolean);if(items.indexOf("*")>=0&&items.length>1)w.push(["ng",k+": * with other values","* must stand alone."]);
items.forEach(function(x){if(x!=="self"&&x!=="src"&&x!=="*"&&!/^"https?:\/\/[^"\s]+"$/.test(x))w.push(["ng",k+": "+x,"Origins need double quotes, like \"https://a.example.com\"."]);if(x==="src")w.push(["info",k+": src","src is only used in the iframe allow attribute."])});
if(!w.some(function(y){return y[1].indexOf(k)===0&&y[0]==="ng"}))w.push(["ok",k+"="+a,"Allowed for the listed origins."])});
if(seen.camera===undefined&&seen.microphone===undefined&&seen.geolocation===undefined&&w.every(function(x){return x[0]!=="ng"}))w.push(["info","camera, microphone and geolocation are not set","If your site does not use them, add camera=(), microphone=(), geolocation=()."]);
var n=w.filter(function(x){return x[0]==="ng"}).length;$("r2").innerHTML='<p class="score">'+(n?n+" problem"+(n>1?"s":""):"No syntax problems found")+'</p><ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ok"?"✓ ":x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>'}
$("go").onclick=build;$("ck").onclick=check;
$("ex").onclick=function(){["camera","microphone","geolocation","display-capture","payment","usb","serial","hid","bluetooth","midi","accelerometer","gyroscope","magnetometer","xr-spatial-tracking","browsing-topics"].forEach(function(k){$("f-"+k).value="()"});build()};
})();
</script>'''


REF_BM = ("javascript:(function(){fetch(location.href,{cache:'no-store'}).then(function(r){var m=document.querySelector('meta[name=referrer]');"
           "window.open('https://honestheaders.github.io/honest-guide/en/tools/referrer-policy-picker/#p='+encodeURIComponent(JSON.stringify({u:location.origin+location.pathname,h:r.headers.get('referrer-policy')||'',m:m?m.getAttribute('content'):''})))})"
           ".catch(function(e){alert('Could not read this page\\'s headers: '+e)})})()")

REF = r'''<h1>Referrer-Policy picker</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>The <code>Referrer-Policy</code> header decides how much of your page's address other sites see when a visitor clicks a link or your page loads something. With no header, browsers use <code>strict-origin-when-cross-origin</code>: the full address inside your site, only <code>https://your-site/</code> to other HTTPS sites, and nothing to plain HTTP. Enter one of your page addresses and pick a policy to see exactly what each destination receives. It runs only in your browser.</p></div>
<div class="tool">
<label for="u">One of your page addresses (try one with a query string)</label>
<input type="text" id="u" spellcheck="false" value="https://your-site.example/account/orders?id=12345">
<label for="pol">Policy</label>
<select id="pol"><option value="">Not set (browser default)</option><option>no-referrer</option><option>no-referrer-when-downgrade</option><option>origin</option><option>origin-when-cross-origin</option><option>same-origin</option><option>strict-origin</option><option selected>strict-origin-when-cross-origin</option><option>unsafe-url</option></select>
<label for="hv">Or paste a header value (several values separated by commas are allowed)</label>
<input type="text" id="hv" spellcheck="false" placeholder="no-referrer, strict-origin-when-cross-origin">
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Show what is sent</button><button class="btn ghost" id="cmp" type="button">Compare all policies</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">See which policy your page uses now</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Check my Referrer-Policy</a></li>
<li>Open a page of your site and click it. It reads the <code>Referrer-Policy</code> header and any <code>&lt;meta name="referrer"&gt;</code> tag of that page and opens this tool with them. The page address (without its query string) travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<h2 id="choose">Which one to choose</h2>
<ul><li><b>Most sites:</b> <code>strict-origin-when-cross-origin</code>, the default. Sending it explicitly keeps it the same in every browser.</li>
<li><b>Addresses that contain private data</b> (order numbers, reset tokens, search terms): <code>same-origin</code> or <code>no-referrer</code>, so other sites see nothing. Better still, keep such data out of URLs.</li>
<li><b>Avoid</b> <code>unsafe-url</code>: MDN warns it leaks the full address, query string included, even to insecure sites.</li>
<li>One link or image only: use the <code>referrerpolicy</code> attribute on <code>&lt;a&gt;</code>, <code>&lt;img&gt;</code>, <code>&lt;iframe&gt;</code>, <code>&lt;script&gt;</code> or <code>&lt;link&gt;</code>, or <code>rel="noreferrer"</code> on a link.</li></ul>
<p>All the headers worth sending, in one list: <a href="BASE/security-headers-checklist/">Security headers checklist</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Sites whose partners need the full referring address (some affiliate or analytics setups). A stricter policy changes what they receive; agree with them first.</li>
<li>It shows the browser rules, not what a particular analytics tool reports.</li></ul>
<h2 id="sources">Sources (checked 2026-12-30)</h2>
<ul><li>MDN, Referrer-Policy (directives, default, examples, fallback values, other ways to set it): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var POL=["no-referrer","no-referrer-when-downgrade","origin","origin-when-cross-origin","same-origin","strict-origin","strict-origin-when-cross-origin","unsafe-url"],DEF="strict-origin-when-cross-origin";
function sent(p,F,T){var same=F.origin===T.origin,down=F.protocol==="https:"&&T.protocol==="http:",full=F.origin+F.pathname+F.search,org=F.origin+"/";
switch(p){case"no-referrer":return null;case"no-referrer-when-downgrade":return down?null:full;case"origin":return org;case"origin-when-cross-origin":return same?full:org;
case"same-origin":return same?full:null;case"strict-origin":return down?null:org;case"unsafe-url":return full;default:return same?full:(down?null:org)}}
function dests(F){return[["A page on your own site",new URL("/other-page",F)],["Another HTTPS site",new URL("https://other-site.example/")],["A plain HTTP site",new URL("http://old-site.example/")]]}
function effective(){var hv=$("hv").value.trim();if(!hv)return{p:$("pol").value||DEF,note:$("pol").value?"":"No policy set, so the browser default is used."};
var vals=hv.replace(/^referrer-policy\s*:\s*/i,"").split(",").map(function(s){return s.trim().toLowerCase()}).filter(Boolean),known=vals.filter(function(v){return POL.indexOf(v)>=0}),bad=vals.filter(function(v){return POL.indexOf(v)<0});
var n=bad.length?'Not a policy, ignored: '+bad.join(", ")+'. ':'';if(!known.length)return{p:DEF,note:n+"No valid value, so the browser default is used."};
return{p:known[known.length-1],note:n+(known.length>1?"With several values the browser uses the last one it supports: "+known[known.length-1]+".":"")}}
function cell(v){return v===null?'<i>nothing</i>':'<code>'+esc(v)+'</code>'}
function show(extra){var F;try{F=new URL($("u").value.trim())}catch(e){$("r").innerHTML='<p class="score">Enter a full address starting with https://</p>';return}
var e=effective(),D=dests(F),h=(extra||"")+'<p class="score">'+esc(e.p)+(e.p===DEF?' (the default)':'')+'</p>'+(e.note?'<p class="note">'+esc(e.note)+'</p>':'');
h+='<table><tr><th>Destination</th><th>Referer it receives</th></tr>'+D.map(function(d){return '<tr><td>'+d[0]+'</td><td>'+cell(sent(e.p,F,d[1]))+'</td></tr>'}).join("")+'</table>';
var leak=F.search&&sent(e.p,F,D[1][1])===F.origin+F.pathname+F.search;
if(leak)h+='<ul class="res"><li class="ng"><b>✕ Other sites see the full address, query string included</b>Choose strict-origin-when-cross-origin, same-origin or no-referrer.</li></ul>';
else if(e.p==="unsafe-url"||e.p==="no-referrer-when-downgrade")h+='<ul class="res"><li class="ng"><b>✕ Other sites see the full path</b>Paths can contain private information. Choose strict-origin-when-cross-origin or stricter.</li></ul>';
h+='<pre id="o1">Referrer-Policy: '+esc(e.p)+'</pre><button class="btn ghost" id="cp" type="button">Copy</button><p class="note">Or for the whole page in HTML: <code>&lt;meta name="referrer" content="'+esc(e.p)+'"&gt;</code></p>';
$("r").innerHTML=h;$("cp").onclick=function(){navigator.clipboard.writeText($("o1").textContent).then(function(){$("cp").textContent="Copied"})}}
function compare(){var F;try{F=new URL($("u").value.trim())}catch(e){return show()}var D=dests(F);
$("r").innerHTML='<p class="score">Every policy for '+esc(F.origin+F.pathname+F.search)+'</p><table><tr><th>Policy</th><th>Own site</th><th>Other HTTPS</th><th>HTTP site</th></tr>'+POL.map(function(p){return '<tr><td><code>'+p+'</code>'+(p===DEF?' (default)':'')+'</td>'+D.map(function(d){var v=sent(p,F,d[1]);return '<td>'+(v===null?'—':v===F.origin+"/"?'origin':'full')+'</td>'}).join("")+'</tr>'}).join("")+'</table><p class="note">full = address with path and query string; origin = '+esc(F.origin)+'/ only; — = nothing.</p>'}
$("go").onclick=function(){show()};$("cmp").onclick=compare;$("pol").onchange=function(){$("hv").value="";show()};
if(location.hash.indexOf("#p=")===0){try{var m=JSON.parse(decodeURIComponent(location.hash.slice(3)));history.replaceState(null,"",location.pathname);if(m.u)$("u").value=m.u;$("hv").value=m.h||m.m||"";
show('<p class="note">Your page sends '+(m.h?'the header <code>Referrer-Policy: '+esc(m.h)+'</code>':'no Referrer-Policy header')+(m.m?' and a meta tag with <code>'+esc(m.m)+'</code>':'')+'.'+'</p>');$("r").scrollIntoView()}catch(e){$("r").innerHTML='<p class="score">Could not read the bookmark data.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(REF_BM, quote=True))


CACHE_BM = ("javascript:(function(){fetch(location.href,{cache:'no-store',credentials:'same-origin'}).then(function(r){var t='Checked: '+location.origin+location.pathname+'\\n';r.headers.forEach(function(v,k){t+=k+': '+v+'\\n'});"
             "window.open('https://honestheaders.github.io/honest-guide/en/tools/cache-control-checker/#h='+encodeURIComponent(t))})"
             ".catch(function(e){alert('Could not read this page\\'s headers: '+e)})})()")

CACHE = r'''<h1>Cache-Control checker for logged-in pages</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>A page that shows one person's data should send <code>Cache-Control: private</code> (only the browser may keep it) or <code>Cache-Control: no-store</code> (nobody keeps it). Without one of them, a CDN or proxy may store the page and show it to the next visitor. Paste the response headers of a logged-in page, or click the bookmark on it, to see whether shared caches may store it. It runs only in your browser.</p></div>
<div class="tool"><label for="h">Response headers of the page</label>
<textarea id="h" spellcheck="false" placeholder="HTTP/2 200&#10;cache-control: max-age=600&#10;set-cookie: session=..."></textarea>
<label style="display:block;margin:8px 0"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="pv" checked>This page shows personal data (account, orders, messages, anything after login)</label>
<label style="display:block;margin:8px 0"><input style="display:inline;width:auto;margin:0 8px 0 0" type="checkbox" id="au">The request carried an <code>Authorization</code> header (API with a token)</label>
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Check caching</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">Check a logged-in page of your own site</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Check my caching</a></li>
<li>Log in to your site, open a page with your own data, and click it. It reads the headers of that page and opens this checker with them. They travel after the <code>#</code>, which browsers do not send to any server. <code>Set-Cookie</code> lines cannot be read this way; paste them from DevTools if you want them checked.</li></ol>
<h2 id="mean">What the directives mean</h2>
<table><tr><th>Directive</th><th>Meaning</th></tr>
<tr><td><code>no-store</code></td><td>No cache, private or shared, should store the response.</td></tr>
<tr><td><code>private</code></td><td>Only a private cache (the browser) may store it.</td></tr>
<tr><td><code>no-cache</code></td><td>Caches may store it but must check with your server before each reuse. It does not mean "don't cache".</td></tr>
<tr><td><code>public</code></td><td>A shared cache may store it, even for requests with <code>Authorization</code>.</td></tr>
<tr><td><code>max-age=N</code> / <code>s-maxage=N</code></td><td>Fresh for N seconds; <code>s-maxage</code> applies to shared caches only.</td></tr></table>
<p>No <code>Cache-Control</code> at all is not safe either: MDN notes responses can still be stored and reused by heuristic caching, so every response should say what it wants. A cookie on the response does not make it private.</p>
<p>The rest of your headers: <a href="BASE/tools/security-headers-checker/">security headers checker</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Public pages, images and scripts that look the same for everyone. Those should be cached; this checker is about personal pages.</li>
<li>It reads the headers your server sends. A CDN rule that overrides them (some CDNs can cache everything regardless) is set in the CDN's own settings; check those too.</li></ul>
<h2 id="sources">Sources (checked 2026-12-31)</h2>
<ul><li>MDN, Cache-Control (directives, personalized content, Authorization, preventing storing): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control</a></li>
<li>MDN, HTTP caching guide (private and shared caches, heuristic caching, cookies): <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching">https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function run(){var t=$("h").value,pv=$("pv").checked,au=$("au").checked,H={},w=[];
t.split(/\r?\n/).forEach(function(l){var i=l.indexOf(":");if(i>0&&!/^\s*HTTP\//i.test(l)&&!/^Checked/.test(l)){var k=l.slice(0,i).trim().toLowerCase();(H[k]=H[k]||[]).push(l.slice(i+1).trim())}});
if(!Object.keys(H).length){$("r").innerHTML='<p class="score">Paste the response headers first.</p>';return}
var cc=(H["cache-control"]||[]).join(",").toLowerCase(),D={};cc.split(",").forEach(function(d){d=d.trim();if(!d)return;var m=/^([a-z-]+)(?:=\s*"?([^"]*)"?)?$/.exec(d);if(m)D[m[1]]=m[2]===undefined?true:m[2]});
var ns=!!D["no-store"],pr=!!D["private"],pu=!!D["public"],sm="s-maxage" in D,ma="max-age" in D,nc=!!D["no-cache"],ck=!!H["set-cookie"];
var shared=!ns&&!pr&&(pu||sm||ma||!cc||nc||(au&&(D["must-revalidate"]))),why=[];
if(!cc)w.push([pv?"ng":"info","No Cache-Control header",pv?"Caches may still store it by heuristics. Add Cache-Control: private (or no-store).":"Say what you want explicitly, as MDN recommends."]);
if(ns){w.push(["ok","no-store","No cache should store this page."]);var extra=Object.keys(D).filter(function(k){return k!=="no-store"});if(extra.length)w.push(["info","no-store with "+extra.join(", "),"MDN says no-store alone is enough; the others add nothing next to it."])}
else if(pr){w.push(["ok","private","Shared caches (CDN, proxies) must not store it. The browser may keep it"+(ma?" for max-age="+D["max-age"]+" seconds":"")+"."]);if(pv)w.push(["info","On shared computers","The browser still keeps a copy. Use no-store if the page should not stay on the device at all."])}
if(pu)w.push([pv?"ng":"ok","public",pv?"A shared cache may store this personal page and serve it to other visitors. Use private or no-store.":"Shared caches may store it."]);
if(sm&&!pr&&!ns)w.push([pv?"ng":"info","s-maxage="+D["s-maxage"],pv?"Tells shared caches how long to keep it. Remove it from personal pages.":"Freshness for shared caches."]);
if(ma&&!pr&&!ns&&!pu)w.push([pv?"ng":"ok","max-age="+D["max-age"]+" without private",pv?"Without private, a shared cache may store it. Add private, or use no-store.":"Fresh for "+D["max-age"]+" seconds."]);
if(nc&&!pr&&!ns)w.push([pv?"ng":"info","no-cache without private",pv?"no-cache does not mean \u201cdon\u2019t cache\u201d: caches may store the page and revalidate it. Use private or no-store.":"Stored, but checked with the server before each reuse."]);
if(au&&(pu||sm||D["must-revalidate"])&&!pr&&!ns)w.push(["ng","Authorization request with "+[pu?"public":"",sm?"s-maxage":"",D["must-revalidate"]?"must-revalidate":""].filter(Boolean).join(", "),"Responses to Authorization requests are kept out of shared caches unless these directives unlock it. Remove them or add private."]);
if(ck&&!pr&&!ns&&pv)w.push(["ng","Set-Cookie on a response that is not private","A cookie alone does not make the response private. Add Cache-Control: private or no-store."]);
if(H["expires"]&&ma)w.push(["info","Expires and max-age","max-age is preferred when both are present."]);
if(H["pragma"]&&!cc)w.push(["info","Only Pragma: "+H["pragma"][0],"Use Cache-Control; Pragma is the old HTTP/1.0 way."]);
var bad=w.filter(function(x){return x[0]==="ng"}).length;
var h='<p class="score">'+(pv?(bad?"Shared caches may store this personal page":"Shared caches should not store this page"):"How caches treat this page")+'</p>'+(cc?'<p class="note">Cache-Control: <code>'+esc(cc)+'</code></p>':'');
h+='<ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ok"?"✓ ":x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>';
if(pv&&bad)h+='<p class="score">Send this on personal pages</p><pre id="fx">Cache-Control: private, no-cache</pre><p class="note">Or, if the page must not stay in the browser either: <code>Cache-Control: no-store</code>. After changing it, purge any copies your CDN already stored: no-store does not delete responses already in a cache.</p>';
$("r").innerHTML=h}
$("go").onclick=run;
$("ex").onclick=function(){$("h").value="HTTP/2 200\ncontent-type: text/html\ncache-control: public, max-age=600\nset-cookie: session=x; HttpOnly; Secure";$("pv").checked=true;$("au").checked=false;run()};
if(location.hash.indexOf("#h=")===0){try{$("h").value=decodeURIComponent(location.hash.slice(3));history.replaceState(null,"",location.pathname);run();$("r").scrollIntoView()}catch(e){$("r").innerHTML='<p class="score">Could not read the headers from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(CACHE_BM, quote=True))


COOP_BM = ("javascript:(function(){var o=location.origin,E=[];document.querySelectorAll('script[src],img[src],iframe[src],link[rel~=stylesheet][href],video[src],audio[src],source[src]').forEach(function(e){var u=e.src||e.href;try{var x=new URL(u,location.href);if(/^https?:/.test(x.protocol)&&x.origin!==o&&E.length<40)E.push([e.tagName.toLowerCase(),x.href.slice(0,160),e.hasAttribute('crossorigin')?1:0])}catch(_){}});"
            "fetch(location.href,{cache:'no-store',credentials:'same-origin'}).then(function(r){var h='';['cross-origin-opener-policy','cross-origin-embedder-policy','permissions-policy'].forEach(function(k){var v=r.headers.get(k);if(v!==null)h+=k+': '+v+'\\n'});"
            "window.open('https://honestheaders.github.io/honest-guide/en/tools/coop-coep-checker/#x='+encodeURIComponent(JSON.stringify({u:o+location.pathname,h:h,i:window.crossOriginIsolated===true,e:E})))})"
            ".catch(function(e){alert('Could not read this page\\'s headers: '+e)})})()")

COOP = r'''<h1>COOP/COEP checker (cross-origin isolation)</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>A page is cross-origin isolated only when it sends both <code>Cross-Origin-Opener-Policy: same-origin</code> and <code>Cross-Origin-Embedder-Policy: require-corp</code> (or <code>credentialless</code>). Only then can it use <code>SharedArrayBuffer</code>. Paste your page's response headers to see whether it is isolated and what may break, or click the bookmark on your own page to also list the cross-origin files it embeds. It runs only in your browser.</p></div>
<div class="tool"><label for="h">Response headers of your page</label>
<textarea id="h" spellcheck="false" placeholder="cross-origin-opener-policy: same-origin&#10;cross-origin-embedder-policy: require-corp"></textarea>
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Check isolation</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">Check your own page</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Check my isolation</a></li>
<li>Open a page of your own site and click it. It reads the page's COOP, COEP and Permissions-Policy headers, the browser's own <code>crossOriginIsolated</code> value, and up to 40 cross-origin scripts, images, frames, styles and media on the page, then opens this checker. The data travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<h2 id="values">The values</h2>
<table><tr><th>Header</th><th>Value and effect</th></tr>
<tr><td>COOP</td><td><code>unsafe-none</code> (default): shares its browsing context group with any document. <code>same-origin-allow-popups</code>: like same-origin, but popups it opens with <code>window.open()</code> that use <code>unsafe-none</code> stay connected. <code>same-origin</code>: only same-origin documents with the same COOP share the group; needed for isolation.</td></tr>
<tr><td>COEP</td><td><code>unsafe-none</code> (default): loads any cross-origin file. <code>require-corp</code>: cross-origin files loaded without CORS must send a <code>Cross-Origin-Resource-Policy</code> header that allows it. <code>credentialless</code>: those files load without cookies instead.</td></tr>
<tr><td>CORP (on the embedded file)</td><td><code>same-origin</code>, <code>same-site</code>, or <code>cross-origin</code> (any site may embed it).</td></tr></table>
<p>To keep a cross-origin file under <code>require-corp</code>, its server sends <code>Cross-Origin-Resource-Policy: cross-origin</code>, or you load it with CORS (the <code>crossorigin</code> attribute, and the server allows your origin).</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Sites that do not need <code>SharedArrayBuffer</code>, precise timers or memory measurement. Isolation is then optional, and <code>require-corp</code> can block ads, maps and embeds you rely on.</li>
<li>It cannot see the CORP headers of other sites' files; it lists them so you can check each one.</li></ul>
<h2 id="sources">Sources (checked 2027-01-01)</h2>
<ul><li>MDN, Cross-Origin-Opener-Policy: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy</a></li>
<li>MDN, Cross-Origin-Embedder-Policy: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy</a></li>
<li>MDN, Window.crossOriginIsolated: <a href="https://developer.mozilla.org/en-US/docs/Web/API/Window/crossOriginIsolated">https://developer.mozilla.org/en-US/docs/Web/API/Window/crossOriginIsolated</a></li>
<li>MDN, Cross-Origin-Resource-Policy: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Resource-Policy">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Resource-Policy</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var X=null;
function run(){var H={},w=[];$("h").value.split(/\r?\n/).forEach(function(l){var i=l.indexOf(":");if(i>0){var k=l.slice(0,i).trim().toLowerCase();(H[k]=H[k]||[]).push(l.slice(i+1).trim())}});
function tok(k){var a=H[k];if(!a)return {v:"",n:0};var v=a.join(",").split(";")[0].trim().toLowerCase();return {v:v,n:a.length,raw:a.join(", ")}}
var co=tok("cross-origin-opener-policy"),ce=tok("cross-origin-embedder-policy");
var coV=co.v||"unsafe-none",ceV=ce.v||"unsafe-none";
if(ce.n>1||/,/.test(ce.v)){w.push(["ng","COEP set more than once or with several values","Browsers then treat it as unsafe-none. Send one value."]);ceV="unsafe-none"}
if(co.v&&["unsafe-none","same-origin-allow-popups","same-origin","noopener-allow-popups"].indexOf(co.v)<0)w.push(["ng","Unknown COOP value: "+co.v,"Use same-origin for isolation."]);
if(ce.v&&["unsafe-none","require-corp","credentialless"].indexOf(ceV)<0){w.push(["ng","Unknown COEP value: "+ce.v,"Use require-corp or credentialless."]);ceV="unsafe-none"}
var okO=coV==="same-origin",okE=ceV==="require-corp"||ceV==="credentialless";
w.push([okO?"ok":"ng","COOP: "+coV+(co.v?"":" (no header)"),okO?"Opener isolation is on.":"Isolation needs Cross-Origin-Opener-Policy: same-origin."+(coV==="same-origin-allow-popups"?" same-origin-allow-popups is not enough.":"")]);
w.push([okE?"ok":"ng","COEP: "+ceV+(ce.v?"":" (no header)"),okE?(ceV==="credentialless"?"Cross-origin files without CORS load without cookies.":"Cross-origin files without CORS must send a CORP header that allows embedding."):"Isolation needs Cross-Origin-Embedder-Policy: require-corp or credentialless."]);
var pp=(H["permissions-policy"]||[]).join(",");if(/cross-origin-isolated\s*=\s*\(\s*\)/i.test(pp))w.push(["ng","Permissions-Policy blocks cross-origin-isolated","Remove cross-origin-isolated=() or the page stays non-isolated."]);
if(okO)w.push(["info","Popups and OAuth windows","With same-origin, a cross-origin popup you open (or that opened you) loses the window.opener link. Payment or sign-in popups that post back through window.opener can stop working; test them."]);
var iso=okO&&okE&&!/cross-origin-isolated\s*=\s*\(\s*\)/i.test(pp);
var h='<p class="score">'+(iso?"Isolated: SharedArrayBuffer should be available":"Not cross-origin isolated")+'</p>';
if(X){h+='<p class="note">Page: <code>'+esc(X.u)+'</code>. The browser reported crossOriginIsolated = <b>'+(X.i?"true":"false")+'</b>.</p>';if(X.i!==iso)w.push(["info","Headers and the browser disagree","The browser's own value wins. A header may differ between the page load and this fetch, or a parent frame may not be isolated."])}
h+='<ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ok"?"✓ ":x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>';
if(!iso)h+='<p class="score">Headers to add</p><pre>Cross-Origin-Opener-Policy: same-origin\nCross-Origin-Embedder-Policy: require-corp</pre><p class="note">nginx: <code>add_header Cross-Origin-Opener-Policy "same-origin" always;</code> and the same for COEP. Apache: <code>Header always set Cross-Origin-Opener-Policy "same-origin"</code>. Try it on a test page first: embeds without CORP will stop loading.</p>';
if(X&&X.e){if(!X.e.length)h+='<p class="note">No cross-origin scripts, images, frames, styles or media were found on the page.</p>';else{h+='<p class="score">Cross-origin files on the page ('+X.e.length+')</p><p class="note">With require-corp, each one loaded without <code>crossorigin</code> needs <code>Cross-Origin-Resource-Policy: cross-origin</code> from its server. Frames need their own COEP too. With credentialless they load without cookies.</p><table><tr><th>Tag</th><th>File</th></tr>'+X.e.map(function(e){return '<tr><td>'+esc(e[0])+(e[2]?' (crossorigin)':'')+'</td><td style="word-break:break-all">'+esc(e[1])+'</td></tr>'}).join("")+'</table>'}}
$("r").innerHTML=h}
$("go").onclick=run;
$("ex").onclick=function(){X=null;$("h").value="cross-origin-opener-policy: same-origin-allow-popups\ncross-origin-embedder-policy: require-corp";run()};
if(location.hash.indexOf("#x=")===0){try{X=JSON.parse(decodeURIComponent(location.hash.slice(3)));$("h").value=X.h||"";history.replaceState(null,"",location.pathname);run();$("r").scrollIntoView()}catch(e){$("r").innerHTML='<p class="score">Could not read the data from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(COOP_BM, quote=True))


FRAME_BM = ("javascript:(function(){fetch(location.href,{cache:'no-store',credentials:'same-origin'}).then(function(r){var h='';['x-frame-options','content-security-policy','content-security-policy-report-only'].forEach(function(k){var v=r.headers.get(k);if(v!==null)h+=k+': '+v+'\\n'});"
             "var m=[];document.querySelectorAll('meta[http-equiv]').forEach(function(e){var k=(e.getAttribute('http-equiv')||'').toLowerCase();if(k==='x-frame-options'||(k==='content-security-policy'&&/frame-ancestors/i.test(e.content)))m.push(k)});"
             "window.open('https://honestheaders.github.io/honest-guide/en/tools/clickjacking-checker/#x='+encodeURIComponent(JSON.stringify({u:location.origin+location.pathname,h:h,m:m})))})"
             ".catch(function(e){alert('Could not read this page\\'s headers: '+e)})})()")

FRAME = r'''<h1>Clickjacking checker (X-Frame-Options and frame-ancestors)</h1>
<div class="answer"><p class="ah">SHORT ANSWER</p><p>To stop other sites from loading your page in a hidden frame, send <code>Content-Security-Policy: frame-ancestors 'self'</code> (or <code>'none'</code>) as an HTTP header, with <code>X-Frame-Options: SAMEORIGIN</code> (or <code>DENY</code>) for old browsers. Paste your page's response headers, or click the bookmark on your own page, to see who can frame it and get the line to add. It runs only in your browser.</p></div>
<div class="tool"><label for="h">Response headers of your page</label>
<textarea id="h" spellcheck="false" placeholder="x-frame-options: SAMEORIGIN&#10;content-security-policy: default-src 'self'; frame-ancestors 'self'"></textarea>
<label for="o">Your page's origin (optional, for 'self')</label><input id="o" placeholder="https://www.example.com">
<div class="row" style="margin-top:10px"><button class="btn" id="go" type="button">Check framing</button><button class="btn ghost" id="ex" type="button">Try an example</button></div></div>
<div id="r" aria-live="polite"></div>
<h2 id="own-site">Check your own page</h2>
<ol><li>On a computer, drag this link to your bookmarks bar: <a class="btn ghost" href="BOOKMARK">Check my framing</a></li>
<li>Open a page of your own site (a login, account or payment page is a good start) and click it. It reads that page's <code>X-Frame-Options</code> and CSP headers, notes any <code>&lt;meta&gt;</code> tags that try to do the same, and opens this checker. The data travels after the <code>#</code>, which browsers do not send to any server.</li></ol>
<h2 id="rules">The rules it uses</h2>
<table><tr><th>Setting</th><th>Effect</th></tr>
<tr><td><code>frame-ancestors 'none'</code></td><td>No site may embed the page (like <code>X-Frame-Options: DENY</code>).</td></tr>
<tr><td><code>frame-ancestors 'self'</code></td><td>Only your own origin may embed it.</td></tr>
<tr><td><code>frame-ancestors https://a.example</code></td><td>Only the listed sources. Every ancestor frame must match.</td></tr>
<tr><td><code>X-Frame-Options: DENY</code> / <code>SAMEORIGIN</code></td><td>No frames / only when all ancestor frames have the same origin.</td></tr>
<tr><td><code>X-Frame-Options: ALLOW-FROM</code></td><td>Obsolete. Modern browsers ignore the whole header, so the page is open to framing.</td></tr>
<tr><td>Either one in a <code>&lt;meta&gt;</code> tag</td><td>No effect. They work only as HTTP headers.</td></tr></table>
<p>When an enforced CSP has <code>frame-ancestors</code>, browsers ignore <code>X-Frame-Options</code>. <code>frame-ancestors</code> does not fall back to <code>default-src</code>, so <code>default-src 'none'</code> alone still allows framing. Browsers honor only one <code>X-Frame-Options</code> header with one value. Your other headers: <a href="BASE/tools/security-headers-checker/">security headers checker</a>, <a href="BASE/tools/csp-builder/">CSP builder</a>.</p>
<h2 id="not-for">Who this is not for</h2>
<ul><li>Pages made to be embedded by other sites (widgets, video players, embeddable forms). List the sites that may embed them in <code>frame-ancestors</code> instead of blocking all.</li>
<li>It checks headers only. OWASP notes that framing headers do not stop every trick (for example double-click attacks on a top-level window); confirm important actions, such as payments, with a second step.</li></ul>
<h2 id="sources">Sources (checked 2027-01-02)</h2>
<ul><li>MDN, X-Frame-Options: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options</a></li>
<li>MDN, CSP frame-ancestors: <a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors">https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors</a></li>
<li>OWASP, Clickjacking Defense Cheat Sheet: <a href="https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html">https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html</a></li></ul>
<script>
(function(){
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var X=null;
function fa(pol){var out=null;pol.split(";").forEach(function(d){d=d.trim();var m=/^frame-ancestors(?:\s+(.*))?$/i.exec(d);if(m&&out===null)out=(m[1]||"").trim().split(/\s+/).filter(Boolean)});return out}
function run(){var H={},w=[],org=$("o").value.trim().replace(/\/+$/,"");
$("h").value.split(/\r?\n/).forEach(function(l){var i=l.indexOf(":");if(i>0){var k=l.slice(0,i).trim().toLowerCase();(H[k]=H[k]||[]).push(l.slice(i+1).trim())}});
var lists=[];(H["content-security-policy"]||[]).forEach(function(v){v.split(",").forEach(function(p){var f=fa(p);if(f)lists.push(f)})});
var ro=[];(H["content-security-policy-report-only"]||[]).forEach(function(v){var f=fa(v);if(f)ro.push(f)});
var level="open",who="Any site";
if(lists.length){var none=false,any=false,hosts=[];
lists.forEach(function(l){var low=l.map(function(s){return s.toLowerCase()});if(!l.length||low.indexOf("'none'")>=0)none=true;else if(low.some(function(s){return s==="*"||s==="https:"||s==="http:"||s==="https://*"}))any=true;else hosts.push(l)});
if(none){level="none";who="No site"}else if(!hosts.length){level="open";who="Any site (the list allows every site)"}else{var all=hosts.map(function(l){return l.join(" ")});level=all.every(function(s){return s.toLowerCase()==="'self'"})?"self":"list";who=level==="self"?"Only your own origin"+(org?" ("+org+")":""):"Only: "+all.join(" and ")}
w.push([level==="open"?"ng":"ok","CSP frame-ancestors: "+lists.map(function(l){return l.join(" ")||"(empty = 'none')"}).join(" / "),level==="open"?"This list lets every site frame the page. Use 'self' or 'none'.":"Browsers use this and ignore X-Frame-Options."+(lists.length>1?" Several policies: every one must allow the embedder.":"")]);
if(level==="list")hosts.forEach(function(l){l.forEach(function(s){if(/^http:/i.test(s))w.push(["ng","Plain http source: "+s,"Use https:// sources."]);if(/\*\./.test(s))w.push(["info","Wildcard "+s,"Every subdomain matching it may frame the page. Make sure you control them all."])})})}
var xfo=H["x-frame-options"]||[],xv=xfo.join(",").trim().toUpperCase();
if(xfo.length){if(xfo.length>1||/,/.test(xv))w.push(["ng","X-Frame-Options sent more than once or with several values ("+xv+")","Browsers honor only one header with one value. Send a single DENY or SAMEORIGIN."]);
else if(/^ALLOW-FROM/.test(xv))w.push(["ng","X-Frame-Options: ALLOW-FROM","Obsolete: modern browsers ignore the whole header. Use frame-ancestors with the sites you allow."]);
else if(xv==="DENY"||xv==="SAMEORIGIN"){w.push(["ok","X-Frame-Options: "+xv,lists.length?"Kept as a fallback for older browsers.":"No frames"+(xv==="SAMEORIGIN"?" except from your own origin":"")+". Add frame-ancestors too."]);if(!lists.length){level=xv==="DENY"?"none":"self";who=xv==="DENY"?"No site":"Only your own origin"}}
else w.push(["ng","Unknown X-Frame-Options value: "+xv,"Use DENY or SAMEORIGIN."])}
if(!lists.length&&!(xv==="DENY"||xv==="SAMEORIGIN")&&!xfo.length)w.push(["ng","No frame-ancestors and no X-Frame-Options","Any site can load this page in a frame."]);
else if(!lists.length&&(xv==="DENY"||xv==="SAMEORIGIN")&&xfo.length===1){}else if(!lists.length)w.push(["ng","No working framing protection","Any site can load this page in a frame."]);
if(ro.length)w.push(["info","frame-ancestors in Content-Security-Policy-Report-Only","Report-only policies do not block anything. Move it to Content-Security-Policy."]);
var dsn=(H["content-security-policy"]||[]).join(";");if(!lists.length&&/default-src/i.test(dsn))w.push(["info","default-src does not cover framing","frame-ancestors does not fall back to default-src. Add it on its own."]);
if(X&&X.m&&X.m.length)w.push(["info","Found in <meta>: "+X.m.join(", "),"Meta tags have no effect on framing. Send it as an HTTP header."]);
var h='<p class="score">Who can frame this page: '+esc(who)+'</p>';if(X)h+='<p class="note">Page: <code>'+esc(X.u)+'</code></p>';
h+='<ul class="res">'+w.map(function(x){return '<li class="'+x[0]+'"><b>'+(x[0]==="ok"?"✓ ":x[0]==="ng"?"✕ ":"△ ")+esc(x[1])+'</b>'+esc(x[2])+'</li>'}).join("")+'</ul>';
if(w.some(function(x){return x[0]==="ng"}))h+='<p class="score">Lines to send</p><pre>Content-Security-Policy: frame-ancestors \'self\'\nX-Frame-Options: SAMEORIGIN</pre><p class="note">nginx: <code>add_header X-Frame-Options "SAMEORIGIN" always;</code> Apache: <code>Header always set X-Frame-Options "SAMEORIGIN"</code>. If you already send a CSP, add <code>frame-ancestors \'self\'</code> to it. Use <code>\'none\'</code> and <code>DENY</code> if even your own pages never frame it.</p>';
$("r").innerHTML=h}
$("go").onclick=run;
$("ex").onclick=function(){X=null;$("h").value="x-frame-options: ALLOW-FROM https://partner.example\ncontent-security-policy: default-src 'self'";run()};
if(location.hash.indexOf("#x=")===0){try{X=JSON.parse(decodeURIComponent(location.hash.slice(3)));$("h").value=X.h||"";try{$("o").value=new URL(X.u).origin}catch(_){}history.replaceState(null,"",location.pathname);run();$("r").scrollIntoView()}catch(e){$("r").innerHTML='<p class="score">Could not read the data from the bookmark.</p>'}}
})();
</script>'''.replace("BOOKMARK", html.escape(FRAME_BM, quote=True))


BODIES = {"clickjacking-checker": FRAME, "coop-coep-checker": COOP, "cache-control-checker": CACHE, "referrer-policy-picker": REF, "permissions-policy-builder": PP, "robots-txt-tester": ROBOTS, "cors-error-checker": CORSCHK, "set-cookie-audit": AUDIT, "hsts-preload-checker": HSTS, "security-txt-generator": SECTXT, "certificate-expiry-reminder": CERT, "sri-hash-generator": SRI, "csp-builder": CSP, "mixed-content-finder": MIXED, "php-version-checker": PHPCHECK, "security-headers-checker": CHECKER, "set-cookie-builder": COOKIE, "xpath-tester": XPATH, "cookie-converter": CONVERTER}
