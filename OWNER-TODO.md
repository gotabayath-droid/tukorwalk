# Things only you can do

1. **Stripe**: replace the `test_` donate links with live Payment Links.
2. **Image sizes**: resize originals to a maximum of 1600 px wide (hero 1920), export .webp at quality 75 to 80. Many are 5000 to 6000 px. This is the biggest speed win left.
3. **R2 custom domain**: connect a domain such as img.tukorwalk.com to the bucket (r2.dev is not for production). Add a Cache Rule with Edge TTL and Browser TTL of 1 year. Then set `"imageHost": "https://img.tukorwalk.com"` in data/site.json and rebuild. Add that host to the CSP only through this setting.
4. **Social links**: fill the blank fields under `social` in data/site.json (Facebook, Instagram, YouTube, TikTok, X, LinkedIn), then rebuild.
5. **Fare chart**: your extra file says "insert your station-to-station fare chart". Send the image and I will add it.
6. **"8-stop" wording**: your extra text says 8-stop route while the page has 10 places. The page keeps 10 places and uses "8 paid sites" for the combo ticket. Tell me if you want different wording.
7. **Rename one Khao San image** whose file name contains a ligature character.
8. **Analytics**: in GA4 add an internal-traffic filter for your IP, set data retention to 14 months, and add a consent banner in Zaraz for EU and UK visitors.
9. **Search Console**: re-submit the sitemap and request indexing for the Ayutthaya trip and gallery.
10. **Check USD figures** after each new page; they are approximate at 35 THB = 1 USD.
