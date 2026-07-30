#!/usr/bin/env python3
"""Build index.html from data.json.

Keeping the page generated means prices and durations can never drift from the
source data by hand-editing. Re-run after touching data.json:  python3 build.py
"""
import json, io, html

D = json.load(io.open('data.json', encoding='utf-8'))
BOOK = "https://slayedche.as.me/schedule/ad5aad20"
ADDR = "13824 Outlet Dr, Silver Spring, MD 20904"


def money(p):
    return f"${int(p)}" if float(p).is_integer() else f"${p:.2f}"


def rows(items):
    out = []
    for it in items:
        note = f'<p class="svc-note">{html.escape(it["note"])}</p>' if it.get('note') else ''
        dur = f'<span class="svc-dur">{html.escape(it["duration"])}</span>' if it.get('duration') else ''
        out.append(f'''        <li class="svc" data-name="{html.escape(it['name'].lower())}">
          <div class="svc-main">
            <h4 class="svc-name">{html.escape(it['name'])}</h4>
            {note}
          </div>
          <div class="svc-meta">{dur}<span class="svc-price">{money(it['price'])}</span></div>
        </li>''')
    return "\n".join(out)


sections = []
for c in D['categories']:
    sections.append(f'''      <section class="cat" data-cat="{html.escape(c['key'])}" aria-labelledby="h-{html.escape(c['key']).replace(' ','-')}">
        <header class="cat-head">
          <h3 class="cat-title" id="h-{html.escape(c['key']).replace(' ','-')}">{html.escape(c['label'])}</h3>
          <p class="cat-blurb">{html.escape(c['blurb'])}</p>
        </header>
        <ul class="svc-list">
{rows(c['items'])}
        </ul>
      </section>''')

tabs = ['<button class="tab is-on" data-filter="all" type="button" aria-pressed="true">Everything</button>']
for c in D['categories']:
    tabs.append(f'<button class="tab" data-filter="{html.escape(c["key"])}" type="button" aria-pressed="false">'
                f'{html.escape(c["label"])} <span class="tab-n">{len(c["items"])}</span></button>')

addon_rows = "\n".join(
    f'''          <li class="addon">
            <span class="addon-name">{html.escape(a['name'])}</span>
            <span class="addon-price">{money(a['price'])}</span>
          </li>''' for a in D['addons'])

total = sum(len(c['items']) for c in D['categories'])

HTML = f'''<title>Slayed Che — Braids, Locs &amp; Protective Styles in Silver Spring</title>
<meta name="description" content="Protective styles, natural locs and kids styling by Slayed Che in Silver Spring, Maryland. See the full price list and book online.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
/* ── tokens ─────────────────────────────────────────────────────────────
   Ground: deep aubergine. Accent: brass, taken from the gold cuffs and
   beads that live in this work. Neutrals carry a mauve bias so nothing
   reads as default grey.                                                */
:root {{
  --plum-900:#150810; --plum-800:#1E0C18; --plum-700:#2B1226; --plum-600:#3A1A33;
  --brass:#C08B3E; --brass-lt:#E0B063;
  --cream:#FAF5F2; --blush:#EFE0DA; --mauve:#8A7079;

  --bg:var(--cream); --bg-2:#F3E9E4; --surface:#FFFFFF;
  --fg:var(--plum-900); --fg-2:#5C4650; --fg-3:var(--mauve);
  --line:#E3D2CB; --accent:#8A5A16; --accent-ink:#FFFFFF;

  --display:"Didot","Bodoni 72","Bodoni MT","Playfair Display",Georgia,serif;
  --body:"Avenir Next","Avenir","Segoe UI",system-ui,-apple-system,sans-serif;

  --step-0:1rem; --step-1:1.2rem; --step-2:1.5rem; --step-3:2rem;
  --step-4:clamp(2.4rem,5vw,3.4rem); --step-5:clamp(3.2rem,9vw,6.5rem);
  --wrap:min(1080px,100% - 2.5rem);
}}
@media (prefers-color-scheme:dark) {{
  :root {{
    --bg:var(--plum-900); --bg-2:var(--plum-800); --surface:var(--plum-700);
    --fg:#F6ECE9; --fg-2:#CDB6BF; --fg-3:#9C8290;
    --line:#3E2135; --accent:var(--brass-lt); --accent-ink:var(--plum-900);
  }}
}}
:root[data-theme="dark"] {{
  --bg:var(--plum-900); --bg-2:var(--plum-800); --surface:var(--plum-700);
  --fg:#F6ECE9; --fg-2:#CDB6BF; --fg-3:#9C8290;
  --line:#3E2135; --accent:var(--brass-lt); --accent-ink:var(--plum-900);
}}
:root[data-theme="light"] {{
  --bg:var(--cream); --bg-2:#F3E9E4; --surface:#FFFFFF;
  --fg:var(--plum-900); --fg-2:#5C4650; --fg-3:var(--mauve);
  --line:#E3D2CB; --accent:#8A5A16; --accent-ink:#FFFFFF;
}}

*,*::before,*::after {{ box-sizing:border-box; }}
body {{
  margin:0; background:var(--bg); color:var(--fg);
  font-family:var(--body); font-size:var(--step-0); line-height:1.6;
  -webkit-font-smoothing:antialiased;
}}
h1,h2,h3,h4 {{ font-family:var(--display); font-weight:400; text-wrap:balance; margin:0; line-height:1.08; }}
p {{ margin:0; }}
a {{ color:inherit; }}
:focus-visible {{ outline:2px solid var(--accent); outline-offset:3px; border-radius:2px; }}
.wrap {{ width:var(--wrap); margin-inline:auto; }}
.eyebrow {{
  font-size:.72rem; letter-spacing:.22em; text-transform:uppercase;
  color:var(--fg-3); margin:0;
}}

/* ── hero ───────────────────────────────────────────────────────────── */
.hero {{ position:relative; background:var(--plum-900); color:#F6ECE9; overflow:hidden; }}
#weave {{ position:absolute; inset:0; width:100%; height:100%; opacity:.5; }}
.hero-in {{
  position:relative; padding:clamp(3.5rem,10vw,7rem) 0 clamp(3rem,7vw,5rem);
  display:flex; flex-direction:column; gap:1.75rem; align-items:flex-start;
}}
.hero .eyebrow {{ color:var(--brass-lt); }}
.hero h1 {{ font-size:var(--step-5); letter-spacing:-.015em; max-width:14ch; }}
.hero h1 em {{ font-style:italic; color:var(--brass-lt); }}
.hero-sub {{ font-size:var(--step-1); color:#D6BFC9; max-width:46ch; }}
.hero-facts {{ display:flex; flex-wrap:wrap; gap:.5rem 1.75rem; font-size:.9rem; color:#C3A7B3; }}
.hero-facts span {{ display:inline-flex; align-items:center; gap:.45rem; }}
.dot {{ width:5px; height:5px; border-radius:50%; background:var(--brass); flex:none; }}
.cta-row {{ display:flex; flex-wrap:wrap; gap:.75rem; }}
.btn {{
  display:inline-block; padding:.85rem 1.6rem; border-radius:999px;
  font:inherit; font-weight:600; font-size:.92rem; letter-spacing:.03em;
  text-decoration:none; cursor:pointer; border:1px solid transparent;
  transition:transform .18s ease, background .18s ease, color .18s ease;
}}
.btn-1 {{ background:var(--brass); color:var(--plum-900); }}
.btn-1:hover {{ background:var(--brass-lt); transform:translateY(-2px); }}
.btn-2 {{ border-color:rgba(224,176,99,.45); color:#EBD6C6; }}
.btn-2:hover {{ border-color:var(--brass-lt); transform:translateY(-2px); }}

/* ── how it works ───────────────────────────────────────────────────── */
.how {{ background:var(--bg-2); border-block:1px solid var(--line); }}
.how-in {{ padding:clamp(2.5rem,6vw,3.75rem) 0; display:grid; gap:2rem; }}
.steps {{ display:grid; gap:1.5rem; grid-template-columns:repeat(auto-fit,minmax(15rem,1fr)); }}
.step {{ display:grid; gap:.4rem; }}
.step h3 {{ font-size:var(--step-1); }}
.step p {{ color:var(--fg-2); font-size:.94rem; }}
.step .eyebrow {{ color:var(--accent); }}

/* ── menu ───────────────────────────────────────────────────────────── */
.menu {{ padding:clamp(3rem,7vw,4.5rem) 0; }}
.menu-head {{ display:grid; gap:.75rem; margin-bottom:2rem; }}
.menu-head h2 {{ font-size:var(--step-4); }}
.controls {{
  display:flex; flex-wrap:wrap; gap:.9rem; align-items:center;
  padding-bottom:1.25rem; margin-bottom:.5rem; border-bottom:1px solid var(--line);
}}
.tabs {{ display:flex; flex-wrap:wrap; gap:.4rem; }}
.tab {{
  font:inherit; font-size:.84rem; padding:.5rem .9rem; border-radius:999px;
  background:transparent; color:var(--fg-2); border:1px solid var(--line);
  cursor:pointer; transition:background .16s, color .16s, border-color .16s;
}}
.tab:hover {{ border-color:var(--accent); color:var(--fg); }}
.tab.is-on {{ background:var(--accent); border-color:var(--accent); color:var(--accent-ink); }}
.tab-n {{ opacity:.65; font-variant-numeric:tabular-nums; margin-left:.15rem; }}
.search {{
  flex:1 1 12rem; min-width:11rem; font:inherit; font-size:.9rem;
  padding:.55rem .9rem; border-radius:999px; color:var(--fg);
  background:var(--surface); border:1px solid var(--line);
}}
.search::placeholder {{ color:var(--fg-3); }}

.cat + .cat {{ margin-top:3rem; }}
.cat-head {{ display:grid; gap:.3rem; margin:2rem 0 .75rem; }}
.cat-title {{ font-size:var(--step-3); }}
.cat-blurb {{ color:var(--fg-2); font-size:.94rem; max-width:52ch; }}
.svc-list {{ list-style:none; margin:0; padding:0; }}
.svc {{
  display:flex; gap:1.5rem; align-items:baseline; justify-content:space-between;
  padding:1.05rem 0; border-bottom:1px solid var(--line);
}}
.svc-main {{ display:grid; gap:.25rem; }}
.svc-name {{ font-family:var(--body); font-size:1.02rem; font-weight:600; letter-spacing:.005em; }}
.svc-note {{ color:var(--fg-2); font-size:.87rem; max-width:54ch; }}
.svc-meta {{ display:flex; align-items:baseline; gap:1rem; flex:none; text-align:right; }}
.svc-dur {{ color:var(--fg-3); font-size:.8rem; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.svc-price {{
  font-family:var(--display); font-size:1.4rem; color:var(--accent);
  font-variant-numeric:tabular-nums; min-width:3.6ch;
}}
.empty {{ padding:2.5rem 0; color:var(--fg-2); }}

/* ── add-ons ────────────────────────────────────────────────────────── */
.addons {{ background:var(--bg-2); border-block:1px solid var(--line); }}
.addons-in {{ padding:clamp(2.5rem,6vw,3.75rem) 0; display:grid; gap:1.5rem; }}
.addons h2 {{ font-size:var(--step-3); }}
.addon-list {{
  list-style:none; margin:0; padding:0; display:grid; gap:.1rem;
  grid-template-columns:repeat(auto-fit,minmax(17rem,1fr));
}}
.addon {{
  display:flex; justify-content:space-between; gap:1rem; align-items:baseline;
  padding:.7rem 0; border-bottom:1px solid var(--line);
}}
.addon-name {{ font-size:.94rem; }}
.addon-price {{ font-family:var(--display); font-size:1.15rem; color:var(--accent); font-variant-numeric:tabular-nums; }}

/* ── visit ──────────────────────────────────────────────────────────── */
.visit {{ padding:clamp(3rem,7vw,4.5rem) 0; }}
.visit-grid {{ display:grid; gap:2.5rem; grid-template-columns:repeat(auto-fit,minmax(17rem,1fr)); }}
.visit h2 {{ font-size:var(--step-4); margin-bottom:.6rem; }}
.visit p {{ color:var(--fg-2); }}
.info dt {{ font-size:.72rem; letter-spacing:.2em; text-transform:uppercase; color:var(--fg-3); }}
.info dd {{ margin:.25rem 0 1.25rem; font-size:1.02rem; }}

/* ── footer ─────────────────────────────────────────────────────────── */
footer {{ background:var(--plum-900); color:#C3A7B3; padding:3rem 0; }}
.foot-in {{ display:flex; flex-wrap:wrap; gap:1.25rem; justify-content:space-between; align-items:center; }}
.foot-name {{ font-family:var(--display); font-size:1.6rem; color:#F6ECE9; }}
footer small {{ font-size:.82rem; }}

/* ── sticky mobile book bar ─────────────────────────────────────────── */
.book-bar {{
  position:fixed; left:0; right:0; bottom:0; z-index:20; display:none;
  padding:.7rem 1.25rem calc(.7rem + env(safe-area-inset-bottom));
  background:var(--plum-800); border-top:1px solid var(--plum-600);
}}
.book-bar .btn {{ display:block; text-align:center; }}
@media (max-width:640px) {{
  .book-bar {{ display:block; }}
  body {{ padding-bottom:4.75rem; }}
  .svc {{ flex-direction:column; gap:.5rem; align-items:flex-start; }}
  .svc-meta {{ flex-direction:row-reverse; justify-content:flex-start; gap:.85rem; width:100%; }}
  .svc-price {{ font-size:1.25rem; }}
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
      <a class="btn btn-1" href="{BOOK}" target="_blank" rel="noopener">Book an appointment</a>
      <a class="btn btn-2" href="#menu">See prices</a>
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
      <p style="margin-top:1.5rem"><a class="btn btn-1" href="{BOOK}" target="_blank" rel="noopener">Book an appointment</a></p>
    </div>
    <dl class="info">
      <dt>Address</dt><dd>{ADDR}</dd>
      <dt>Booking</dt><dd>Online, any time</dd>
      <dt>Deposit</dt><dd>Required to hold your chair</dd>
      <dt>Travel</dt><dd>Available for $50</dd>
    </dl>
  </div>
</section>

<footer>
  <div class="wrap foot-in">
    <span class="foot-name">Slayed Che</span>
    <small>{ADDR}</small>
  </div>
</footer>

<div class="book-bar"><a class="btn btn-1" href="{BOOK}" target="_blank" rel="noopener">Book an appointment</a></div>

<script>
// Filter + search over the price list.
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

// Hero background: three strands crossing over one another, the way a braid
// is actually built. Slow and low-contrast so it stays background.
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
      x.strokeStyle = 'rgba(192,139,62,' + (0.16 + s * 0.05) + ')';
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
print("wrote index.html", len(HTML), "bytes |", total, "services")
