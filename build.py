#!/usr/bin/env python3
"""Build index.html from data.json.

Everything the page shows comes from data.json, so prices, durations and
colours can never drift by hand-editing two places. Re-run after any change:

    python3 build.py

Fonts: Halant is the typeface the stylist already chose in Acuity. It is
embedded as a base64 woff2 rather than linked, because the preview host blocks
external font CDNs and a linked font would silently fall back to something else
on her phone. Regenerate the .b64 files with tools/fetch-font.sh if needed.
"""
import json, io, html, os, re, base64, mimetypes

D = json.load(io.open('data.json', encoding='utf-8'))
BOOK = "https://slayedche.as.me/schedule/ad5aad20"
IG_HANDLE = "iamslayedche"
IG = f"https://www.instagram.com/{IG_HANDLE}"
ADDR = "13824 Outlet Dr, Silver Spring, MD 20904"
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, 'photos')
EXT = ('.jpg', '.jpeg', '.png', '.webp')


def norm(s):
    """Loose key so 'Knotless braids, medium' matches 'knotless_braids-MEDIUM.jpg'."""
    return re.sub(r'[^a-z0-9]', '', s.lower())


def inline(path):
    """Photos are embedded, not linked. The page has to survive being opened
    from disk, emailed, or published to a host that blocks external images, and
    a relative src breaks in all three."""
    mime = mimetypes.guess_type(path)[0] or 'image/jpeg'
    with open(path, 'rb') as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def attach_photos(gallery):
    """Match files in photos/ to gallery slots by name, then fill what's left
    alphabetically, so dropping in 8 unnamed photos still works."""
    if not os.path.isdir(PHOTOS):
        return 0
    files = sorted(f for f in os.listdir(PHOTOS)
                   if f.lower().endswith(EXT) and not f.startswith('.'))
    if not files:
        return 0
    taken, used = {}, set()
    for slot in gallery:
        key = norm(slot['style'])
        for f in files:
            if f in used:
                continue
            stem = norm(os.path.splitext(f)[0])
            if stem and (stem in key or key in stem):
                taken[id(slot)] = f
                used.add(f)
                break
    spare = [f for f in files if f not in used]
    for slot in gallery:
        if id(slot) not in taken and spare:
            taken[id(slot)] = spare.pop(0)
    for slot in gallery:
        f = taken.get(id(slot))
        if f:
            slot['src'] = inline(os.path.join(PHOTOS, f))
    return len(taken)


n_photos = attach_photos(D['gallery'])


def font(weight):
    p = os.path.join(HERE, 'fonts', f'halant{weight}.b64')
    return io.open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''


def money(p):
    return f"${int(p)}" if float(p).is_integer() else f"${p:.2f}"


def slug(s):
    return s.replace(' ', '-')


def rows(items):
    out = []
    for it in items:
        note = f'<p class="svc-note">{html.escape(it["note"])}</p>' if it.get('note') else ''
        dur = f'<span class="svc-dur">{html.escape(it["duration"])}</span>' if it.get('duration') else ''
        aid = it.get('acuityId')
        book = (f'<a class="svc-book" href="book.html?appointmentType={aid}">Book</a>'
                if aid else '')
        out.append(f'''        <li class="svc" data-name="{html.escape(it['name'].lower())}">
          <div class="svc-main">
            <h4 class="svc-name">{html.escape(it['name'])}</h4>
            {note}
          </div>
          <div class="svc-meta">{dur}<span class="svc-price">{money(it['price'])}</span>{book}</div>
        </li>''')
    return "\n".join(out)


sections, tabs, cat_vars = [], [], []
tabs.append('<button class="tab is-on" data-filter="all" type="button" aria-pressed="true">Everything</button>')
for c in D['categories']:
    k = slug(c['key'])
    cat_vars.append(f'  [data-cat="{c["key"]}"], .tab[data-filter="{c["key"]}"] {{ --cat:{c["color"]}; }}')
    tabs.append(
        f'<button class="tab" data-filter="{html.escape(c["key"])}" type="button" aria-pressed="false">'
        f'<i class="swatch"></i>{html.escape(c["label"])} <span class="tab-n">{len(c["items"])}</span></button>')
    sections.append(f'''      <section class="cat" data-cat="{html.escape(c['key'])}" aria-labelledby="h-{k}">
        <header class="cat-head">
          <span class="cat-rule" aria-hidden="true"></span>
          <h3 class="cat-title" id="h-{k}">{html.escape(c['label'])}</h3>
          <p class="cat-blurb">{html.escape(c['blurb'])}</p>
        </header>
        <ul class="svc-list">
{rows(c['items'])}
        </ul>
      </section>''')

# Gallery: real photo when src is set, otherwise a styled slot naming the style
# she should shoot. Tinted with that style's own category colour.
tiles = []
for g in D['gallery']:
    if g.get('src'):
        inner = (f'<img src="{g["src"]}" alt="{html.escape(g["style"])} by Slayed Che" loading="lazy">'
                 f'<figcaption class="shot-cap">{html.escape(g["style"])}</figcaption>')
        cls = 'shot has-img'
    else:
        inner = ('<span class="shot-mark" aria-hidden="true"></span>'
                 f'<span class="shot-label">{html.escape(g["style"])}</span>')
        cls = 'shot'
    tiles.append(f'      <figure class="{cls}" data-cat="{html.escape(g["cat"])}">{inner}</figure>')

addon_rows = "\n".join(
    f'''          <li class="addon">
            <span class="addon-name">{html.escape(a['name'])}</span>
            <span class="addon-price">{money(a['price'])}</span>
          </li>''' for a in D['addons'])

total = sum(len(c['items']) for c in D['categories'])
have_photos = any(g.get('src') for g in D['gallery'])

HTML = f'''<title>Slayed Che — Braids, Locs &amp; Protective Styles in Silver Spring</title>
<meta name="description" content="Protective styles, natural locs and kids styling by Slayed Che in Silver Spring, Maryland. See the full price list and book online.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
@font-face {{ font-family:"Halant"; font-weight:400; font-style:normal; font-display:swap;
  src:url(data:font/woff2;base64,{font(400)}) format("woff2"); }}
@font-face {{ font-family:"Halant"; font-weight:600; font-style:normal; font-display:swap;
  src:url(data:font/woff2;base64,{font(600)}) format("woff2"); }}

/* ── tokens ─────────────────────────────────────────────────────────────
   Palette and typeface are the stylist's own, read from her Acuity page.
   She colour-codes her four categories there, so those colours are kept as
   category markers here and still mean the same thing. Lavender carries 23
   of her 38 services, so it leads as the brand accent.                    */
:root {{
  --lav:#B7A6EB; --lav-deep:#5B44A0; --lav-ink:#2A1D4D;
  --red:#B6291F; --green:#3DBE8B; --yellow:#FCE77B;
  --violet-900:#14101E; --violet-800:#1C1629; --violet-700:#282039;

  --bg:#FBF9FE; --bg-2:#F3EFFA; --surface:#FFFFFF;
  --fg:#1A1526; --fg-2:#544B68; --fg-3:#8A7FA3;
  --line:#E4DCF2; --accent:var(--lav-deep); --accent-ink:#FFFFFF;
  --cat:var(--lav);

  --display:"Halant",Georgia,"Times New Roman",serif;
  --body:"Avenir Next","Avenir","Segoe UI",system-ui,-apple-system,sans-serif;

  --step-0:1rem; --step-1:1.2rem; --step-2:1.5rem; --step-3:2rem;
  --step-4:clamp(2.4rem,5vw,3.4rem); --step-5:clamp(3.2rem,9vw,6.5rem);
  --wrap:min(1080px,100% - 2.5rem);
}}
@media (prefers-color-scheme:dark) {{
  :root {{
    --bg:var(--violet-900); --bg-2:var(--violet-800); --surface:var(--violet-700);
    --fg:#F2EDFB; --fg-2:#C3B8DA; --fg-3:#8F82AC;
    --line:#332A47; --accent:var(--lav); --accent-ink:var(--lav-ink);
  }}
}}
:root[data-theme="dark"] {{
  --bg:var(--violet-900); --bg-2:var(--violet-800); --surface:var(--violet-700);
  --fg:#F2EDFB; --fg-2:#C3B8DA; --fg-3:#8F82AC;
  --line:#332A47; --accent:var(--lav); --accent-ink:var(--lav-ink);
}}
:root[data-theme="light"] {{
  --bg:#FBF9FE; --bg-2:#F3EFFA; --surface:#FFFFFF;
  --fg:#1A1526; --fg-2:#544B68; --fg-3:#8A7FA3;
  --line:#E4DCF2; --accent:var(--lav-deep); --accent-ink:#FFFFFF;
}}
{chr(10).join(cat_vars)}

*,*::before,*::after {{ box-sizing:border-box; }}
body {{
  margin:0; background:var(--bg); color:var(--fg);
  font-family:var(--body); font-size:var(--step-0); line-height:1.6;
  -webkit-font-smoothing:antialiased;
}}
h1,h2,h3,h4 {{ font-family:var(--display); font-weight:400; text-wrap:balance; margin:0; line-height:1.12; }}
p {{ margin:0; }}
a {{ color:inherit; }}
img {{ max-width:100%; display:block; }}
:focus-visible {{ outline:2px solid var(--accent); outline-offset:3px; border-radius:2px; }}
.wrap {{ width:var(--wrap); margin-inline:auto; }}
.eyebrow {{ font-size:.72rem; letter-spacing:.22em; text-transform:uppercase; color:var(--fg-3); margin:0; }}

/* ── hero ───────────────────────────────────────────────────────────── */
.hero {{ position:relative; background:var(--violet-900); color:#F2EDFB; overflow:hidden; }}
#weave {{ position:absolute; inset:0; width:100%; height:100%; opacity:.55; }}
.hero-in {{ position:relative; padding:clamp(3.5rem,10vw,7rem) 0 clamp(3rem,7vw,5rem);
  display:flex; flex-direction:column; gap:1.75rem; align-items:flex-start; }}
.hero .eyebrow {{ color:var(--lav); }}
.hero h1 {{ font-size:var(--step-5); letter-spacing:-.01em; max-width:14ch; }}
.hero h1 em {{ font-style:italic; color:var(--lav); }}
.hero-sub {{ font-size:var(--step-1); color:#CFC4E6; max-width:46ch; }}
.hero-facts {{ display:flex; flex-wrap:wrap; gap:.5rem 1.75rem; font-size:.9rem; color:#B6A9D2; }}
.hero-facts span {{ display:inline-flex; align-items:center; gap:.45rem; }}
.dot {{ width:5px; height:5px; border-radius:50%; background:var(--lav); flex:none; }}
.cta-row {{ display:flex; flex-wrap:wrap; gap:.75rem; }}
.btn {{ display:inline-block; padding:.85rem 1.6rem; border-radius:999px; font:inherit;
  font-weight:600; font-size:.92rem; letter-spacing:.03em; text-decoration:none;
  cursor:pointer; border:1px solid transparent;
  transition:transform .18s ease, background .18s ease, border-color .18s ease; }}
.btn-1 {{ background:var(--lav); color:var(--lav-ink); }}
.btn-1:hover {{ background:#CBBEF2; transform:translateY(-2px); }}
.btn-2 {{ border-color:rgba(183,166,235,.45); color:#DED4F5; }}
.btn-2:hover {{ border-color:var(--lav); transform:translateY(-2px); }}

/* ── how it works ───────────────────────────────────────────────────── */
.how {{ background:var(--bg-2); border-block:1px solid var(--line); }}
.how-in {{ padding:clamp(2.5rem,6vw,3.75rem) 0; display:grid; gap:2rem; }}
.steps {{ display:grid; gap:1.5rem; grid-template-columns:repeat(auto-fit,minmax(15rem,1fr)); }}
.step {{ display:grid; gap:.4rem; }}
.step h3 {{ font-size:var(--step-1); }}
.step p {{ color:var(--fg-2); font-size:.94rem; }}
.step .eyebrow {{ color:var(--accent); }}

/* ── gallery ────────────────────────────────────────────────────────── */
.work {{ padding:clamp(3rem,7vw,4.5rem) 0 0; }}
.work-head {{ display:grid; gap:.6rem; margin-bottom:1.75rem; }}
.work-head h2 {{ font-size:var(--step-4); }}
.work-head p {{ color:var(--fg-2); max-width:54ch; }}
.shots {{ display:grid; gap:.85rem; grid-template-columns:repeat(auto-fit,minmax(13rem,1fr)); margin:0; }}
.shot {{
  position:relative; margin:0; aspect-ratio:4/5; border-radius:14px; overflow:hidden;
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:.9rem;
  background:
    linear-gradient(150deg, color-mix(in srgb, var(--cat) 26%, transparent), transparent 62%),
    var(--surface);
  border:1px solid var(--line);
}}
.shot.has-img {{ border-color:transparent; background:var(--surface); }}
.shot img {{ width:100%; height:100%; object-fit:cover; }}
.shot-mark {{
  width:34px; height:34px; border-radius:50%; flex:none;
  border:1.5px solid color-mix(in srgb, var(--cat) 70%, transparent);
  background:color-mix(in srgb, var(--cat) 18%, transparent);
}}
.shot-cap {{
  position:absolute; left:0; right:0; bottom:0; padding:.85rem .9rem .7rem;
  font-size:.78rem; color:#fff; letter-spacing:.01em;
  background:linear-gradient(to top, rgba(20,16,30,.82), transparent);
}}
.shot-label {{
  font-size:.82rem; color:var(--fg-2); text-align:center;
  padding-inline:1rem; letter-spacing:.01em;
}}

/* ── menu ───────────────────────────────────────────────────────────── */
.menu {{ padding:clamp(3rem,7vw,4.5rem) 0; }}
.menu-head {{ display:grid; gap:.75rem; margin-bottom:2rem; }}
.menu-head h2 {{ font-size:var(--step-4); }}
.controls {{ display:flex; flex-wrap:wrap; gap:.9rem; align-items:center;
  padding-bottom:1.25rem; margin-bottom:.5rem; border-bottom:1px solid var(--line); }}
.tabs {{ display:flex; flex-wrap:wrap; gap:.4rem; }}
.tab {{ display:inline-flex; align-items:center; gap:.45rem; font:inherit; font-size:.84rem;
  padding:.5rem .9rem; border-radius:999px; background:transparent; color:var(--fg-2);
  border:1px solid var(--line); cursor:pointer;
  transition:background .16s, color .16s, border-color .16s; }}
.tab:hover {{ border-color:var(--accent); color:var(--fg); }}
.tab.is-on {{ background:var(--accent); border-color:var(--accent); color:var(--accent-ink); }}
.swatch {{ width:8px; height:8px; border-radius:50%; background:var(--cat); flex:none; }}
.tab[data-filter="all"] .swatch {{ display:none; }}
.tab.is-on .swatch {{ box-shadow:0 0 0 2px color-mix(in srgb, var(--accent-ink) 55%, transparent); }}
.tab-n {{ opacity:.65; font-variant-numeric:tabular-nums; }}
.search {{ flex:1 1 12rem; min-width:11rem; font:inherit; font-size:.9rem; padding:.55rem .9rem;
  border-radius:999px; color:var(--fg); background:var(--surface); border:1px solid var(--line); }}
.search::placeholder {{ color:var(--fg-3); }}

.cat + .cat {{ margin-top:3rem; }}
.cat-head {{ display:grid; gap:.3rem; margin:2rem 0 .75rem; }}
.cat-rule {{ width:44px; height:3px; border-radius:2px; background:var(--cat); margin-bottom:.55rem; }}
.cat-title {{ font-size:var(--step-3); }}
.cat-blurb {{ color:var(--fg-2); font-size:.94rem; max-width:52ch; }}
.svc-list {{ list-style:none; margin:0; padding:0; }}
.svc {{ display:flex; gap:1.5rem; align-items:baseline; justify-content:space-between;
  padding:1.05rem 0; border-bottom:1px solid var(--line); }}
.svc-main {{ display:grid; gap:.25rem; }}
.svc-name {{ font-family:var(--body); font-size:1.02rem; font-weight:600; }}
.svc-note {{ color:var(--fg-2); font-size:.87rem; max-width:54ch; }}
.svc-meta {{ display:flex; align-items:baseline; gap:1rem; flex:none; text-align:right; }}
.svc-book {{
  font-size:.78rem; font-weight:600; letter-spacing:.04em; text-transform:uppercase;
  text-decoration:none; color:var(--accent); border:1px solid var(--line);
  padding:.35rem .7rem; border-radius:999px; white-space:nowrap;
  transition:background .16s, color .16s, border-color .16s;
}}
.svc-book:hover {{ background:var(--accent); border-color:var(--accent); color:var(--accent-ink); }}
.svc-dur {{ color:var(--fg-3); font-size:.8rem; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.svc-price {{ font-family:var(--display); font-weight:600; font-size:1.45rem; color:var(--accent);
  font-variant-numeric:tabular-nums; min-width:3.6ch; }}
.empty {{ padding:2.5rem 0; color:var(--fg-2); }}

/* ── add-ons ────────────────────────────────────────────────────────── */
.addons {{ background:var(--bg-2); border-block:1px solid var(--line); }}
.addons-in {{ padding:clamp(2.5rem,6vw,3.75rem) 0; display:grid; gap:1.5rem; }}
.addons h2 {{ font-size:var(--step-3); }}
.addon-list {{ list-style:none; margin:0; padding:0; display:grid; gap:.1rem;
  grid-template-columns:repeat(auto-fit,minmax(17rem,1fr)); }}
.addon {{ display:flex; justify-content:space-between; gap:1rem; align-items:baseline;
  padding:.7rem 0; border-bottom:1px solid var(--line); }}
.addon-name {{ font-size:.94rem; }}
.addon-price {{ font-family:var(--display); font-weight:600; font-size:1.15rem;
  color:var(--accent); font-variant-numeric:tabular-nums; }}

/* ── visit ──────────────────────────────────────────────────────────── */
.visit {{ padding:clamp(3rem,7vw,4.5rem) 0; }}
.visit-grid {{ display:grid; gap:2.5rem; grid-template-columns:repeat(auto-fit,minmax(17rem,1fr)); }}
.visit h2 {{ font-size:var(--step-4); margin-bottom:.6rem; }}
.visit p {{ color:var(--fg-2); }}
.info dt {{ font-size:.72rem; letter-spacing:.2em; text-transform:uppercase; color:var(--fg-3); }}
.info dd {{ margin:.25rem 0 1.25rem; font-size:1.02rem; }}

footer {{ background:var(--violet-900); color:#B6A9D2; padding:3rem 0; }}
.foot-in {{ display:flex; flex-wrap:wrap; gap:1.25rem; justify-content:space-between; align-items:center; }}
.foot-name {{ font-family:var(--display); font-size:1.7rem; color:#F2EDFB; }}
footer small {{ font-size:.82rem; }}

.book-bar {{ position:fixed; left:0; right:0; bottom:0; z-index:20; display:none;
  padding:.7rem 1.25rem calc(.7rem + env(safe-area-inset-bottom));
  background:var(--violet-800); border-top:1px solid var(--violet-700); }}
.book-bar .btn {{ display:block; text-align:center; }}
@media (max-width:640px) {{
  .book-bar {{ display:block; }}
  body {{ padding-bottom:4.75rem; }}
  .svc {{ flex-direction:column; gap:.5rem; align-items:flex-start; }}
  .svc-meta {{ flex-direction:row-reverse; justify-content:flex-start; gap:.85rem; width:100%; }}
  .svc-price {{ font-size:1.3rem; }}
}}
@media (prefers-reduced-motion:reduce) {{
  *,*::before,*::after {{ animation-duration:.01ms !important; transition-duration:.01ms !important; }}
}}
</style>

<header class="hero">
  <canvas id="weave" aria-hidden="true"></canvas>
  <div class="wrap hero-in">
    <p class="eyebrow">Silver Spring, Maryland</p>
    <h1>Braids and locs, <em>done properly.</em></h1>
    <p class="hero-sub">Protective styles, natural locs and gentle kids styling by Slayed Che. Book the style you want, see the price before you sit down.</p>
    <div class="hero-facts">
      <span><i class="dot"></i>{total} services</span>
      <span><i class="dot"></i>Kids welcome</span>
      <span><i class="dot"></i>Travel available</span>
    </div>
    <div class="cta-row">
      <a class="btn btn-1" href="book.html">Book an appointment</a>
      <a class="btn btn-2" href="#menu">See prices</a>
      <a class="btn btn-2" href="{IG}" target="_blank" rel="noopener">@{IG_HANDLE}</a>
    </div>
  </div>
</header>

<section class="how">
  <div class="wrap how-in">
    <div>
      <p class="eyebrow">Booking</p>
      <h2 style="font-size:var(--step-3);margin-top:.4rem">Three things before you come</h2>
    </div>
    <div class="steps">
      <div class="step">
        <p class="eyebrow">First</p>
        <h3>Pick your style</h3>
        <p>Every style below lists its price and how long it takes, so you can plan your day around it.</p>
      </div>
      <div class="step">
        <p class="eyebrow">Second</p>
        <h3>Text your hair color</h3>
        <p>For any style using braiding hair, send the color you want after you book so it is ready when you arrive.</p>
      </div>
      <div class="step">
        <p class="eyebrow">Third</p>
        <h3>Pay your deposit</h3>
        <p>A deposit holds the chair. It comes off your total on the day of the appointment.</p>
      </div>
    </div>
  </div>
</section>

<section class="work wrap">
  <div class="work-head">
    <p class="eyebrow">The work</p>
    <h2>Recent styles</h2>
    <p>{'A look at recent work.' if have_photos else 'Photos go here. Each slot is a style from the menu below, so it is clear which shots to add.'}</p>
  </div>
  <div class="shots">
{chr(10).join(tiles)}
  </div>
</section>

<main class="menu wrap" id="menu">
  <div class="menu-head">
    <p class="eyebrow">Price list</p>
    <h2>Every style, every price</h2>
    <p style="color:var(--fg-2);max-width:56ch">Prices are the starting point for each style. Extra length and add-ons are listed further down.</p>
  </div>

  <div class="controls">
    <div class="tabs" role="group" aria-label="Filter services by category">
      {"".join(tabs)}
    </div>
    <input class="search" id="q" type="search" placeholder="Search a style…" aria-label="Search styles">
  </div>

  <div id="results">
{chr(10).join(sections)}
  </div>
  <p class="empty" id="empty" hidden>No styles match that search. Try “knotless”, “locs” or “kids”.</p>
</main>

<section class="addons">
  <div class="wrap addons-in">
    <div>
      <p class="eyebrow">Add-ons</p>
      <h2>Add to any appointment</h2>
    </div>
    <ul class="addon-list">
{addon_rows}
    </ul>
  </div>
</section>

<section class="visit wrap">
  <div class="visit-grid">
    <div>
      <p class="eyebrow">The studio</p>
      <h2>Come see me</h2>
      <p>A private studio in Silver Spring. One client at a time, so the chair is yours for the whole appointment.</p>
      <p style="margin-top:1.5rem"><a class="btn btn-1" href="book.html">Book an appointment</a></p>
    </div>
    <dl class="info">
      <dt>Address</dt><dd>{ADDR}</dd>
      <dt>Booking</dt><dd>Online, any time</dd>
      <dt>Deposit</dt><dd>Required to hold your chair</dd>
      <dt>Travel</dt><dd>Available for $50</dd>
      <dt>Instagram</dt><dd><a href="{IG}" target="_blank" rel="noopener">@{IG_HANDLE}</a></dd>
    </dl>
  </div>
</section>

<footer>
  <div class="wrap foot-in">
    <span class="foot-name">Slayed Che</span>
    <small>{ADDR} &nbsp;·&nbsp; <a href="{IG}" target="_blank" rel="noopener">@{IG_HANDLE}</a></small>
  </div>
</footer>

<div class="book-bar"><a class="btn btn-1" href="book.html">Book an appointment</a></div>

<script>
(function () {{
  var tabs = document.querySelectorAll('.tab');
  var q = document.getElementById('q');
  var empty = document.getElementById('empty');
  var cats = document.querySelectorAll('.cat');
  var filter = 'all';

  function apply() {{
    var term = q.value.trim().toLowerCase();
    var shown = 0;
    cats.forEach(function (cat) {{
      var inCat = filter === 'all' || cat.dataset.cat === filter;
      var hits = 0;
      cat.querySelectorAll('.svc').forEach(function (row) {{
        var match = inCat && (!term || row.dataset.name.indexOf(term) !== -1);
        row.hidden = !match;
        if (match) hits++;
      }});
      cat.hidden = hits === 0;
      shown += hits;
    }});
    empty.hidden = shown !== 0;
  }}

  tabs.forEach(function (t) {{
    t.addEventListener('click', function () {{
      filter = t.dataset.filter;
      tabs.forEach(function (o) {{
        var on = o === t;
        o.classList.toggle('is-on', on);
        o.setAttribute('aria-pressed', on ? 'true' : 'false');
      }});
      apply();
    }});
  }});
  q.addEventListener('input', apply);
}})();

// Hero: three strands crossing over one another, the way a braid is built.
(function () {{
  var c = document.getElementById('weave');
  if (!c || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var x = c.getContext('2d'), w, h, t = 0, raf;

  function size() {{
    var r = c.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2);
    w = r.width; h = r.height;
    c.width = w * d; c.height = h * d; x.setTransform(d, 0, 0, d, 0, 0);
  }}

  function draw() {{
    x.clearRect(0, 0, w, h);
    for (var s = 0; s < 3; s++) {{
      x.beginPath();
      for (var px = -20; px <= w + 20; px += 6) {{
        var phase = px / 190 + t + s * (Math.PI * 2 / 3);
        var y = h * 0.55 + Math.sin(phase) * (h * 0.17) + Math.sin(phase * 0.5) * (h * 0.05);
        px === -20 ? x.moveTo(px, y) : x.lineTo(px, y);
      }}
      x.strokeStyle = 'rgba(183,166,235,' + (0.16 + s * 0.06) + ')';
      x.lineWidth = 1.1 + s * 0.5;
      x.stroke();
    }}
    t += 0.0016;
    raf = requestAnimationFrame(draw);
  }}

  size(); draw();
  addEventListener('resize', size);
  document.addEventListener('visibilitychange', function () {{
    if (document.hidden) cancelAnimationFrame(raf); else draw();
  }});
}})();
</script>
'''

io.open('index.html', 'w', encoding='utf-8').write(HTML)

# Share the exact stylesheet with book.html so the two pages cannot drift.
CSS = HTML.split('<style>', 1)[1].split('</style>', 1)[0]
print(f"wrote index.html {len(HTML)} bytes | {total} services | "
      f"{len(D['gallery'])} gallery slots | photos embedded: {n_photos or 'none yet (placeholders)'}")

# ── booking page ──────────────────────────────────────────────────────────
# Built from Acuity's supported embed path, which needs no API key, no server
# and no CORS. Constraints below are not stylistic — each one comes from
# reading embed.js and Acuity's own help docs:
#
#  * The <script> MUST come after the <iframe>. embed.js is a bare IIFE that
#    scans document.getElementsByTagName("iframe") exactly once at parse time.
#    There is no MutationObserver, no DOMContentLoaded — an iframe that does
#    not exist yet is never wired up and never auto-resizes.
#  * No fixed height and no scrolling wrapper on the iframe. embed.js applies
#    `height:Npx !important` from the child's `sizing:N` postMessage; Acuity
#    documents that a frame shorter than the scheduler causes booking glitches
#    on phones. Let the frame grow and the PAGE scroll.
#  * src uses the canonical slayedche.as.me URL. The owner=17179667 form works
#    but 302-redirects, costing a hop.
#  * embed.js copies appointmentType (and name/email/phone/datetime) from THIS
#    page's query string onto the iframe src, which is what makes the
#    per-service "Book" links open on the right service.
BOOK_HTML = f'''<title>Book an appointment — Slayed Che</title>
<meta name="description" content="Book braids, locs or a protective style with Slayed Che in Silver Spring, Maryland.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
{CSS}
.bookwrap {{ padding:clamp(2rem,5vw,3rem) 0 4rem; }}
.bookbar {{
  display:flex; flex-wrap:wrap; gap:1rem; align-items:baseline;
  justify-content:space-between; margin-bottom:1.5rem;
}}
.back {{ font-size:.85rem; color:var(--fg-2); text-decoration:none; }}
.back:hover {{ color:var(--accent); }}
.sched {{
  width:100%; border:0; display:block; min-height:820px;
  background:var(--surface); border-radius:14px;
}}
.fallback {{ margin-top:1.25rem; font-size:.88rem; color:var(--fg-2); }}
</style>

<header class="hero">
  <div class="wrap hero-in" style="padding-block:clamp(2.25rem,6vw,3.5rem);gap:1rem">
    <p class="eyebrow">Slayed Che</p>
    <h1 style="font-size:clamp(2.2rem,6vw,3.4rem);max-width:18ch">Book an appointment</h1>
    <p class="hero-sub" style="font-size:1.05rem">Pick your style, then a day and time that works.</p>
  </div>
</header>

<main class="wrap bookwrap">
  <div class="bookbar">
    <a class="back" href="./">&larr; Back to prices</a>
    <span style="font-size:.85rem;color:var(--fg-3)">{ADDR}</span>
  </div>

  <iframe
    class="sched"
    title="Booking calendar for Slayed Che"
    src="https://slayedche.as.me/schedule/ad5aad20"
    frameBorder="0"></iframe>
  <script src="https://embed.acuityscheduling.com/js/embed.js" type="text/javascript"></script>

  <p class="fallback">
    Calendar not loading? <a href="{BOOK}" target="_blank" rel="noopener">Open the booking page directly</a>.
  </p>
</main>

<footer>
  <div class="wrap foot-in">
    <span class="foot-name">Slayed Che</span>
    <small>{ADDR} &nbsp;·&nbsp; <a href="{IG}" target="_blank" rel="noopener">@{IG_HANDLE}</a></small>
  </div>
</footer>
'''

io.open('book.html', 'w', encoding='utf-8').write(BOOK_HTML)
print(f"wrote book.html {len(BOOK_HTML)} bytes")
