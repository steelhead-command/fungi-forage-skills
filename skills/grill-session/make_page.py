#!/usr/bin/env python3
"""Grill-session answer page generator.

Usage: python3 make_page.py <spec.json> <out/index.html>

The spec is a JSON object (see engine-judge spec in design/engine-judge/page.json):
  title         browser tab title (2-4 words)
  h1            page heading
  intro_html    raw HTML for the top paragraph(s) (written by you, trusted)
  extra_html    optional raw HTML placed after the intro (e.g. a numbers table)
  extra_js      optional raw JS run before the answer code
  numbers       optional {"heading", "empty", "columns": [..], "rows": [[label, cell, cell..]], "after_html"}
                drawn as one table; an empty cell shows the "empty" text (e.g. "measured on the phone")
  storage_key   localStorage key (unique per page)
  answers_name  first line of the copied text, e.g. "LUKE-ANSWERS-W3"
  items: list of
    k           item number as text ("1", "2", ...)
    title       short title (goes into the copied text)
    question    one plain-words question
    quote       optional grey quote block (plain text), or a list of them (one block each)
    why         optional "Why it matters" line (plain text)
    facts       optional list of sourced facts, each ending with a short source in brackets
    facts_heading optional heading for the facts list (default "What the sources say")
    pick        optional "My pick" line: the manager's recommended answer, stated plainly
    kind        "yn" (Yes / No / Something else) or "choice"
    choices     for kind "choice": list of labels, e.g. ["A", "B", "Neither"]
    images      optional list of {"src": "img/x.jpg", "caption": "..."}
    cols        optional image columns on wide screens (default = number of images, max 4)
    placeholder optional textarea placeholder
  strict        optional true: every item must have why and pick, and a "choice" item must end
                with "Something else" and have 2-4 named options before it
  extra_css     optional raw CSS appended to the page style
The why / facts / pick styles are only written when an item uses them, so older specs
(engine-judge) regenerate byte for byte.
Mechanics copied from design/v4-mockups-v2 (branch ls/v4-mockups): sticky bar with
"Copy my answers", a readonly textarea fallback, a live count, answers kept in
localStorage. Never prompt() or alert().
"""
import html
import json
import sys

CSS = r"""
:root{--bg:#DCE2CF;--card:#F5F4EE;--ink:#1C1914;--ink2:#574E43;--moss:#4E6B2A;--accent:#E8923A;--line:rgba(28,25,20,.14);--no:#A9362B;--yesbg:#4E6B2A;--yesink:#F5F4EE;--nobg:#A9362B;--noink:#F5F4EE;--chip:#22301F;--chipink:#F5F4EE;--quote:rgba(28,25,20,.06)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1C1914;--card:#22301F;--ink:#F5F4EE;--ink2:#DCE2CF;--line:rgba(245,244,238,.16);--no:#e07a6e;--yesbg:#A6CF6E;--yesink:#1C1914;--nobg:#F09A8E;--noink:#1C1914;--chip:#F5F4EE;--chipink:#1C1914;--quote:rgba(245,244,238,.07)}}
:root[data-theme="dark"]{--bg:#1C1914;--card:#22301F;--ink:#F5F4EE;--ink2:#DCE2CF;--line:rgba(245,244,238,.16);--no:#e07a6e;--yesbg:#A6CF6E;--yesink:#1C1914;--nobg:#F09A8E;--noink:#1C1914;--chip:#F5F4EE;--chipink:#1C1914;--quote:rgba(245,244,238,.07)}
*{box-sizing:border-box} html,body{overflow-x:hidden} body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.45 'Atkinson Hyperlegible Next',system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 80px}
h1,h2,h3{font-family:'Bagel Fat One',system-ui;font-weight:400;letter-spacing:0}
h1{font-size:40px;line-height:1.1;margin:8px 0} h2{font-size:28px;margin:40px 0 8px} h3{font-size:22px;margin:0 0 6px;display:flex;align-items:center;gap:10px}
.num{display:inline-flex;align-items:center;justify-content:center;min-width:40px;height:40px;border-radius:999px;background:var(--accent);color:#1C1914;font-size:20px;padding:0 8px;flex:none}
.lede{color:var(--ink2);margin:4px 0 12px;text-wrap:pretty} .q{margin:8px 0 12px;font-weight:700;text-wrap:pretty}
.quote{margin:8px 0 12px;padding:10px 14px;border-left:4px solid var(--line);background:var(--quote);border-radius:10px;color:var(--ink2);font-size:15px}
.item{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:18px;margin:16px 0}
.strip{display:grid;grid-template-columns:repeat(var(--cols,2),minmax(0,1fr));gap:10px}
figure{margin:0} figure img{width:100%;height:auto;display:block;border-radius:14px;border:1px solid var(--line)}
figcaption{font-size:14px;color:var(--ink2);margin-top:4px;font-weight:700}
.ans{display:flex;flex-direction:column;gap:8px;margin-top:12px} .yn{display:flex;gap:8px;flex-wrap:wrap}
.yn button{min-height:48px;min-width:80px;padding:0 16px;border-radius:14px;border:1px solid var(--line);background:transparent;color:var(--ink);font:700 16px 'Atkinson Hyperlegible Next',system-ui;cursor:pointer}
.yn button[aria-pressed="true"]{background:var(--chip);color:var(--chipink);border-color:var(--chip);outline:3px solid var(--ink);outline-offset:2px}
.yn button[aria-pressed="true"][data-v="Yes"]{background:var(--yesbg);color:var(--yesink);border-color:var(--yesbg)}
.yn button[aria-pressed="true"][data-v="No"]{background:var(--nobg);color:var(--noink);border-color:var(--nobg)}
.yn button[aria-pressed="true"][data-v="Something else"]{background:var(--accent);color:#1C1914;border-color:var(--accent)}
.nl{display:flex;flex-direction:column;gap:4px;font-size:14px;color:var(--ink2)}
textarea{width:100%;font:17px/1.4 'Atkinson Hyperlegible Next',system-ui;padding:10px 12px;border-radius:14px;border:1px solid var(--line);background:var(--bg);color:var(--ink);resize:vertical}
.bar{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.bar button{min-height:48px;padding:0 18px;border-radius:14px;border:0;background:var(--accent);color:#1C1914;font:700 16px 'Atkinson Hyperlegible Next',system-ui;cursor:pointer}
#count{color:var(--ink2);font-size:15px} #outwrap{display:none;margin:12px 16px 0;padding:12px;border:1px solid var(--line);border-radius:16px;background:var(--card)} #outwrap.on{display:block} #outwrap .row{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px} #closebox{min-height:48px;padding:0 18px;border-radius:14px;border:1px solid var(--line);background:transparent;color:var(--ink);font:700 16px 'Atkinson Hyperlegible Next',system-ui;cursor:pointer}
.tablewrap{overflow-x:auto;max-width:100%}
table.nums{width:100%;border-collapse:collapse;font-size:15px} table.nums th,table.nums td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}
table.nums td.empty{color:var(--ink2);font-style:italic} .small{font-size:14px;color:var(--ink2)}
@media (max-width:600px){.strip{grid-template-columns:repeat(2,minmax(0,1fr))} .strip.one{grid-template-columns:minmax(0,1fr)} h1{font-size:32px}}
"""

EXTRA_CSS = r"""
.why{margin:4px 0 12px;color:var(--ink2);text-wrap:pretty}
.facts{margin:8px 0 12px;font-size:15px;color:var(--ink2)} .facts ul{margin:4px 0 0;padding-left:20px} .facts li{margin:4px 0;text-wrap:pretty}
.pick{margin:12px 0 4px;padding:10px 14px;border-left:4px solid var(--accent);border-radius:10px;background:var(--quote);text-wrap:pretty}
"""

JS = r"""
(function(){
 var KEY=__KEY__, NAME=__NAME__, saved={};
 try{saved=JSON.parse(localStorage.getItem(KEY)||'{}')||{}}catch(e){saved={}}
 function count(){var n=0;for(var k in saved)if(saved[k]&&(saved[k].v||saved[k].note))n++;
  document.getElementById('count').textContent=n+' of '+document.querySelectorAll('.ans').length+' answered'}
 function store(){try{localStorage.setItem(KEY,JSON.stringify(saved))}catch(e){} count()}
 document.querySelectorAll('.ans').forEach(function(a){
  var k=a.dataset.k, s=saved[k]||(saved[k]={}), ta=a.querySelector('textarea');
  a.querySelectorAll('button').forEach(function(b){
   b.setAttribute('aria-pressed',String(s.v===b.dataset.v));
   b.addEventListener('click',function(){s.v=(s.v===b.dataset.v)?'':b.dataset.v;
    a.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',String(s.v===x.dataset.v))});store()});
  });
  ta.value=s.note||''; ta.addEventListener('input',function(){s.note=ta.value;store()});
 });
 count();
 document.getElementById('closebox').addEventListener('click',function(){document.getElementById('outwrap').classList.remove('on');count()});
 function today(){var d=new Date();function p(n){return (n<10?'0':'')+n}return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())}
 document.getElementById('copy').addEventListener('click',function(){
  var out=[];document.querySelectorAll('.ans').forEach(function(a){var s=saved[a.dataset.k]||{};
   out.push(a.dataset.k+'. '+a.dataset.t+'\n   Choice: '+(s.v||'-')+'\n   Note: '+(s.note?s.note.replace(/\s*\n\s*/g,' / '):'-'))});
  var t='# '+NAME+'\nDate: '+today()+'\n\n'+out.join('\n\n')+'\n';
  var box=document.getElementById('outbox');
  var wrap=document.getElementById('outwrap');
  function show(){box.value=t;wrap.classList.add('on');wrap.scrollIntoView({block:'nearest'});box.focus();box.select();document.getElementById('count').textContent='Select and copy the text below'}
  box.value=t;
  try{navigator.clipboard.writeText(t).then(function(){document.getElementById('count').textContent='Copied'},show)}catch(e){show()}
 });
})();
"""


def esc(s):
    return html.escape(str(s), quote=True)


def item_html(it):
    k, title = esc(it["k"]), esc(it["title"])
    parts = [f'<section class="item" id="i{k}"><h3><span class="num">{k}</span>{title}</h3>']
    parts.append(f'<p class="q">{esc(it["question"])}</p>')
    if it.get("why"):
        parts.append(f'<p class="why"><b>Why it matters:</b> {esc(it["why"])}</p>')
    quotes = it.get("quote") or []
    for q in ([quotes] if isinstance(quotes, str) else quotes):
        parts.append(f'<div class="quote">{esc(q)}</div>')
    if it.get("lede"):
        parts.append(f'<p class="lede">{esc(it["lede"])}</p>')
    if it.get("facts"):
        lis = "".join(f"<li>{esc(f)}</li>" for f in it["facts"])
        parts.append(f'<div class="facts"><b>{esc(it.get("facts_heading", "What the sources say"))}</b><ul>{lis}</ul></div>')
    imgs = it.get("images") or []
    if imgs:
        cols = it.get("cols") or min(len(imgs), 4)
        cls = "strip one" if len(imgs) == 1 else "strip"
        figs = "".join(
            f'<figure><img src="{esc(i["src"])}" alt="{esc(i["caption"])}" loading="lazy">'
            f'<figcaption>{esc(i["caption"])}</figcaption></figure>' for i in imgs)
        parts.append(f'<div class="{cls}" style="--cols:{cols}">{figs}</div>')
    if it.get("kind", "yn") == "choice":
        choices = it["choices"]
    else:
        choices = ["Yes", "No", "Something else"]
    if it.get("pick"):
        parts.append(f'<p class="pick"><b>My pick:</b> {esc(it["pick"])}</p>')
    btns = "".join(f'<button type="button" data-v="{esc(c)}">{esc(c)}</button>' for c in choices)
    ph = esc(it.get("placeholder", "Say what you like or what to change"))
    parts.append(
        f'<div class="ans" data-k="{k}" data-t="{title}">'
        f'<div class="yn" role="group" aria-label="Your answer for {k}">{btns}</div>'
        f'<label class="nl">Note for {k}<textarea rows="3" placeholder="{ph}"></textarea></label></div></section>')
    return "".join(parts)


def numbers_html(n):
    if not n:
        return ""
    empty = esc(n.get("empty", "to come"))
    head = "".join(f"<th>{esc(c)}</th>" for c in [""] + n["columns"])
    rows = []
    for r in n["rows"]:
        cells = [f"<th>{esc(r[0])}</th>"]
        for c in r[1:]:
            cells.append(f"<td>{esc(c)}</td>" if str(c).strip() else f'<td class="empty">{empty}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return (f'<section class="item" id="numbers"><h3>{esc(n.get("heading", "The numbers"))}</h3>\n'
            "<!-- NUMBERS: fill these in page.json -> numbers.rows (one row per measure, one cell per look; "
            "an empty string shows the 'empty' text) and re-run make_page.py. -->\n"
            f'<div class="tablewrap"><table class="nums"><thead><tr>{head}</tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>\n<!-- /NUMBERS -->\n"
            + n.get("after_html", "") + "</section>")


def build(spec):
    for it in spec["items"]:
        assert it.get("kind", "yn") in ("yn", "choice"), it["k"]
        if spec.get("strict"):
            assert it.get("why") and it.get("pick"), ("why and pick needed", it["k"])
            if it.get("kind") == "choice":
                c = it["choices"]
                assert c[-1] == "Something else" and 2 <= len(c) - 1 <= 4, ("choices", it["k"])
    css = CSS
    if any(it.get(f) for it in spec["items"] for f in ("why", "facts", "pick")):
        css += EXTRA_CSS
    css += spec.get("extra_css", "")
    body = "\n".join(item_html(it) for it in spec["items"])
    js = JS.replace("__KEY__", json.dumps(spec["storage_key"])).replace("__NAME__", json.dumps(spec["answers_name"]))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(spec["title"])}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bagel+Fat+One&family=Atkinson+Hyperlegible+Next:ital,wght@0,400;0,700;1,400&display=swap">
<!-- Made by .claude/skills/grill-session/make_page.py from page.json beside this file. Edit page.json and re-run; do not hand-edit. -->
<style>{css}</style></head><body>
<div class="bar"><b>Your answers</b><span id="count">0 answered</span><button type="button" id="copy">Copy my answers</button>
</div>
<div id="outwrap"><div class="row"><b>Select all and copy this text</b><button type="button" id="closebox">Close</button></div>
<textarea id="outbox" rows="8" readonly aria-label="Your answers as text, to copy"></textarea></div>
<main>
<h1>{esc(spec["h1"])}</h1>
{spec.get("intro_html", "")}
{numbers_html(spec.get("numbers"))}
{spec.get("extra_html", "")}
{body}
</main>
<script>
{spec.get("extra_js", "")}
{js}
</script></body></html>
"""


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: make_page.py <spec.json> <out.html>")
    with open(sys.argv[1], encoding="utf-8") as f:
        spec = json.load(f)
    page = build(spec)
    for bad in ("prompt(", "alert(", "confirm("):
        assert bad not in page, bad
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(page)
    print("wrote", sys.argv[2], len(page), "bytes,", len(spec["items"]), "items")
