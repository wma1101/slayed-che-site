# Slayed Che — website (front end)

Concept site to show the stylist. **Live preview:**
https://claude.ai/code/artifact/4e13d427-b1fb-4d9d-b49b-4d38c4c742e2

```
index.html          the site (single file, no dependencies, opens anywhere)
data.json           every service, add-on, colour and gallery slot
build.py            regenerates index.html from data.json
fonts/*.b64         Halant, embedded (see "Typeface" below)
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

Her Acuity page has **no images at all** — every one of the 38 services has an
empty `image` field, and there is no logo or header photo. So there was nothing
of hers to pull in. Nothing on the site is stock: on a stylist's site every
photo reads as *her work*, and braid quality is exactly what a client is
judging, so a stock shot would be a false claim about what they will get.

The gallery is built and waiting. Each slot names a real style from her menu, so
she knows which shots to take. To fill one, drop the image in the project and
set its `src` in `data.json`:

```json
{"style":"Loc extensions","cat":"natural locs","src":"photos/loc-extensions.jpg"}
```

Then `python3 build.py`. A slot with a `src` renders the photo; a slot without
one keeps the styled placeholder, so it can be done a few at a time.

Best single move: ask her for her Instagram handle. That is already her
portfolio, and it likely fills the whole gallery at once.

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

### Why the font is embedded as base64
Acuity loads Halant from Google Fonts. The preview host blocks external font
CDNs, and a blocked webfont does not error — it silently falls back to
something else, so the page would look right on my machine and wrong on her
phone. Both weights are inlined instead (10.7 KB each, latin subset).
- Light and dark themes are both designed; it follows the phone's setting.
- The hero animation is three strands crossing over one another, the way a braid
  is actually built. It stops for `prefers-reduced-motion` and when the tab is
  hidden.
- The price list is the center of the page, because that is what clients
  actually scan for. It filters by category and searches by name — 38 services
  is too many to read as a flat wall.
- Mobile gets a sticky "Book an appointment" bar. Most of her traffic will be
  on a phone from Instagram.

## Next, when you're ready for the backend

The Acuity link already works, so the honest options are:

1. **Leave booking with Acuity** (recommended to start). Embed her scheduler in
   a `/book` page so clients never visibly leave the site. Zero migration risk.
2. **Acuity API** for a native booking flow on the site. Needs her API
   credentials; availability, deposits and reminders stay in Acuity.
3. **Replace Acuity** — only worth it if she is paying for it and wants out.
   Much larger job: calendar, payments, reminders, no-show handling.
