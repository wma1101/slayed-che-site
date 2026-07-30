# Slayed Che — website (front end)

Concept site to show the stylist. **Live preview:**
https://claude.ai/code/artifact/4e13d427-b1fb-4d9d-b49b-4d38c4c742e2

```
index.html          the price list / home page
book.html           the booking page, with her Acuity scheduler embedded
data.json           every service, add-on, colour and gallery slot
build.py            regenerates index.html from data.json
photos/             drop her photos here, the build picks them up
fonts/*.b64         Halant, embedded (see design notes)
tools/fetch-font.sh re-downloads the font if Google bumps its version
```

Open `index.html` in a browser. To change a price, edit `data.json` and run
`python3 build.py` — the page is generated so prices can never drift from the
data by hand-editing two places.

---

## Where the content came from

All of it is **her real data**, pulled from the live Acuity page
(`slayedche.as.me/schedule/ad5aad20`, owner `17179667`) — not invented:

- **38 services** across her own four categories (protective styles, natural
  locs, kids styles, treatments), each with her exact price and duration.
- **10 add-ons** with exact prices.
- Address: 13824 Outlet Dr, Silver Spring, MD 20904.
- Every "Book" button points at her existing Acuity link, so the site is
  functional today without any backend work.

Two edits worth knowing about:

1. **One duplicate removed.** Acuity has "Knotless braids — smedium" twice at
   $190, ids `45652929` and `45652986`. The site shows it once. She may want to
   delete one in Acuity.
2. **Her service notes were lightly copy-edited** for spelling and casing only,
   never for meaning — e.g. "depending on design prices may veri" became "Price
   varies with the design", and "fulumi braids" became "fulani braids". Her
   actual workflow instruction ("text me the hair color you want") is kept
   throughout because it is load-bearing.

## What is a placeholder — confirm with her before this goes live

- **No photos.** See "Adding photos" below — the gallery is built and waiting.
- **"A deposit holds the chair."** Acuity has `paymentRequired: true` on her
  services, so a deposit *is* required — but the amount and the refund rule are
  not published on the booking page. Get her exact policy.
- **Cancellation, late and no-show policy** — not stated anywhere in her Acuity
  data. Currently absent from the site rather than guessed. She almost
  certainly wants one here.
- **Hours** are not published in her booking data, so the site says "Book
  online, any time" instead of inventing a schedule.
- **No phone, email or socials** are exposed in the Acuity data. Worth adding —
  an Instagram feed especially, for this kind of business.

## Adding photos

**Drop files in `photos/` and run `python3 build.py`.** That is the whole
process — no JSON editing. Name a file after a style and it lands in that slot
(`knotless-braids-medium.jpg`); anything unnamed fills remaining slots in order,
so dumping in 8 photos also works. Slots without a photo keep their styled
placeholder, so it can be done a few at a time. See `photos/README.md`.

Photos are embedded into `index.html` as data URIs rather than linked, so the
page stays a single file that works from disk, over email, or on a host that
blocks external images. Resize before dropping them in — roughly 1200px on the
long edge, under 300 KB each.

### Why the photos have to be supplied by hand

Two sources were tried and neither can provide them:

1. **Acuity has no images at all.** All 38 services have an empty `image`
   field, and there is no logo or header photo.
2. **Instagram cannot be read.** `@iamslayedche` is linked from the site, but
   Instagram serves a JS shell with no profile data, no `og:` tags and no media
   URLs to anything not logged in. Even with URLs it would not help: Instagram
   CDN links are signed and expire, and the preview host blocks external
   images, so the gallery would break.

**Nothing on the site is stock.** On a stylist's site every photo reads as *her
work*, and braid quality is exactly what a client is judging, so a stock shot
would be a false claim about what they will get.

The practical route is her camera roll, or screenshots from her own Instagram
posts.

## Design notes

- **The palette is hers, not mine.** She colour-codes her four categories in
  Acuity, and those exact values are used here: lavender `#B7A6EB` for
  protective styles, red `#B6291F` for natural locs, green `#3DBE8B` for kids
  styles, yellow `#FCE77B` for treatments. Lavender carries 23 of her 38
  services, so it leads as the brand accent; the other three stay as category
  markers on the section rules and filter dots, meaning exactly what they mean
  in her calendar. The violet-black ground was chosen to make that lavender
  work.
- **Typeface is hers too.** Acuity is set to Halant, so the site uses Halant.

  Acuity loads it from Google Fonts; here it is embedded as base64 instead
  (10.7 KB per weight, latin subset). A blocked webfont does not error, it
  silently falls back — so linking it would have looked correct on my machine
  and wrong on her phone.
- Light and dark themes are both designed; it follows the phone's setting.
- The hero animation is three strands crossing over one another, the way a braid
  is actually built. It stops for `prefers-reduced-motion` and when the tab is
  hidden.
- The price list is the center of the page, because that is what clients
  actually scan for. It filters by category and searches by name — 38 services
  is too many to read as a flat wall.
- Mobile gets a sticky "Book an appointment" bar. Most of her traffic will be
  on a phone from Instagram.

## Acuity connection — done, and why it is built this way

`book.html` embeds her live scheduler. **No API key, no server, no plan
upgrade**, and it cannot go stale: Acuity server-renders her whole catalogue on
every request, so anything she edits there appears immediately.

Each service row on the price list links to `book.html?appointmentType=<id>`
with her real Acuity id, and embed.js copies that param onto the iframe, so the
scheduler opens on that exact service.

Four constraints in `book.html` are load-bearing. They come from reading
`embed.js` and Acuity's help docs, not from taste — do not "tidy" them away:

1. **The `<script>` must come after the `<iframe>`.** embed.js is a bare IIFE
   that scans `document.getElementsByTagName("iframe")` once at parse time.
   No MutationObserver, no DOMContentLoaded. An iframe injected later (a modal,
   a tab, lazy-loading) is never registered and never auto-resizes.
2. **No fixed height, no scrolling wrapper.** The child posts `sizing:N` and
   embed.js applies `height:Npx !important`. Acuity documents that a frame
   shorter than the scheduler causes booking glitches on phones. `min-height`
   only, and let the page scroll.
3. **Canonical `slayedche.as.me` src.** The `owner=17179667` form works but
   302-redirects, costing a hop.
4. **If a sticky top header is ever added**, put `data-offset-top="<px>"` on the
   iframe. embed.js subtracts it from every auto-scroll, otherwise each step of
   the booking flow scrolls the scheduler under the header. This attribute is
   not in Acuity's public docs — it is only visible in the script source.

### Why not the REST API
Acuity's own docs rule it out for a static site, in writing: *"You must make API
requests from your own or an external server... Acuity does not support cross
origin requests as client side requests expose any authentication that you're
using."* Confirmed empirically — the API returns 401 with zero
`Access-Control-*` headers, and the CORS preflight fails too, so the browser
aborts before the request is even sent.

It is also gated and dangerous:

- **API access requires the Premium plan** ($49/mo annual). Check what she is
  on; Starter and Standard do not expose a key at all.
- **The key is account-wide and unscoped.** It can read every client's name,
  email and phone, read all appointments, and cancel or reschedule them. There
  is no read-only variant. Shipping it in client-side JS publishes it.
- **The API cannot take a deposit anyway** — payment endpoints are read-only,
  and `POST /appointments` accepts no card or payment token.

So a native on-site booking flow would need a small server (a Vercel or
Cloudflare function holding the key), and would still hand payment back to
Acuity. That is a real project, and it buys very little over the embed.

### Prefill links, for Instagram campaigns
Her scheduler accepts `firstName`, `lastName`, `email`, `phone`,
`appointmentType`, `datetime`, `certificate` and `field:<id>` as query params,
and embed.js forwards them from the parent page. So a story link like
`book.html?appointmentType=9104155` opens straight into knotless braids.
