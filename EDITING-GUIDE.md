# Tuk Or Walk: Editing Guide (for non-developers)

You can change almost everything on the site with Notepad (or any text editor) and GitHub. You do not need to know how to code.
Follow the steps exactly and change only the words and links, never the < > symbols.

## 0. The 60-second workflow

1. Open the file you want to change in your project folder (or on GitHub, press the pencil icon).
2. Search for the words **EDIT HERE** (Ctrl+F). Those notes tell you what each part does.
3. Change the text, link or image address. Keep the quote marks `"` around values.
4. If you changed a trip, gallery or country list in the `data` folder, run `python3 tools/build.py` (Cloudflare also runs it for you on every deploy).
5. Save, commit and push to GitHub. Cloudflare publishes it in about a minute.
6. Open the live site and press Ctrl+Shift+R (hard refresh) to check.

> Tip: keep a copy of the folder before big changes. If something breaks, undo with GitHub's "Revert".

## 1. Edit the Homepage Top Header (hero slider)

**File:** `index.html`. Search for `EDIT HERE: TOP HERO SLIDER`.

Each slide is one block that starts with `<div class="hero-thumb"` and ends with `</div>`. Inside each block:

| What you want to change | Where in the block |
|---|---|
| The BIG background photo | `data-bg="https://...webp"` |
| The big headline (use `<br>` for a new line) | `data-title="Fireworks Finale<br>near Wat Arun"` |
| The small line above the headline | `data-kicker="Bangkok · Vijit Chao Phraya 2026"` |
| The sentence under the headline | `data-lede="..."` |
| The small thumbnail photo | `src="..."` (same address as data-bg) |
| The thumbnail description (for Google and blind visitors) | `alt="..."` |
| The short text on the thumbnail | `<span class="label">...</span>` |

How to:
- **Change a slide's photo:** upload the new .webp to R2, copy its full address, paste it into `data-bg` AND the `src`. Change `alt` to describe the new photo.
- **Reorder slides:** cut a whole block (from `<div class="hero-thumb"` to its `</div>`) and paste it above or below another block. Only the first slide has `hero-thumb active`.
- **Add a slide:** copy one whole block, paste it right after another block, change the 5 things above.
- **Remove a slide:** delete its whole block.

The small thumbnails load a moment after the page so the first screen is fast on mobile. That is automatic.

## 2. Edit the Homepage "01 Countries" section

**File:** `index.html`. Search for `EDIT HERE: COUNTRIES LIST` (it is in the script near the bottom).

Each country is one `{ ... }` block:

```
{ name: "Laos", flag: "🇱🇦", status: "soon",
  role: "Vientiane · Stupa & Patuxai",
  note: "The description paragraph.",
  href: "countries/?country=laos",
  image: "https://...webp" },
```

- **name:** the country name. **flag:** the flag emoji.
- **status:** `"live"` (has guides) or `"soon"` (coming soon).
- **role:** the short line under the name. **note:** the paragraph.
- **href:** where the card's button goes. Use a page address like `countries/?country=laos` or `trips/?country=thailand`.
- **image:** the background photo address (.webp, about 1200 px wide).
- Keep a comma after each block except the last one.
- The small text "1 live · 3 coming" above the carousel is typed by hand near `id="countries-title"`. Change it when a status changes.

## 3. Recent Trips: how the cards update, and how to customize

The cards in **03 Recent trips** are created automatically from **`data/trips.json`**. You never need to edit the cards in `index.html`
(they sit between two `BUILD:recent-trips` comments and are rewritten every build).

### Add a new trip (5 minutes)
1. Copy an existing trip folder, e.g. `trips/thailand/bangkok/vijit-chao-phraya-2026/`, to a new folder such as `trips/thailand/chiang-mai/my-new-trip/`. Edit its text, images, title, description and canonical address.
2. (Optional) Do the same for a photo gallery in `gallery/...`.
3. Open `data/trips.json` and copy one whole `{ ... }` block. Paste it before the last `]` with a comma between blocks:

```
{"id":"my-new-trip","status":"live","country":"thailand","countryName":"Thailand","flag":"🇹🇭",
 "city":"chiang-mai","cityLabel":"Chiang Mai","date":"2026-12-05",
 "url":"trips/thailand/chiang-mai/my-new-trip/","label":"My new trip",
 "desc":"One or two sentences for the card.",
 "image":"https://pub-....r2.dev/.../cover.webp","alt":"Describe the cover photo",
 "stats":["<strong>Free</strong> entry","<strong>2</strong> hrs","<strong>Chiang Mai</strong>"],
 "home":["1 day","Free show","Chiang Mai"],"homeTitle":"Title on the home card",
 "gallery":"gallery/thailand/chiang-mai/my-new-trip/"}
```
4. If it has a gallery, add one block to `data/galleries.json` the same way (add `"photos": 40`).
5. Run `python3 tools/build.py`. The home page, trips page, gallery page, counts, sitemap and llms.txt all update.

### Reorder or hide a trip on the home page (still automatic)
In `data/trips.json`, inside that trip's block add:
- `"homeOrder": 1` to pin it first (2 = second, and so on). Without it the newest `date` is first.
- `"hideOnHome": true` to hide it from the home page.

### Full manual control of the home cards
Open `data/site.json` and change `"homeRecentMode": "auto"` to `"manual"`. The build then leaves the home cards alone, so you can edit, delete, reorder or paste in your own card in `index.html` (copy any card between the markers as a template). Change it back to `"auto"` to turn updates on again.

### Other settings in `data/site.json`
`homeRecentMax` is how many cards show on the home page. `perPage` is cards per page on the trips and gallery pages.

## 4. Edit other pages

### About, Contact, Privacy, Terms, Copyright, Image Rights, Editorial Policy, Affiliate Disclosure
Files: `about.html`, `contact.html`, `privacy.html`, `terms.html`, `copyright.html`, `image-rights.html`, `editorial-policy.html`, `affiliate-disclosure.html`.
- Words are inside the `<article>` area. Each paragraph is `<p>...</p>`, each heading `<h2>...</h2>`, each bullet `<li>...</li>`.
- To add a paragraph, copy one whole `<p>...</p>` line and change the words.
- Change the "Last updated" date when you change a policy.

### Single trip pages (`trips/<country>/<city>/<name>/index.html`)
Order of parts: hero (title and intro), quick answer box, table of contents, story sections, photo strips, FAQ, sidebar (costs, map, links), next-place card.
- **Photos:** each `<img src="..." alt="...">`. Change `src` for a new photo and `alt` to describe it.
- **Prices and times:** change them in the text, then also in the description at the top of the file and in the `application/ld+json` block (Google data) so all three match.
- Small photos on trip pages are not clickable. Clicking them does nothing.

### Single gallery pages (`gallery/...`)
Each `gsec` section is a group of photos. Each photo is `<a href="BIG PHOTO"> <img src="SMALL PHOTO" alt="..."> </a>`. Copy one `<a>...</a>` to add a photo; delete one to remove it. Update the "N photos" text.

### The menu, language list and footer
These are written by `tools/build.py` (so every page stays identical). Ask for a change there, or edit the lists inside `build.py` carefully.

### How to read the comments in the code
- In HTML: `<!-- EDIT HERE: ... -->` is a note for you. Visitors never see it.
- In JavaScript: `/* EDIT HERE: ... */` or `// EDIT HERE: ...` is the same kind of note.
- A gray note at the top of every page, `EDIT-GUIDE`, tells you what that page's parts are.

## 5. Photos: size and quality (important for speed)

| Use | Width | WebP quality | Typical size |
|---|---|---|---|
| Small cards and thumbnails | 800 px | 80 | 40 to 80 KB |
| Photos inside posts | 1400 px | 80 | 120 to 200 KB |
| Hero and big photos | 1800 to 2000 px | 82 | 250 to 400 KB |

- Always convert from the original camera file, never from a photo you already compressed.
- Never upload a camera JPG straight (6 to 10 MB). Convert it to .webp first.
- Use file names with no spaces: `dadalla-beach.webp` (spaces become `%20` and cause mistakes).

## 6. Language switcher

Files: `assets/js/lang.js` (the logic) and the language links in each page (added by the build).
English is default. Choosing another language remembers it for the visit and translates every page with Google Website Translator.
- To change the list of languages: edit `LANGS` in `lang.js` and the language links in `tools/build.py` (`LANG_ITEMS`) in the same order, then run the build.
- If translation stops working: open `_headers` and make sure the `Content-Security-Policy` line still lists `translate.google.com`, `translate.googleapis.com`, `translate-pa.googleapis.com` and `www.gstatic.com`. Ad blockers or networks that block Google can also stop it; the site then shows a short message.

## 7. Cloudflare Pages settings (set once)

- Framework preset: None
- Build command: `python3 tools/build.py` (or empty if you build on your computer)
- Build output directory: `/`

### Never do this (it caused the "redirected you too many times" error)
Cloudflare Pages already turns `/about.html` into `/about` by itself. Do **not** add a rule in `_redirects` like `/about /about.html 301`. The two rules chase each other forever. Link to `/about`, `/contact`, `/privacy`, and so on.

## 8. Before you press publish

- [ ] Search the folder for `test_` and replace Stripe test links with live links.
- [ ] Run `python3 tools/audit.py`. It should say `problems 0`.
- [ ] Open the live site on your phone and check: home, one trip, one gallery, language switch, the About link in the menu and footer.
- [ ] Run PageSpeed on the live address. Photos are the biggest factor: see section 5.
