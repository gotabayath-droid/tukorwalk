# Site audit and changes, 4 December 2026

## What the tool reports showed
- **Lighthouse (mobile)**: LCP 12 to 14 s. Cause: the home hero rotated its background every 6 s from page load, so every swap became a new "largest paint". Photos were also 5000 to 6000 px wide and shown at 300 to 650 px, with no cache lifetime on the r2.dev host.
- **Cloudflare Web Analytics beacon** was blocked by the Content Security Policy.
- **Trips and Gallery listing pages**: the balloon art loaded from myimgs.org, which the CSP blocks.
- **Accessibility**: labels that did not contain their visible text, empty alt on the balloon art and lightbox image, low-contrast gold labels, a low-contrast footer line.
- **Search Console**: the Vijit Chao Phraya page ranks about position 6.7 but earned 0 clicks, so its title and description were rewritten for click-through.
- **Semrush "critical" structured data and "mobile 1/3"**: not reproducible. Local Lighthouse gives SEO 100 and a passing mobile viewport. Defensive additions were made (Organization logo, sameAs, numberOfItems).
- **Analytics**: Khlong Nueng is you and the developer, and the Boardman traffic looks like a bot, so ignore both. The `.shop` spam backlinks are nofollow: ignore them, no disavow needed.

## What was changed
1. Hero autoplay now waits for the first interaction, and the first hero photo is in the HTML (fast LCP).
2. CSP: added Cloudflare Insights hosts and an optional image host.
3. Balloon images moved to your R2 .webp files, lazy loaded, with alt text.
4. Accessible-name, alt and contrast fixes. Local Lighthouse accessibility: home 100, trips 100, Ayutthaya page 98.
5. Home meta description shortened. The two home paragraphs rewritten.
6. Every baht price now shows approximate US dollars (35 THB = 1 USD; set `usdRate` in data/site.json). A footer note explains the rate.
7. Footer social links (fill in data/site.json), Organization logo and sameAs.
8. Vijit page title and description rewritten. Related-guide links added between the Light and Sound show and the Ayutthaya guide.
9. Ayutthaya trip and gallery rebuilt from your extra file: 8-site combo, Connex timetable, Saifon tuk-tuk rates, samlor, etiquette, facilities, night market, Thai dress rental, 13 click-to-load maps, Wat Maheyong, 10 places and 41 photos.

## Rebuild
`python3 tools/build.py` then `python3 tools/audit.py` (should print "problems 0").
