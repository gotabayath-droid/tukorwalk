#!/usr/bin/env python3
"""Tuk Or Walk — static site builder (no dependencies, Python 3.8+).

Run from anywhere:   python3 tools/build.py
Reads  : data/trips.json, data/galleries.json, data/site.json
Updates: home "Recent trips", trips archive, gallery archive, country tabs + counts,
         countries page stats, JSON-LD lists, sitemap.xml (+images), llms.txt, humans.txt,
         language switcher on every page, Maps profile link, CSP header.
It is idempotent: running it twice gives the same result. Existing trip/gallery pages are never rewritten.
"""
import json, re, os, sys, math, html, datetime, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TODAY = datetime.date.today().isoformat()
SITE = json.load(open('data/site.json', encoding='utf-8'))
TRIPS = json.load(open('data/trips.json', encoding='utf-8'))
GALS = json.load(open('data/galleries.json', encoding='utf-8'))
DOM = SITE['domain']
esc = lambda s: html.escape(s, quote=True)
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s):
    open(p, 'w', encoding='utf-8', newline='\n').write(s)

live_trips = sorted([t for t in TRIPS if t['status'] == 'live'], key=lambda t: t['date'], reverse=True)
soon_trips = [t for t in TRIPS if t['status'] != 'live']
live_gals = sorted([g for g in GALS if g['status'] == 'live'], key=lambda g: g['date'], reverse=True)
soon_gals = [g for g in GALS if g['status'] != 'live']
trips_ordered = live_trips + soon_trips
gals_ordered = live_gals + soon_gals

# ---------------------------------------------------------------- markers
def put(h, name, inner, open_re=None, close_re=None):
    """Replace content between <!--BUILD:name--> ... <!--/BUILD:name-->. First run: create markers."""
    a, b = '<!--BUILD:%s-->' % name, '<!--/BUILD:%s-->' % name
    if a in h:
        i, j = h.index(a) + len(a), h.index(b)
        return h[:i] + '\n' + inner + '\n' + h[j:]
    m = re.search(open_re, h, re.S)
    if not m: raise SystemExit('anchor not found for ' + name)
    start = m.end()
    c = re.search(close_re, h[start:], re.S)
    if not c: raise SystemExit('close anchor not found for ' + name)
    end = start + c.start()
    end = h.rfind('</div>', start, end)       # keep the container's own closing tag
    return h[:start] + '\n' + a + '\n' + inner + '\n' + b + '\n' + h[end:]

def tab_html(label, items, kind):
    out = ['<button class="country-tab active" type="button" data-country="all" aria-pressed="true">\n          %s <span class="ct-count" id="countAll" data-c="all">%d</span>\n        </button>' % (label, len(items))]
    for c in SITE['countries']:
        n = sum(1 for i in items if i['country'] == c['slug'])
        if n:
            out.append('<button class="country-tab" type="button" data-country="%s" aria-pressed="false">\n          <span class="flag" aria-hidden="true">%s</span> %s <span class="ct-count" data-c="%s">%d</span>\n        </button>' % (c['slug'], c['flag'], c['name'], c['slug'], n))
    return '\n        '.join(out)

def trip_card(t):
    rel = t['url'][len('trips/'):] if t['url'] else ''
    inner = ('<span class="trip-image-wrap">\n            <span class="trip-card-kicker">%s %s%s</span>\n'
             '            <img src="%s" alt="%s" width="900" height="600" loading="lazy" decoding="async">\n'
             '            <span class="trip-card-label">%s</span>\n          </span>\n'
             '          <span class="trip-body">\n            <span class="trip-desc">%s</span>\n'
             '            <span class="trip-meta-line">%s</span>\n          </span>') % (
        t['flag'], t['countryName'], ('' if t['status'] == 'live' else ' · Coming soon'), t['image'], esc(t['alt']),
        esc(t['label']), esc(t['desc']), ''.join('<span>%s</span>' % s for s in t['stats']))
    attrs = 'data-country="%s" data-city="%s" data-city-label="%s"' % (t['country'], t['city'], esc(t['cityLabel']))
    if t['status'] == 'live':
        return '<a class="trip-card" href="%s"\n           %s\n           aria-label="Read the %s guide, %s, %s">\n          %s\n        </a>' % (rel, attrs, esc(t['label']), esc(t['cityLabel']), t['countryName'], inner)
    return '<div class="trip-card soon"\n             %s\n             aria-label="%s, coming soon">\n          %s\n        </div>' % (attrs, esc(t['label']), inner)

def gal_card(g):
    cname = next(c['name'] for c in SITE['countries'] if c['slug'] == g['country'])
    inner = ('<span class="trip-image-wrap">\n            <span class="trip-card-kicker">%s %s%s</span>\n'
             '            <img src="%s" alt="%s" width="900" height="600" loading="lazy" decoding="async">\n'
             '            <span class="trip-card-label">%s</span>\n          </span>\n'
             '          <span class="trip-body">\n            <span class="trip-desc">%s</span>\n'
             '            <span class="trip-meta-line">%s</span>\n          </span>') % (
        g['flag'], cname, ('' if g['status'] == 'live' else ' · Coming soon'), g['image'], esc(g['alt']),
        esc(g['label']).replace('&amp;amp;', '&amp;'), esc(g['desc']), ''.join('<span>%s</span>' % s for s in g['stats']))
    href = g['url'][len('gallery/'):] if g['status'] == 'live' else '../countries/index.html?country=' + g['country']
    lab = ('Open the %s photo gallery' % g['label']) if g['status'] == 'live' else ('%s photo gallery, coming soon' % cname)
    return '<a class="trip-card" href="%s"\n           data-country="%s" data-city="%s" data-city-label="%s"\n           aria-label="%s">\n          %s\n        </a>' % (
        href, g['country'], g['city'], esc(g['cityLabel']), esc(lab), inner)

def home_card(t):
    if t['status'] == 'live':
        href = t['url']; kick = '%s %s · %s' % (t['flag'], t['countryName'], t['cityLabel'])
        meta = t.get('home', ['', '', t['cityLabel']]); title = t.get('homeTitle', t['label']); read = 'Read trip →'
    else:
        href = 'trips/index.html?country=' + t['country']; kick = '%s %s · %s' % (t['flag'], t['countryName'], t['cityLabel'])
        meta = ['Coming soon', t['stats'][1].replace('<strong>', '').replace('</strong>', ''), t['cityLabel']]; title = t['label']; read = 'See country →'
    return ('<a href="%s" class="trip-card">\n          <figure class="trip-media">\n'
            '            <img src="%s" alt="%s" width="800" height="500" loading="lazy" decoding="async">\n'
            '            <span class="trip-country">%s</span>\n            <div class="trip-days">\n'
            '              <span>%s</span>\n              <span class="ghost">%s</span>\n'
            '              <span class="maps"><span aria-hidden="true">📍</span> <b>%s</b></span>\n            </div>\n          </figure>\n'
            '          <div class="trip-body">\n            <h3>%s</h3>\n            <p>%s</p>\n'
            '            <div class="trip-meta">\n              <span class="trip-read">%s</span>\n            </div>\n          </div>\n        </a>') % (
        href, t['image'], esc(t['alt']), kick, esc(meta[0]), esc(meta[1]), esc(meta[2]), esc(title), esc(t['desc']), read)

GENERIC_COUNT_JS = re.compile(r"document\.getElementById\('countAll'\)\.textContent = countCountry\('all'\);.*?getElementById\('countIndia'\)\.textContent = countCountry\('india'\);", re.S)
GENERIC_COUNT_NEW = "document.querySelectorAll('.ct-count[data-c]').forEach(function(el){ el.textContent = countCountry(el.dataset.c); });"

def jsonld_replace(h, fn):
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', h, re.S)
    if not m: return h
    data = json.loads(m.group(2)); fn(data)
    return h[:m.start(2)] + json.dumps(data, ensure_ascii=False) + h[m.end(2):]

def build_trips_page():
    p = 'trips/index.html'; h = rd(p)
    h = put(h, 'trip-cards', '\n\n        '.join(trip_card(t) for t in trips_ordered),
            r'<div class="trip-grid fade-in" id="tripGrid">', r'<!-- FAQ moved above credit line -->')
    h = put(h, 'tabs', tab_html('All trips', TRIPS, 'trip'), r'<div class="country-tabs fade-in"[^>]*>', r'<div class="result-line')
    h = GENERIC_COUNT_JS.sub(GENERIC_COUNT_NEW, h)
    n, nl, ns = len(TRIPS), len(live_trips), len(soon_trips)
    h = re.sub(r'(id="resultCount"[^>]*>)[^<]*', r'\g<1>Showing %d trips' % n, h)
    h = re.sub(r'(<span class="rl-hint">)[^<]*', r'\g<1>%d guides live · %d coming soon' % (nl, ns), h)
    pages = max(1, math.ceil(n / SITE['perPage']))
    h = re.sub(r'(id="pageInfo">)[^<]*', r'\g<1>Page 1 of %d · %d trips' % (pages, n), h)
    def jl(d):
        for node in d['@graph']:
            ty = node.get('@type'); ty = ty if isinstance(ty, list) else [ty]
            if 'CollectionPage' in ty:
                node['mainEntity'] = {"@type": "ItemList", "name": "Walking trip guides", "numberOfItems": nl,
                    "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": DOM + '/' + t['url'], "name": t['label']} for i, t in enumerate(live_trips)]}
                node['dateModified'] = TODAY
    h = jsonld_replace(h, jl)
    wr(p, h)

def build_gallery_page():
    p = 'gallery/index.html'; h = rd(p)
    h = put(h, 'gallery-cards', '\n\n        '.join(gal_card(g) for g in gals_ordered),
            r'<div class="trip-grid fade-in" id="tripGrid">', r'<!-- =+\s*\n\s*📝 CREDIT LINE')
    h = put(h, 'tabs', tab_html('All places', GALS, 'gal'), r'<div class="country-tabs fade-in"[^>]*>', r'<div class="result-line')
    h = GENERIC_COUNT_JS.sub(GENERIC_COUNT_NEW, h)
    n, nl, ns = len(GALS), len(live_gals), len(soon_gals)
    photos = sum(g.get('photos', 0) for g in live_gals)
    h = re.sub(r'(id="resultCount"[^>]*>)[^<]*', r'\g<1>Showing %d galleries' % n, h)
    h = re.sub(r'(<span class="rl-hint">)[^<]*', r'\g<1>%d galleries live · %d coming soon' % (nl, ns), h)
    pages = max(1, math.ceil(n / SITE['perPage']))
    h = re.sub(r'(id="pageInfo">)[^<]*', r'\g<1>Page 1 of %d · %d galleries' % (pages, n), h)
    def jl(d):
        for node in d['@graph']:
            ty = node.get('@type'); ty = ty if isinstance(ty, list) else [ty]
            if 'ImageGallery' in ty and node.get('mainEntity'):
                node['mainEntity'] = {"@type": "ItemList", "name": "Photo galleries", "numberOfItems": nl,
                    "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "ImageGallery", "name": g['label'], "url": DOM + '/' + g['url'],
                        "numberOfItems": g.get('photos', 0), "image": g['image']}} for i, g in enumerate(live_gals)]}
                node['dateModified'] = TODAY
    h = jsonld_replace(h, jl)
    wr(p, h)

def build_home():
    """Home 'Recent trips' cards. data/site.json "homeRecentMode": "auto" (default) rewrites them from data/trips.json;
    "manual" leaves the HTML alone so it can be hand-edited."""
    p = 'index.html'; h = rd(p)
    if SITE.get('homeRecentMode', 'auto') == 'auto':
        pool = [t for t in TRIPS if not t.get('hideOnHome')]
        live = [t for t in pool if t['status'] == 'live']
        soon = [t for t in pool if t['status'] != 'live']
        # trips with "homeOrder" come first (1 = first); the rest follow newest date first
        live.sort(key=lambda t: (t.get('homeOrder', 999), [-int(x) for x in t['date'].split('-')]))
        shown = (live + soon)[:SITE['homeRecentMax']]
        h = put(h, 'recent-trips', '\n\n        '.join(home_card(t) for t in shown),
                r'<div class="trips-track" id="tripsTrack">', r'<div class="trips-controls"')
    wr(p, h)

def build_countries():
    """Countries page: live trip / gallery numbers per country."""
    p = 'countries/index.html'; h = rd(p)
    for c in SITE['countries']:
        nt = sum(1 for t in live_trips if t['country'] == c['slug'])
        ng = sum(1 for g in live_gals if g['country'] == c['slug'])
        if not nt: continue
        stats = '<span class="country-stats"><span><strong>%d</strong> %s live</span><span><strong>%d</strong> %s</span></span>' % (
            nt, 'trip' if nt == 1 else 'trips', ng, 'photo gallery' if ng == 1 else 'photo galleries')
        h = re.sub(r'(data-country="%s"[^>]*>.*?)<span class="country-stats">.*?</span></span>' % c['slug'], lambda m: m.group(1) + stats, h, count=1, flags=re.S)
    nc = len(SITE['countries']); live_c = len({t['country'] for t in live_trips})
    h = re.sub(r'(id="countriesCount">)[^<]*', r'\g<1>%d countries · %d live, %d coming soon' % (nc, live_c, nc - live_c), h)
    wr(p, h)

def home_head():
    p = 'index.html'; h = rd(p)
    title = re.search(r'<title>(.*?)</title>', h, re.S).group(1)
    desc = re.search(r'name="description" content="(.*?)"', h).group(1)
    nocomment = re.sub(r'<!--.*?-->', '', h, flags=re.S)
    first = re.search(r'<div class="hero-thumb active"[^>]*?data-bg="([^"]+)".*?<img [^>]*alt="([^"]*)"', nocomment, re.S)
    imgsrc, imgalt = first.group(1), first.group(2)
    faqs = [(re.sub(r'<[^>]+>', '', q), re.sub(r'<[^>]+>', '', a)) for q, a in re.findall(r'<details[^>]*><summary>(.*?)</summary><p>(.*?)</p></details>', h, re.S)]
    graph = [
      {"@type": "Organization", "@id": DOM + "/#org", "name": SITE['name'], "url": DOM + "/", "description": "Tuk Or Walk is a free solo budget travel guide: real costs in baht and US dollars, walking routes and honest notes for budget travelers in Thailand and Asia.", "logo": LOGO(), "email": SITE['email'],
       "description": "A one-person, sponsor-free budget travel site with free solo walking guides for Asia: real prices, real walking times and honest notes.",
       "sameAs": same_as(), "knowsAbout": ["Budget travel", "Solo travel", "Walking routes", "Thailand travel", "Sri Lanka travel", "Laos travel", "India travel"],
       "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": SITE['email'], "availableLanguage": "English"}},
      {"@type": "WebSite", "@id": DOM + "/#website", "url": DOM + "/", "name": SITE['name'], "description": "Free solo budget travel guides, walked on foot, with real costs.", "publisher": {"@id": DOM + "/#org"}, "inLanguage": "en"},
      {"@type": "WebPage", "@id": DOM + "/#webpage", "url": DOM + "/", "name": title, "description": desc, "isPartOf": {"@id": DOM + "/#website"}, "about": {"@id": DOM + "/#org"},
       "primaryImageOfPage": {"@type": "ImageObject", "url": imgsrc, "caption": imgalt}, "dateModified": TODAY, "inLanguage": "en", "audience": {"@type": "Audience", "audienceType": "Solo budget travelers"}},
      {"@type": "ItemList", "name": "Latest trips", "numberOfItems": len(live_trips),
       "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": DOM + "/" + t['url'], "name": t['label']} for i, t in enumerate(live_trips)]},
      {"@type": "ItemList", "name": "Countries covered by Tuk Or Walk", "numberOfItems": len(SITE['countries']),
       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c['name'], "url": DOM + "/countries/index.html?country=" + c['slug']} for i, c in enumerate(SITE['countries'])]},
    ]
    if faqs: graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    block = """<meta name="keywords" content="budget travel, solo budget travel, free travel guides, walking guides, backpacking Asia, cheap travel, real travel costs, Thailand budget travel, Sri Lanka budget travel, Laos budget travel, India budget travel, Bangkok on foot, tuk or walk">
  <link rel="alternate" hreflang="en" href="%(d)s/">
  <link rel="alternate" hreflang="x-default" href="%(d)s/">
  <link rel="preload" as="image" href="%(i)s" fetchpriority="high">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Tuk Or Walk">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="%(t)s">
  <meta property="og:description" content="%(s)s">
  <meta property="og:url" content="%(d)s/">
  <meta property="og:image" content="%(i)s">
  <meta property="og:image:alt" content="%(a)s">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="%(t)s">
  <meta name="twitter:description" content="%(s)s">
  <meta name="twitter:image" content="%(i)s">
  <meta name="twitter:image:alt" content="%(a)s">
  <link rel="manifest" href="/manifest.webmanifest">
  <link rel="sitemap" type="application/xml" href="/sitemap.xml">
  <script type="application/ld+json">%(j)s</script>""" % dict(d=DOM, i=imgsrc, a=esc(imgalt), t=title, s=desc, j=json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False))
    h = re.sub(r'<div class="bg" id="heroBg"[^>]*></div>', lambda m: '<div class="bg" id="heroBg" style="background-image:url(\'%s\')"></div>' % imgsrc, h, count=1)
    a, b = '<!--BUILD:seo-head-->', '<!--/BUILD:seo-head-->'
    if a in h:
        i, j = h.index(a) + len(a), h.index(b); h = h[:i] + '\n  ' + block + '\n  ' + h[j:]
    else:
        h = h.replace('<link rel="canonical" href="https://tukorwalk.com/">', '<link rel="canonical" href="https://tukorwalk.com/">\n  ' + a + '\n  ' + block + '\n  ' + b, 1)
    wr(p, h)

# ---------------------------------------------------------------- site-wide
LANG_ITEMS = [('English','en'),('中文','zh-CN'),('हिन्दी','hi'),('Español','es'),('Français','fr'),('العربية','ar'),('Português','pt'),('Русский','ru'),('Deutsch','de'),('日本語','ja'),('Türkçe','tr'),('한국어','ko'),('தமிழ்','ta'),('Italiano','it'),('Polski','pl'),('Nederlands','nl'),('සිංහල','si'),('Svenska','sv'),('Čeština','cs'),('Dansk','da'),('Eesti','et')]
def lang_links(): return ''.join('<a href="#lang-%s"%s>%s</a>' % (c, ' class="active"' if c == 'en' else '', n) for n, c in LANG_ITEMS)
LANG_TOP = ('<div class="lang-selector-wrap notranslate" translate="no"><button class="lang-btn" id="langBtn" type="button" aria-label="Select language" aria-haspopup="true" aria-expanded="false" aria-controls="langDropdown">🌐 <span>EN</span></button>'
            '<div class="lang-dropdown" id="langDropdown">' + lang_links() + '</div></div>')
LANG_BOTTOM = '<div class="bottom-languages notranslate" translate="no"><span class="lang-label">Language</span>' + lang_links() + '</div>'

def all_pages():
    out = []
    for dp, dn, fn in os.walk('.'):
        dn[:] = [d for d in dn if d not in ('.git', 'node_modules', 'tools', 'data', 'assets')]
        for f in fn:
            if f.endswith('.html'): out.append(os.path.join(dp, f)[2:])
    return sorted(out)

def depth_prefix(path):
    d = path.count('/')
    return '../' * d if d else ''

def sitewide(path):
    h = rd(path); o = h
    # BUILD-DEC8: content is only hidden for the scroll animation when JS is running (class 'js'); without JS everything is visible
    if '.fade-in{opacity:0' in h:
        h = re.sub(r'(?<!\.js )\.fade-in\{opacity:0', '.js .fade-in{opacity:0', h)
        h = re.sub(r'(?<!\.js )\.fade-in\{opacity:1;transform:none\}', '.js .fade-in{opacity:1;transform:none}', h)
        h = h.replace('</style>', '.show-all .fade-in{opacity:1!important;transform:none!important}</style>', 1) if '.show-all .fade-in' not in h else h
        if "className+=' js'" not in h:
            h = h.replace('<head>', "<head>\n<script>document.documentElement.className+=' js';setTimeout(function(){if(!document.querySelector('.fade-in.visible'))document.documentElement.className+=' show-all'},3500)</script>", 1)
    # 1. Maps profile link (both old short links -> the one profile)
    for old in ('https://maps.app.goo.gl/8AdPkKa7Vuog1gF4A?g_st=aw', 'https://maps.app.goo.gl/8AdPkKa7Vuog1gF4A', 'https://maps.app.goo.gl/SoAGrskscJ8Nycmn6'):
        h = h.replace(old, SITE['mapsProfile'])
    # 1b. clamp over-deep relative prefixes (e.g. ../../../../../ on a 4-deep page) to the real depth
    dd = path.count('/')
    def _clamp(m):
        n = len(m.group(2)) // 3
        return m.group(1) + '../' * min(n, dd) if n > dd else m.group(0)
    h = re.sub(r'((?:href|src|action)=")((?:\.\./)+)', _clamp, h)
    # 1c. exactly one <h1> per URL: later in-page 'stop' headings become <h2 class="stop-title"> (same look)
    if len(re.findall(r'<h1[\s>]', h)) > 1:
        first = h.index('<h1')
        head, tail = h[:first + 3], h[first + 3:]
        tail = re.sub(r'<h1(\s[^>]*)?>(.*?)</h1>', lambda m: '<h2%s>%s</h2>' % ((m.group(1) or '').replace('class="', 'class="stop-title ', 1) if 'class="' in (m.group(1) or '') else ' class="stop-title"' + (m.group(1) or ''), m.group(2)), tail, flags=re.S)
        h = head + tail
        h = h.replace('.hero h1{', '.hero h1,.hero h2.stop-title{').replace('.hero h1 em{', '.hero h1 em,.hero h2.stop-title em{')
    # BUILD-DEC4
# BUILD-DEC9 marker a11y: accessible names must contain the visible text (Lighthouse label-content-name-mismatch)
    h = h.replace('aria-label="Select Language"', 'aria-label="EN: select language"')
    h = re.sub(r'\s+aria-label="(?:Open )?Wanderlust Trails[^"]*"', '', h)
    h = h.replace('aria-label="Help support Tuk Or Walk trips"', 'aria-label="Help my travel: support Tuk Or Walk trips"')
    h = re.sub(r'(<div class="hero-thumb[^>]*?)\s+aria-label="[^"]*"', r'\1', h)
    # 2. language UI present on every page
    if 'id="langBtn"' not in h:
        h = re.sub(r'(<button class="nav-toggle")', lambda m: LANG_TOP + m.group(1), h, count=1)
    if 'class="bottom-languages' not in h:
        for anchor in ('<div class="subscribe-footer-wrap"', '<footer class="site-footer"', '</body>'):
            if anchor in h:
                h = h.replace(anchor, LANG_BOTTOM + '\n' + anchor, 1); break
    pre = depth_prefix(path)
    if 'assets/js/lang.js' not in h:
        h = h.replace('</body>', '<script src="%sassets/js/lang.js" defer></script>\n</body>' % pre, 1)
    # 3. a11y/perf niceties
    h = h.replace('<a href="https://maps.app.goo.gl/77Y5Mqe3ptirzjRb6" target="_blank">', '<a href="https://maps.app.goo.gl/77Y5Mqe3ptirzjRb6" target="_blank" rel="noopener">')
    if h != o: wr(path, h)


R2_HOST = 'https://pub-073bb9ec0405497288c023970f27deee.r2.dev'
SEO = json.load(open('data/seo.json', encoding='utf-8')) if os.path.exists('data/seo.json') else {}
CRUMB_NAMES = {'trips': 'Trips', 'gallery': 'Gallery', 'countries': 'Countries'}
DEFAULT_IMG = None

def seo_pass(path):
    global DEFAULT_IMG
    h = rd(path); o = h
    url = path[:-10] if path.endswith('index.html') else path
    canon = DOM + '/' + url
    # overrides
    ov = SEO.get(path, {})
    if 'title' in ov:
        h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(ov['title']), h, count=1, flags=re.S)
    if 'description' in ov:
        h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(ov['description']), h, count=1)
    title = html.unescape(re.search(r'<title>(.*?)</title>', h, re.S).group(1))
    desc = html.unescape(re.search(r'name="description" content="(.*?)"', h).group(1))
    # keep og/twitter in step with title/description
    for pr in ('og:title', 'twitter:title'):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + esc(title), h)
    for pr in ('og:description', 'twitter:description'):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + esc(desc), h)
    add = []
    if 'hreflang="en"' not in h and '<link rel="canonical"' in h:
        add.append('<link rel="alternate" hreflang="en" href="%s">\n  <link rel="alternate" hreflang="x-default" href="%s">' % (canon, canon))
    if 'rel="manifest"' not in h: add.append('<link rel="manifest" href="/manifest.webmanifest">')
    if 'property="og:title"' not in h:
        img = live_trips[-1]['image']; ialt = live_trips[-1]['alt']
        add.append('\n  '.join(['<meta property="og:type" content="website">', '<meta property="og:site_name" content="Tuk Or Walk">', '<meta property="og:locale" content="en_US">',
            '<meta property="og:title" content="%s">' % esc(title), '<meta property="og:description" content="%s">' % esc(desc), '<meta property="og:url" content="%s">' % canon,
            '<meta property="og:image" content="%s">' % img, '<meta property="og:image:alt" content="%s">' % esc(ialt),
            '<meta name="twitter:card" content="summary_large_image">', '<meta name="twitter:title" content="%s">' % esc(title), '<meta name="twitter:description" content="%s">' % esc(desc),
            '<meta name="twitter:image" content="%s">' % img, '<meta name="twitter:image:alt" content="%s">' % esc(ialt)]))
    elif 'name="twitter:card"' not in h:
        add.append('<meta name="twitter:card" content="summary_large_image">')
    # structured data: breadcrumb + page node when the page has none
    segs = [x for x in url.split('/') if x]
    crumbs = [('Home', DOM + '/')]
    top = segs[0] if segs else ''
    if top in CRUMB_NAMES and len(segs) > 1: crumbs.append((CRUMB_NAMES[top], DOM + '/' + top + '/'))
    leaf = re.sub(r'\s*[·|]\s*Tuk Or Walk\s*$', '', title)
    if segs: crumbs.append((CRUMB_NAMES.get(top, leaf) if len(segs) == 1 and top in CRUMB_NAMES else leaf, canon))
    if 'application/ld+json' not in h and path != '404.html':
        ptype = 'AboutPage' if path == 'about.html' else 'ContactPage' if path == 'contact.html' else 'CollectionPage' if path.endswith('index.html') else 'WebPage'
        g = [{"@type": "Organization", "@id": DOM + "/#org", "name": SITE['name'], "url": DOM + "/", "logo": LOGO(), "email": SITE['email'], "sameAs": same_as()},
             {"@type": "WebSite", "@id": DOM + "/#website", "url": DOM + "/", "name": SITE['name'], "publisher": {"@id": DOM + "/#org"}, "inLanguage": "en"},
             {"@type": ptype, "@id": canon + "#page", "url": canon, "name": title, "description": desc, "isPartOf": {"@id": DOM + "/#website"}, "about": {"@id": DOM + "/#org"}, "inLanguage": "en", "dateModified": TODAY},
             {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}]
        add.append('<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False))
    if add and '</head>' in h:
        h = h.replace('</head>', '  ' + '\n  '.join(add) + '\n</head>', 1)
    # visible breadcrumb navigation (not on home / 404)
    if segs and path != '404.html' and 'class="crumbs"' not in h:
        lis = ''.join('<li><a href="%s">%s</a></li>' % (depth_prefix(path) + ('' if u == DOM + '/' else u[len(DOM) + 1:]) if u != DOM + '/' else depth_prefix(path) + 'index.html', esc(n)) for n, u in crumbs[:-1])
        lis += '<li><span aria-current="page">%s</span></li>' % esc(crumbs[-1][0])
        nav = '<nav class="crumbs" aria-label="Breadcrumb"><ol>%s</ol></nav>' % lis
        m = re.search(r'<main[^>]*>', h)
        if m: h = h[:m.end()] + '\n' + nav + h[m.end():]
    if h != o: wr(path, h)


# ---------------------------------------------------------------- performance + clean URLs
ROOT_PAGES = ['about', 'contact', 'privacy', 'terms', 'copyright', 'image-rights', 'editorial-policy', 'affiliate-disclosure']
FONT_RE = re.compile(r'<link href="(https://fonts\.googleapis\.com/css2\?[^"]+)" rel="stylesheet">')
MAILTO_FORM = '<form action="mailto:hello@tukorwalk.com" method="post" enctype="text/plain">'
MAILTO_SUBMIT = ("<form onsubmit=\"event.preventDefault(); const email = document.getElementById('sub-email').value; "
                 "window.location.href = 'mailto:' + 'hello' + '@' + 'tukorwalk.com' + '?subject=' + encodeURIComponent('New trip notifications') "
                 "+ '&body=' + encodeURIComponent('Please notify me of new trips at: ' + email);\">")

def perf_and_urls(path):
    h = rd(path); o = h
    # --- clean URLs. Cloudflare Pages already serves /about for about.html and /trips/ for trips/index.html and
    #     redirects the long form to the short one, so we link to the short form directly (no redirect hop, no loops).
    for rp in ROOT_PAGES:
        h = h.replace('tukorwalk.com/%s.html' % rp, 'tukorwalk.com/%s' % rp)
        h = re.sub(r'href="(?:\.\./)*%s\.html(?=["#?])' % rp, 'href="/%s' % rp, h)
    h = re.sub(r'href="((?:\.\./)*)index\.html', lambda m: 'href="' + (m.group(1) or './'), h)
    h = re.sub(r'(?<=/)index\.html(?=["\'?#])', '', h)
    # --- Google Fonts without blocking the first paint
    h = FONT_RE.sub(lambda m: '<link rel="preload" as="style" href="%s" onload="this.onload=null;this.rel=\'stylesheet\'">\n  <noscript><link rel="stylesheet" href="%s"></noscript>' % (m.group(1), m.group(1)), h)
    # --- BUILD-DEC4: balloon art moved from an external host (blocked by the CSP) to your R2 .webp files, lazy and described
    h = re.sub(r'<img src="https://myimgs\.org/storage/images/\d+/(hot-air-balloons?[a-z-]*?)-?\.png" alt="" class="balloon-img (b\d)">',
               lambda m: '<img src="%s/website/support/help-my-travel/%s.webp" alt="Hot-air balloon illustration" class="balloon-img %s" loading="lazy" decoding="async">' % (R2_HOST, m.group(1), m.group(2)), h)
    h = re.sub(r'(<img src="[^"]*help-my-travel/[^"]*" )alt="" (class="balloon-img b\d")>', r'\1alt="Hot-air balloon illustration" \2 loading="lazy" decoding="async">', h)
    h = h.replace('<img id="lbImg" src="" alt="">', '<img id="lbImg" src="" alt="Enlarged photo">')
    if SITE.get('imageHost'): h = h.replace(R2_HOST, SITE['imageHost'].rstrip('/'))
    h = h.replace("event.preventDefault(); const email", "event.preventDefault(); try{window.zaraz&&zaraz.track('subscribe_click')}catch(e){} const email") if "zaraz.track('subscribe_click')" not in h else h
    # --- newsletter form: no mailto action (avoids a Chrome mixed-content warning)
    h = h.replace(MAILTO_FORM, MAILTO_SUBMIT)
    # --- site.css is inlined into <style id="site-css"> (assets/css/site.css stays the one file you edit)
    css = rd('assets/css/site.css')
    block = '<style id="site-css">\n' + css + '\n</style>'
    if '<style id="site-css">' in h:
        h = re.sub(r'<style id="site-css">.*?</style>', lambda m: block, h, count=1, flags=re.S)
    else:
        h = re.sub(r'<link rel="stylesheet" href="[./]*assets/css/site\.css">\n?', '', h)
        h = re.sub(r'<style>\s*\.lang-selector-wrap\{.*?</style>\n?', '', h, count=1, flags=re.S)   # older hand-inlined copy
        h = h.replace('</head>', block + '\n</head>', 1)
    if h != o: wr(path, h)


# ---------------------------------------------------------------- beginner comments at the top of every page
GUIDE_START = '<!-- EDIT-GUIDE:START'
def guide_text(path):
    common = ("Every page has 3 parts: (1) HEAD at the top: <title> is the Google title (keep it under 60 letters) and the description meta tag "
              "is the Google summary (under 160 letters). (2) BODY: what visitors see. (3) SCRIPTS at the bottom. Text = edit the words between tags. "
              "Link = edit href=. Photo = edit src= (the file address) and alt= (describe the photo in words, important for Google and blind visitors). "
              "Never delete the < > symbols or the closing tags like </p>. The top menu, language list and footer are added by tools/build.py, so edit them in that file, not page by page.")
    if path == 'index.html':
        spec = ("HOME PAGE. Search this file for the words EDIT HERE. 1) Top hero slider: EDIT HERE near id=heroThumbs. 2) 01 Countries: the list called COUNTRIES in the script at the bottom. "
                "3) 02 Gallery photos: the five bento-item blocks (data-src = big photo, img src = small photo, data-cap = caption). 4) 03 Recent trips: automatic from data/trips.json. "
                "5) FAQ: edit the details blocks, and the same questions are copied into the Google data in the head by the build.")
    elif path.startswith('trips/') and path.count('/') >= 4:
        spec = ("SINGLE TRIP PAGE. Sections from top: hero (the h1 title and the lede paragraph), quick answer box (id=quick-answer), table of contents (class toc), "
                "the story sections (each is a section with an h2), photo strips (class gallery-strip or photo-grid: edit each img src and alt), FAQ (details blocks), "
                "sidebar (costs, map, links) and the next-place card. Prices and times: change the text, then also change the same numbers in the description meta tag and the Google data (script type application/ld+json) in the head so they match. "
                "To add this trip to the home, trips and gallery pages, edit data/trips.json then run python3 tools/build.py (see EDITING-GUIDE.md).")
    elif path.startswith('gallery/') and path.count('/') >= 3:
        spec = ("SINGLE GALLERY PAGE. Each section with class gsec is one group of photos. Inside it, each photo is an a-tag around an img: the href is the big photo shown when clicked, "
                "the img src is the small photo, alt describes it, and data-cap is the caption. To add a photo copy one a-tag inside the same place-grid. To remove one delete its whole a-tag. "
                "Update the number in the line that says N photos and in the description meta tag.")
    elif path in ('trips/index.html', 'gallery/index.html', 'countries/index.html'):
        spec = ("ARCHIVE PAGE. The cards are created automatically from data/trips.json and data/galleries.json, so do not edit the cards (they are between BUILD marker comments and get overwritten). "
                "Edit the intro text and FAQ here by hand. To change a card, edit the data file and run python3 tools/build.py.")
    elif path == '404.html':
        spec = "ERROR PAGE shown when an address does not exist. Edit the words and the links."
    else:
        spec = ("TEXT PAGE (about, contact or policy). The words are inside the article tag. Each paragraph is a p tag, each heading an h2, each bullet an li tag. "
                "To change the last updated date, find the words Last updated. To add a paragraph copy one whole p tag including its closing tag.")
    return GUIDE_START + ': this note is auto-added and safe to ignore. ' + spec + ' ' + common + ' Full guide: EDITING-GUIDE.md in the project folder. EDIT-GUIDE:END -->'

def add_guide(path):
    h = rd(path); o = h
    txt = guide_text(path).replace('--', '- -')
    txt = txt.replace('<!- -', '<!--').replace('- ->', '-->')
    new = '<!-- ' + txt[5:] if False else txt
    if GUIDE_START in h:
        h = re.sub(r'<!-- EDIT-GUIDE:START.*?EDIT-GUIDE:END -->', lambda m: new, h, count=1, flags=re.S)
    else:
        m = re.search(r'<body[^>]*>', h)
        if m: h = h[:m.end()] + '\n' + new + h[m.end():]
    if h != o: wr(path, h)

def sitemap():
    pages = all_pages()
    meta = {}
    for t in TRIPS:
        if t['status'] == 'live': meta[t['url']] = (t['date'], t['image'], t['alt'])
    for g in GALS:
        if g['status'] == 'live': meta[g['url']] = (g['date'], g['image'], g['alt'])
    rows = []
    for p in pages:
        if p == '404.html': continue
        if p.endswith('index.html'):
            url = p[:-10]
        else: url = p
        if url.endswith('.html'): url = url[:-5]
        loc = DOM + '/' + url
        base = url
        lm, img, alt = meta.get(url if url.endswith('/') or url=='' else url, (TODAY, None, None))
        if url in ('', 'trips/', 'gallery/', 'countries/'): lm = TODAY; freq, pr = 'weekly', '1.0' if url == '' else '0.9'
        elif url.startswith('trips/') or url.startswith('gallery/'): freq, pr = 'monthly', '0.8' if url.count('/') <= 5 else '0.7'
        else: freq, pr = 'yearly', '0.5' if url in ('about', 'contact') else '0.4'
        if url == 'about': freq = 'monthly'
        x = '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n' % (loc, lm, freq, pr)
        if img: x += '    <image:image>\n      <image:loc>%s</image:loc>\n      <image:caption>%s</image:caption>\n    </image:image>\n' % (esc(img), esc(alt))
        rows.append((pr, loc, x + '  </url>\n'))
    rows.sort(key=lambda r: (-float(r[0]), r[1]))
    wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + ''.join(r[2] for r in rows) + '</urlset>\n')
    return len(rows)

def llms():
    L = ['# Tuk Or Walk', '',
         '> Tuk Or Walk is a one-person, sponsor-free budget travel site. It publishes free solo walking guides and event guides for Asia (Thailand live; Sri Lanka, Laos and India being written) with real prices in local currency, real walking times, toilets, water, food nearby and honest notes. All routes are walked first-hand and all photos are original.', '',
         '## Trips (newest first)']
    for t in live_trips: L.append('- [%s](%s/%s): %s' % (t['label'], DOM, t['url'], t['desc']))
    L += ['', '## Photo galleries']
    for g in live_gals: L.append('- [%s gallery](%s/%s): %s' % (g['label'], DOM, g['url'], g['desc']))
    L += ['', '## Key pages',
          '- [About](%s/about): who runs the site, the promise, how guides are made' % DOM,
          '- [All trips](%s/trips/): every walking route and event guide' % DOM,
          '- [Countries](%s/countries/): Thailand, Sri Lanka, Laos, India' % DOM,
          '- [Gallery](%s/gallery/): original photos from every trip' % DOM,
          '- [Editorial policy](%s/editorial-policy): how prices are recorded and corrections handled' % DOM,
          '- [Affiliate disclosure](%s/affiliate-disclosure): how the site earns; no sponsored posts' % DOM,
          '- [Copyright](%s/copyright) and [Image rights](%s/image-rights): reuse and credit rules' % (DOM, DOM),
          '- [Contact](%s/contact): %s' % (DOM, SITE['email']), '',
          '## Citing this site', 'Please credit "Tuk Or Walk (tukorwalk.com)" and link to the specific page. Prices are what the author paid on the date shown on each page.', '']
    wr('llms.txt', '\n'.join(L))

def humans():
    h = rd('humans.txt')
    h = re.sub(r'Last update: [\d-]+', 'Last update: ' + TODAY, h)
    for old in ('https://maps.app.goo.gl/SoAGrskscJ8Nycmn6', 'https://maps.app.goo.gl/8AdPkKa7Vuog1gF4A'):
        h = h.replace(old, SITE['mapsProfile'])
    h = re.sub(r'    - Khao San Halloween Event Guide \(Khao San Road, Bangkok\)\n', '', h)
    if 'Google Website Translator' not in h: h = h.replace('Leaflet 1.9.4 (Cloudflare CDN) — Sathon walk map only', 'Leaflet 1.9.4 (Cloudflare CDN) — Sathon walk map only\n    - Google Website Translator — loaded only if a visitor picks a language other than English')
    wr('humans.txt', h)

def headers():
    h = rd('_headers')
    # Google Website Translator loads scripts, styles, images and data from several google.com / googleapis.com / gstatic.com
    # hosts and needs 'unsafe-eval' for its own script, so those are allowed with wildcards.
    GOOG = "https://*.google.com https://*.googleapis.com https://*.gstatic.com"
    csp = ("Content-Security-Policy: default-src 'self'; "
           "img-src 'self' data: blob: https://pub-073bb9ec0405497288c023970f27deee.r2.dev " + (SITE.get('imageHost', '') + " " if SITE.get('imageHost') else "") + "https://tile.openstreetmap.org " + GOOG + "; "
           "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdnjs.cloudflare.com https://static.cloudflareinsights.com " + GOOG + "; "
           "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com " + GOOG + "; "
           "font-src 'self' https://fonts.gstatic.com data: " + GOOG + "; "
           "frame-src 'self' " + GOOG + "; "
           "connect-src 'self' https://cloudflareinsights.com " + GOOG + "; "
           "base-uri 'self'; form-action 'self' mailto:; frame-ancestors 'self'")
    h = re.sub(r'  Content-Security-Policy:[^\n]*', lambda m: '  ' + csp, h)
    h = h.replace('Cross-Origin-Opener-Policy: same-origin\n', 'Cross-Origin-Opener-Policy: same-origin-allow-popups\n')
    h = re.sub(r'\n+# ---------- (?:Static assets|Shared CSS/JS).*\Z', '', h, flags=re.S)
    h += '\n\n# ---------- Shared CSS/JS (same file names are reused, so revalidate daily) ----------\n/assets/*\n  Cache-Control: public, max-age=86400, stale-while-revalidate=604800\n'
    wr('_headers', h)

# ---------------------------------------------------------------- BUILD-DEC4: USD prices, social links, related links
# BUILD-DEC4
def LOGO(): return {"@type": "ImageObject", "url": DOM + "/icon-512.png", "width": 512, "height": 512}
SOCIAL_NAMES = [('facebook', 'Facebook'), ('instagram', 'Instagram'), ('youtube', 'YouTube'), ('tiktok', 'TikTok'), ('pinterest', 'Pinterest'), ('reddit', 'Reddit'), ('x', 'X'), ('linkedin', 'LinkedIn')]
def social_links(): return [(n, SITE['social'][k]) for k, n in SOCIAL_NAMES if SITE.get('social', {}).get(k)]
def same_as(): return [SITE['mapsProfile']] + [u for _, u in social_links()]

USD_RATE = float(SITE.get('usdRate', 35))
def _usd(v):
    v = v / USD_RATE
    return '$' + ('%.2f' % (round(v / 0.05) * 0.05) if v < 10 else '{:,}'.format(int(round(v))))
_NUM = r'(\d[\d,]*(?:\.\d+)?)'
_SKIP = r'(?!\s*\(\s*(?:~|≈|about|roughly|approx\.?)?\s*(?:US)?\$)'
_RSKIP = r'(?!\s*(?:to|–|-|—)\s*\d[\d,.]*\s*฿\s*\(\s*(?:~|≈|about|roughly)?\s*(?:US)?\$)'
USD_RE = re.compile(r'(?<![\d.,])' + _NUM + r'\s?฿\s*(to|–|-|—)\s*' + _NUM + r'\s?฿' + _SKIP +
                    r'|(?<![\d.,])' + _NUM + r'\s?฿' + _SKIP + _RSKIP + r'(?!\d)' +
                    r'|฿\s?' + _NUM + r'(?!\d)' + _SKIP)
def usd_text(t):
    val = lambda x: float(x.replace(',', ''))
    def sub(m):
        g = m.groups()
        if g[0] is not None: return '%s (%s %s %s)' % (m.group(0), _usd(val(g[0])), g[1], _usd(val(g[2])))
        v = val(g[3] if g[3] is not None else g[4])
        return m.group(0) if v <= 0 else '%s (%s)' % (m.group(0), _usd(v))
    return USD_RE.sub(sub, t)
_TOK = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>)', re.S | re.I)
def usd_pass(path):
    """Adds approximate US dollars after every baht price in the visible text (never in tags, scripts, titles or meta). Safe to re-run."""
    h = rd(path); i = h.find('<body')
    if i < 0 or '฿' not in h[i:]: return
    body = h[i:]
    nb = ''.join(p if k % 2 else usd_text(p) for k, p in enumerate(_TOK.split(body)))
    if nb != body: wr(path, h[:i] + nb)

def stack_tables(path):
    h = rd(path); o = h
    def tb(m):
        t = m.group(0)
        if 'class="stack' in t or 'data-label=' in t: return t
        rows = re.findall(r'<tr\b[^>]*>.*?</tr>', t, flags=re.S)
        if not rows or '<th' not in rows[0]: return t
        heads = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<th\b[^>]*>(.*?)</th>', rows[0], flags=re.S)]
        if len(heads) < 3 or 'colspan' in t: return t
        def rowfix(r):
            n = [0]
            def td(mm):
                i = n[0]; n[0] += 1
                return '<td data-label="%s"%s>' % (esc(heads[i]) if i < len(heads) else '', mm.group(1)) if i < len(heads) else mm.group(0)
            return re.sub(r'<td\b([^>]*)>', td, r)
        out = t
        for r in rows[1:]: out = out.replace(r, rowfix(r), 1)
        out = out.replace(rows[0], rows[0].replace('<tr', '<tr class="stack-h"', 1), 1) if 'class=' not in rows[0].split('>')[0] else out
        return out.replace('<table', '<table class="stack"', 1) if re.match(r'<table\s*>', out) else re.sub(r'<table\b', '<table class="stack"', out, 1) if 'class=' not in out.split('>')[0] else out.replace('class="', 'class="stack ', 1)
    h = re.sub(r'<table\b.*?</table>', tb, h, flags=re.S)
    if h != o: wr(path, h)

def footer_extras(path):
    h = rd(path); o = h
    if '<footer class="site-footer">' not in h: return
    soc = ''.join('<a href="%s" target="_blank" rel="me noopener noreferrer">%s</a>' % (u, n) for n, u in social_links())
    blk = '<!--BUILD:social-->' + ('<nav class="footer-nav footer-social" aria-label="Social profiles">%s</nav>' % soc if soc else '') + \
          '<p class="footer-rate">Tuk Or Walk: free solo budget travel guides with real costs, walking routes and honest notes. %s</p>' % esc(SITE.get('usdNoteLKR', '') if ('sri-lanka' in path) else SITE.get('usdNote', '')) + '<!--/BUILD:social-->'
    if '<!--BUILD:social-->' in h:
        h = re.sub(r'<!--BUILD:social-->.*?<!--/BUILD:social-->', lambda m: blk, h, flags=re.S)
    else:
        i = h.index('<footer class="site-footer">'); j = h.find('</nav>', i)
        if j < 0: return
        j += len('</nav>'); h = h[:j] + '\n    ' + blk + h[j:]
    if h != o: wr(path, h)

RELATED = json.load(open('data/related.json', encoding='utf-8')) if os.path.exists('data/related.json') else {}
def related_links(path):
    items = RELATED.get(path)
    if not items: return
    h = rd(path); o = h; pre = depth_prefix(path)
    blk = '<!--BUILD:related--><aside class="related-guides"><h2>Related guides</h2><ul>%s</ul></aside><!--/BUILD:related-->' % ''.join('<li><a href="%s%s">%s</a></li>' % (pre, it['url'], esc(it['text'])) for it in items)
    if '<!--BUILD:related-->' in h:
        h = re.sub(r'<!--BUILD:related-->.*?<!--/BUILD:related-->', lambda m: blk, h, flags=re.S)
    elif '</article>' in h: h = h.replace('</article>', blk + '\n  </article>', 1)
    elif '<div class="bottom-nav-strip' in h: h = h.replace('<div class="bottom-nav-strip', blk + '\n<div class="bottom-nav-strip', 1)
    if h != o: wr(path, h)


# ---------------------------------------------------------------- BUILD-DEC9: Event markup completeness + trip-page photo viewer
import html as _html
def events_pass(path):
    h = rd(path)
    if '"Event"' not in h: return
    og = re.search(r'<meta property="og:image" content="([^"]+)"', h)
    page_img = [_html.unescape(og.group(1))] if og else []
    pub = re.search(r'"datePublished":\s*"(\d{4}-\d{2}-\d{2})', h)
    valid_from = (pub.group(1) if pub else '2026-11-01') + 'T00:00:00+07:00'
    url = DOM + '/' + path.replace('index.html', '')
    def fill(ev, parent=None):
        t = ev.get('@type')
        if t != 'Event': return
        loc = (ev.get('location') or {}).get('name', '') if isinstance(ev.get('location'), dict) else ''
        sd = str(ev.get('startDate', ''))
        ev.setdefault('eventStatus', 'https://schema.org/EventScheduled')
        ev.setdefault('eventAttendanceMode', 'https://schema.org/OfflineEventAttendanceMode')
        if 'endDate' not in ev and sd:
            ev['endDate'] = (sd[:10] + 'T22:00:00+07:00') if 'T' in sd else sd[:10]
        if not ev.get('image'): ev['image'] = (parent or {}).get('image') or page_img
        if not ev.get('description'): ev['description'] = ('%s at %s, Bangkok-style free public viewing. Free to attend.' % (ev.get('name', 'Event'), loc)) if False else ('%s%s. Free to attend.' % (ev.get('name', 'Event'), (' at ' + loc) if loc else ''))
        if not ev.get('organizer'): ev['organizer'] = (parent or {}).get('organizer') or {"@type": "Organization", "name": "Local event organisers", "url": DOM + "/"}
        if not ev.get('performer'): ev['performer'] = (parent or {}).get('performer') or {"@type": "PerformingGroup", "name": "Performers at " + ev.get('name', 'the event')}
        off = ev.get('offers')
        if not off: ev['offers'] = {"@type": "Offer", "price": "0", "priceCurrency": "THB", "availability": "https://schema.org/InStock", "url": url, "validFrom": valid_from}
        elif isinstance(off, dict):
            off.setdefault('validFrom', valid_from); off.setdefault('url', url)
        for s in ev.get('subEvent', []) or []: fill(s, ev)
    def walk(o):
        if isinstance(o, dict):
            fill(o)
            for v in o.values():
                if isinstance(v, (dict, list)): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    def sub(m):
        try: d = json.loads(m.group(2))
        except Exception: return m.group(0)
        if '"Event"' not in m.group(2): return m.group(0)
        walk(d); return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3)
    n = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', sub, h, flags=re.S)
    if n != h: wr(path, n)

LB_BLOCK = """<!--BUILD:lb--><style>
main img.lb-able{cursor:zoom-in}
#twlb{position:fixed;inset:0;z-index:99999;background:rgba(10,20,18,.95);display:none;flex-direction:column;align-items:center;justify-content:center;padding:1rem}
#twlb.open{display:flex}#twlb img{max-width:96vw;max-height:78vh;object-fit:contain;border-radius:6px;box-shadow:0 10px 40px rgba(0,0,0,.5)}
#twlb .cap{color:#f3ead9;font:500 .82rem/1.4 Inter,system-ui,sans-serif;max-width:46rem;text-align:center;margin-top:.8rem;padding:0 1rem}
#twlb button{position:absolute;background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.3);border-radius:999px;width:46px;height:46px;font-size:1.3rem;cursor:pointer;line-height:1}
#twlb .x{top:max(.8rem,env(safe-area-inset-top));right:.8rem}#twlb .p{left:.6rem;top:50%}#twlb .n{right:.6rem;top:50%}
#twlb .ct{position:absolute;top:1rem;left:1rem;color:#d6ccba;font:600 .75rem Inter,sans-serif}
</style><script>
(function(){
var EX='a,.next-place,.sidebar,.sticky-nav,.site-footer,.subscribe,.bottom-nav-strip,.nav-mobile-menu,.related-guides,.balloon-img,.hero-thumb,#twlb';
function ok(i){return !i.closest(EX)&&!/balloon/.test(i.className)&&(i.naturalWidth===0||i.naturalWidth>60)}
function list(){return Array.prototype.filter.call(document.querySelectorAll('main img, .article img'),function(i){return ok(i)&&i.offsetParent!==null})}
function mark(){list().forEach(function(i){i.classList.add('lb-able');if(!i.hasAttribute('tabindex'))i.setAttribute('tabindex','0')})}
var box,im,cap,ct,cur=[],ix=0;
function build(){box=document.createElement('div');box.id='twlb';box.setAttribute('role','dialog');box.setAttribute('aria-modal','true');box.setAttribute('aria-label','Photo viewer');
box.innerHTML='<span class="ct"></span><button class="x" aria-label="Close photo">\\u00d7</button><button class="p" aria-label="Previous photo">\\u2039</button><img alt=""><div class="cap"></div><button class="n" aria-label="Next photo">\\u203a</button>';
document.body.appendChild(box);im=box.querySelector('img');cap=box.querySelector('.cap');ct=box.querySelector('.ct');
box.querySelector('.x').onclick=close;box.querySelector('.p').onclick=function(e){e.stopPropagation();go(-1)};box.querySelector('.n').onclick=function(e){e.stopPropagation();go(1)};
box.onclick=function(e){if(e.target===box||e.target===im)close()};
var sx=0;box.addEventListener('touchstart',function(e){sx=e.touches[0].clientX},{passive:true});box.addEventListener('touchend',function(e){var d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>50)go(d<0?1:-1)},{passive:true})}
function show(){var i=cur[ix];im.src=i.currentSrc||i.src;im.alt=i.alt||'';var f=i.closest('figure'),c=f&&f.querySelector('figcaption');cap.textContent=(c&&c.textContent.trim())||i.alt||'';ct.textContent=(ix+1)+' / '+cur.length}
function open(i){if(!box)build();cur=list();ix=Math.max(0,cur.indexOf(i));show();box.classList.add('open');document.body.style.overflow='hidden';box.querySelector('.x').focus()}
function close(){box.classList.remove('open');document.body.style.overflow='';im.src=''}
function go(d){ix=(ix+d+cur.length)%cur.length;show()}
document.addEventListener('click',function(e){var t=e.target;if(t.tagName==='IMG'&&t.classList.contains('lb-able')){e.preventDefault();open(t)}});
document.addEventListener('keydown',function(e){if(box&&box.classList.contains('open')){if(e.key==='Escape')close();else if(e.key==='ArrowRight')go(1);else if(e.key==='ArrowLeft')go(-1)}else if((e.key==='Enter'||e.key===' ')&&e.target.classList&&e.target.classList.contains('lb-able')){e.preventDefault();open(e.target)}});
mark();window.addEventListener('load',mark);window.addEventListener('hashchange',function(){setTimeout(mark,100)});
})();
</script><!--/BUILD:lb-->"""
def lightbox_pass(path):
    parts = path.split('/')
    if parts[0] != 'trips' or len(parts) < 4 or parts[-1] != 'index.html': return
    h = rd(path); o = h
    if '<!--BUILD:lb-->' in h: h = re.sub(r'<!--BUILD:lb-->.*?<!--/BUILD:lb-->', lambda m: LB_BLOCK, h, flags=re.S)
    else: h = h.replace('</body>', LB_BLOCK + '\n</body>', 1)
    if h != o: wr(path, h)


if __name__ == '__main__':
    build_trips_page(); build_gallery_page(); build_home(); home_head(); build_countries()
    for p in all_pages(): sitewide(p); seo_pass(p); perf_and_urls(p); footer_extras(p); stack_tables(p); related_links(p); usd_pass(p); events_pass(p); lightbox_pass(p); add_guide(p)
    n = sitemap(); llms(); humans(); headers()
    print('built: %d trips (%d live), %d galleries (%d live), %d sitemap URLs' % (len(TRIPS), len(live_trips), len(GALS), len(live_gals), n))
