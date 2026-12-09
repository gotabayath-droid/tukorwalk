#!/usr/bin/env python3
"""Writes the Mahamodara Beach (Galle, Sri Lanka) trip page and photo gallery, using the Vijit pages as layout templates,
and updates data/trips.json + data/galleries.json. Edit the DATA section, run this, then run: python3 tools/build.py"""
import re, os, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='\n').write(s)
E = lambda s: html.escape(s, quote=True)
SITE = json.load(open('data/site.json', encoding='utf-8')); DOM = SITE['domain']
R2 = 'https://pub-073bb9ec0405497288c023970f27deee.r2.dev/Sri%20Lanka/Galle/'
TS, GS = 'mahamodara-beach-galle', 'mahamodara-beach-galle'
TDIR, GDIR = 'trips/sri-lanka/galle/%s/' % TS, 'gallery/sri-lanka/galle/%s/' % GS
TURL, GURL = DOM + '/' + TDIR, DOM + '/' + GDIR
PUB = '2026-12-09'
VT, VG = 'trips/thailand/bangkok/vijit-chao-phraya-2026/index.html', 'gallery/thailand/bangkok/vijit-chao-phraya-2026/index.html'
OLD_T = DOM + '/trips/thailand/bangkok/vijit-chao-phraya-2026/'; OLD_G = DOM + '/gallery/thailand/bangkok/vijit-chao-phraya-2026/'
OLD_IMG = 'https://pub-073bb9ec0405497288c023970f27deee.r2.dev/thailand/bangkok/vijit-chao-phraya-2026/drone-show/vijit-chao-phraya-2026-wat-arun-hero.webp'
OLD_GIMG = 'https://pub-073bb9ec0405497288c023970f27deee.r2.dev/thailand/bangkok/vijit-chao-phraya-2026/drone-show/vijit-chao-phraya-2026-fireworks-burst-finale.webp'

# ============================ DATA ============================
P = {  # key: (file, alt, caption)
 'hero': ('rocky-shoreline-sunset-mahamodara-beach-galle.webp', 'Rocky shoreline sunset at Mahamodara Beach, Galle, Sri Lanka', 'The main view: rocky shoreline and a calm sunset at Mahamodara Beach.'),
 'calm': ('calm-indian-ocean-waves-mahamodara-beach-galle.webp', 'Calm Indian Ocean waves at Mahamodara Beach, Galle', 'Calm, gentle waves, good for a relaxed sea bath.'),
 'people': ('beachgoers-shoreline-mahamodara-beach-galle-sri-lanka.webp', 'Beachgoers on the calm shoreline at Mahamodara Beach, Galle, Sri Lanka', 'Local beachgoers on the uncrowded shoreline.'),
 'palms': ('mahamodara-beach-palm-trees-galle-sri-lanka.webp', 'Palm trees lining Mahamodara Beach, Galle, Sri Lanka', 'Palm trees give natural shade along the back of the beach.'),
 'rocks': ('offshore-rocks-ocean-horizon-mahamodara-beach-galle.webp', 'Offshore rocks and the ocean horizon at Mahamodara Beach, Galle', 'Offshore rocks and the open ocean horizon.'),
 'turtle1': ('baby-sea-turtle-crawling-sand-mahamodara-beach-galle.webp', 'Baby sea turtle crawling on the sand at Mahamodara Beach, Galle', 'A rare natural sighting: a baby sea turtle crawling across the sand.'),
 'turtle2': ('baby-sea-turtle-entering-ocean-mahamodara-beach-galle.webp', 'Baby sea turtle entering the ocean at Mahamodara Beach, Galle', 'Baby turtles reaching the ocean on their own.'),
 'turq': ('turquoise-ocean-waves-mahamodara-beach-galle.webp', 'Turquoise ocean waves near the shore at Mahamodara Beach, Galle', 'Turquoise, gentle waves near the shore.'),
 'foot': ('single-footprint-wet-sand-mahamodara-beach-galle.webp', 'Single footprint in the wet sand at Mahamodara Beach, Galle', 'A single footprint in the wet sand: uncrowded and pristine.'),
}
def src(k): return R2 + P[k][0]
def fig(k, cls=''): return '<figure><img loading="lazy" decoding="async" src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (src(k), E(P[k][1]), E(P[k][2]))
def grid(*ks): return '<div class="photo-grid fade-in">%s</div>' % ''.join(fig(k) for k in ks)
HERO_FIG = '<figure class="feature fade-in"><img src="%s" alt="%s" width="1600" height="900" fetchpriority="high" decoding="async"><figcaption>%s</figcaption></figure>' % (src('hero'), E(P['hero'][1]), E(P['hero'][2]))

TITLE = 'Mahamodara Beach, Galle: Calm Sea Bath, Turtles, Costs'
DESC = 'Quiet Mahamodara Beach near Galle: free entry, calm sea bath, baby turtles, bus about 100 LKR ($0.35). Safety, facilities, sunset time and costs.'
KEYW = 'mahamodara beach, mahamodara beach galle, galle beach, quiet beach galle, sea bath galle, baby turtles galle, sea turtle farm mahamodara, sri lanka budget travel, tuk or walk'
H1 = 'Mahamodara Beach, Galle'
H1EM = 'a calm, uncrowded sea bath and a 100 LKR bus ride'
LEDE = 'A quiet, uncrowded beach near Galle Town for relaxing, calm swimming and the occasional baby turtle. Free to enter, a short local bus ride from Galle, with real costs in rupees and US dollars.'

FAQ = [
 ('Is Mahamodara Beach crowded?', 'No. Unlike the busier beaches around Galle Town, Mahamodara stays peaceful, with few vendors and no pushy touts. It is mostly local families and a handful of travelers.'),
 ('Can I swim at Mahamodara Beach?', 'Yes, it is one of the calmest places for a sea bath near Galle. Stay close to the shore, do not go far out, and wear water shoes on the rocky side. Seas are roughest during the southwest monsoon, roughly May to October.'),
 ('Is Mahamodara Beach a turtle watching place?', 'Not formally. It is a natural, undeveloped beach where baby turtles are sometimes seen heading to the sea. If you want a sure look at turtles, the Sea Turtle Farm in Mahamodara is close by. If you do see hatchlings on the beach, watch from a distance, with no lights and no touching.'),
 ('How do I get to Mahamodara Beach from Galle?', 'The cheapest way is a local bus from Galle Town, about 100 LKR (about $0.35); tell the conductor "Mahamodara Beach" or "near Mahamodara Hospital". A PickMe or Uber is about 300 to 350 LKR ($1.00 to $1.15), and a street tuk-tuk up to about 500 LKR ($1.65), so agree the price first.'),
 ('How much does a visit to Mahamodara Beach cost?', 'Entry is free. A basic round trip by bus plus a local snack is about 250 to 350 LKR (under $1.20).'),
 ('Are there facilities near Mahamodara Beach?', 'Yes. There is a food court opposite the beach, roadside drink shops, public washrooms and a supermarket nearby.'),
 ('When is the best time to visit Mahamodara Beach?', 'You can visit year-round. Arrive around 4:30 to 5:00 PM for calm water and the sunset. The sea is calmest in the dry season, roughly November to April; from May to October the southwest monsoon brings rougher water, so swim only on calm days.'),
 ('What else is near Mahamodara Beach?', 'The Sea Turtle Farm in Mahamodara, Mahamodara Lake and its mangroves for birdwatching, and Galle Fort, which is a short ride away.'),
]
ROWS = [('Bus, Galle Town to Mahamodara', '~100', '~$0.35', 'Drops you at the main road, a few steps from the sand'),
        ('Local snack or drink', '50 to 150', '$0.15 to $0.50', 'Roadside shops or the food court'),
        ('Bus, Mahamodara to Galle Town', '~100', '~$0.35', 'Easy return trip'),
        ('Total basic cost', '~250 to 350', 'under $1.20', 'Entry to the beach is free'),
        ('Optional: tuk-tuk return', '~300 to 350', '$1.00 to $1.15', 'If returning after dark or with gear')]
def table():
    return '<div class="tbl plain fade-in"><table><tr><th>Item</th><th>LKR</th><th>US$ approx.</th><th>Notes</th></tr>%s</table></div>' % ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % tuple(E(x) for x in r) for r in ROWS)

def main_html():
    h = []
    A = h.append
    A('<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../../../../">Home</a></li><li><a href="../../../../trips/">Trips</a></li><li><span aria-current="page">Mahamodara Beach, Galle</span></li></ol></nav>')
    A('<header class="hero"><span class="eyebrow fade-in">Beach guide · Galle · Sri Lanka</span><h1 class="fade-in">%s<br><em>%s</em></h1><p class="lede fade-in">%s</p>' % (E(H1), E(H1EM), E(LEDE)))
    A('<div class="trip-badges fade-in"><span>✓ Free to enter</span><span>✓ Calm sea bath</span><span>✓ Uncrowded</span><span>✓ Under $1.20 round trip</span></div></header>')
    A('<div class="trip-nav-row fade-in"><a href="../../../../trips/">← All trips</a><a href="../../../../gallery/sri-lanka/galle/%s/">Photo gallery →</a></div>' % GS)
    A('<div class="trip-meta fade-in"><div>Place<strong>Mahamodara, Galle</strong></div><div>Entry<strong>Free</strong></div><div>Best time<strong>4:30 PM</strong></div><div>Budget<strong>~300 LKR ($1)</strong></div></div>')
    A(HERO_FIG)
    A('<article class="article">')
    A('<div class="info-box fade-in" id="quick-answer"><h3>Quick answer</h3><p class="lead">Mahamodara Beach is the best spot near Galle Town for a calm sea bath away from the crowds. It is quiet, has very few people, and the water is gentle near the shore. It is <strong>not</strong> a formal turtle-watching place, but it is a natural nesting beach, so you might get lucky and see baby turtles heading to the sea. A visit costs almost nothing: a local bus is about 100 LKR (about $0.35) each way, and a snack is cheap.</p></div>')
    A('<div class="info-box fade-in" id="beach-glance"><h3>The beach at a glance</h3><ul>'
      '<li><span>What</span> A quiet, natural beach for a calm sea bath and sunset</li>'
      '<li><span>Where</span> Mahamodara, just outside Galle Town, right off the main coastal road</li>'
      '<li><span>Entry</span> Free. No tickets, no private zones</li>'
      '<li><span>Arrive</span> Around 4:30 to 5:00 PM for calm water and the sunset</li>'
      '<li><span>Bring</span> Swimwear, water shoes or sturdy sandals, a towel, small cash notes</li>'
      '<li><span>Budget</span> About 300 to 500 LKR ($1.00 to $1.65) for transport and snacks</li></ul></div>')
    A('<h2 class="fade-in">Contents</h2><ol class="toc fade-in"><li><a href="#why-mahamodara">1. Why Mahamodara Beach</a></li><li><a href="#getting-there">2. Getting there from Galle Town</a></li><li><a href="#experience">3. The beach experience</a></li><li><a href="#turtles">4. Baby turtles and the Sea Turtle Farm</a></li><li><a href="#facilities">5. Food, drinks and facilities</a></li><li><a href="#safety">6. Swimming and safety</a></li><li><a href="#when">7. Best time to visit</a></li><li><a href="#budget">8. Budget and tips</a></li><li><a href="#faq">9. FAQ</a></li></ol>')
    A('<h2 id="why-mahamodara" class="fade-in">Why Mahamodara Beach</h2><p class="fade-in">Many beaches around Galle are crowded with tourists, vendors and noise. Mahamodara is different. It stays peaceful and quiet, with no pushy touts and no bargaining hassle, which makes it a genuine local escape for a relaxed sea bath and an open sunset over the Indian Ocean.</p>'
      '<p class="fade-in">The sand is soft and the foreshore is largely undeveloped, with palm trees behind it. Next to the beach, Mahamodara Lake and its mangroves add a small wetland where you can watch for waterbirds, so a short walk between sea and lagoon is a pleasant way to spend an hour.</p>' + grid('calm', 'turq'))
    A('<h2 id="getting-there" class="fade-in">Getting there from Galle Town</h2><p class="fade-in">The route is short, cheap and easy. The beach sits right beside the main road, so there is no long walk down hidden lanes.</p>'
      '<ul class="fade-in"><li><strong>Bus (best value):</strong> about 100 LKR (about $0.35). Tell the conductor <em>"Mahamodara Beach"</em> or <em>"near Mahamodara Hospital"</em> and you are dropped a few steps from the sand.</li>'
      '<li><strong>PickMe or Uber:</strong> about 300 to 350 LKR ($1.00 to $1.15). App-metered, and best if you have beach gear or are returning after dark.</li>'
      '<li><strong>Street tuk-tuk:</strong> up to about 500 LKR ($1.65). Always agree the price before you get in.</li></ul>' + grid('people'))
    A('<h2 id="experience" class="fade-in">The beach experience</h2><p class="fade-in">Mahamodara mixes soft sand with interesting natural features. Palm trees line the back of the beach and give shade. On one side a small, quiet stream meets the ocean, which makes a peaceful viewpoint and a working local fishing spot, so the place feels like an everyday coast, not a resort strip.</p>' + grid('palms', 'rocks'))
    A('<h2 id="turtles" class="fade-in">Baby turtles and the Sea Turtle Farm</h2><p class="fade-in"><strong>Important:</strong> Mahamodara Beach is <em>not</em> a formal turtle-watching place. It is a natural, undeveloped nesting beach. Because it is quiet and dark at night, sea turtles sometimes lay eggs here, and with luck you may see hatchlings making their way to the water.</p>' + grid('turtle1', 'turtle2') +
      '<h3 class="fade-in">Turtle etiquette</h3><ul class="fade-in"><li><strong>Keep your distance:</strong> watch from a few meters away and do not surround them.</li><li><strong>No lights or flash:</strong> artificial light disorients hatchlings, which find the sea by its brightness.</li><li><strong>Do not touch:</strong> never pick up a hatchling or an egg. The crawl to the water is part of their development.</li><li><strong>If one heads the wrong way</strong> (toward the road), tell a local or hotel staff instead of grabbing it yourself.</li></ul>'
      '<h3 class="fade-in">Sea Turtle Farm, Mahamodara</h3><p class="fade-in">If you want a sure look at turtles, there is a Sea Turtle Farm in Mahamodara, close to the beach, that you can visit on the same trip. I have not checked its ticket price or opening hours, so ask on arrival.</p>')
    A('<h2 id="facilities" class="fade-in">Food, drinks and facilities</h2><p class="fade-in">Unlike many quiet beaches, Mahamodara has practical amenities close by:</p><ul class="fade-in"><li><strong>Food court:</strong> directly opposite the beach, with local Sri Lankan meals at fair prices.</li><li><strong>Roadside shops:</strong> small vendors along the approach sell cold drinks and basic snacks.</li><li><strong>Washrooms and a supermarket:</strong> public washrooms and a supermarket are nearby, so it works well for a half-day trip.</li></ul>')
    A('<h2 id="safety" class="fade-in">Swimming and safety</h2><p class="fade-in">This is one of the best places for a sea bath near Galle, but basic ocean safety applies:</p><ul class="fade-in"><li><strong>Stay close to shore:</strong> the water is calm near the sand, but <strong>do not go far out</strong>.</li><li><strong>The rocky side:</strong> it has calm natural pools for wading. <strong>Wear water shoes or sturdy sandals</strong> to protect your feet from sharp rocks and sea urchins (locally called <em>"ikiri fish"</em>).</li><li><strong>Stream mouth:</strong> the banks can be slippery and currents at the mouth can be stronger than they look. Keep back from the edge and do not wade across.</li></ul>' + grid('turq'))
    A('<h2 id="when" class="fade-in">Best time to visit</h2><p class="fade-in">You can visit all year, and late afternoon is best: arrive around <strong>4:30 to 5:00 PM</strong> for calm water and the sunset. For swimming, the south coast is calmest in the dry season, roughly <strong>November to April</strong>. From May to October the southwest monsoon brings rain and rougher seas, so swim only on calm days.</p>')
    A('<h2 id="budget" class="fade-in">Budget and tips</h2><p class="fade-in">Prices in rupees (LKR) with approximate US dollars at about 300 LKR = US$1.</p>' + table() +
      '<h3 class="fade-in">Tips</h3><ul class="fade-in"><li>Arrive by 4:30 PM to get a good spot, enjoy the calm water and catch the sunset.</li><li>Carry small cash notes for the bus and roadside vendors.</li><li>Bring a bag that closes at the front and a power bank.</li><li>Leave no trace: take your rubbish with you to keep the beach clean for the turtles.</li></ul>' + grid('foot'))
    A('<h2 id="faq" class="fade-in">Mahamodara Beach: questions</h2><div class="faq fade-in">%s</div>' % ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(q), E(a)) for i, (q, a) in enumerate(FAQ)))
    A('<h3 class="fade-in">About the photos</h3><p class="fade-in">Photos were taken at this public, natural beach. If you appear in a photo and would like it removed, email <a href="mailto:hello@tukorwalk.com">hello@tukorwalk.com</a> and it will be taken down promptly.</p>')
    A('<a class="next-place fade-in" href="../../../../gallery/sri-lanka/galle/%s/"><span class="next-place-inner"><span class="next-place-thumb"><img src="%s" alt="%s" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Photo gallery · 9 photos</span><span class="next-place-title">Mahamodara Beach gallery</span><span class="next-place-desc">Calm waves, palms, rocks and baby turtles, shot on foot.</span><span class="next-place-arrow">Open the gallery →</span></span></span></a>' % (GS, src('hero'), E(P['hero'][1])))
    A('</article>')
    return ''.join(h)

def sidebar(kind):
    if kind == 'trip':
        items = [('why-mahamodara', 'Why Mahamodara'), ('getting-there', 'Getting there'), ('experience', 'The beach'), ('turtles', 'Baby turtles'), ('facilities', 'Food and facilities'), ('safety', 'Swimming and safety'), ('when', 'Best time'), ('budget', 'Budget and tips'), ('faq', 'FAQ')]
        li = ''.join('<li><a href="#%s"><span class="num">%d</span><span class="label"><strong>%s</strong><small>On this page</small></span></a></li>' % (a, i, b) for i, (a, b) in enumerate(items, 1))
        return ('<aside class="sidebar fade-in" aria-label="Beach info"><div class="sidebar-card"><div class="sidebar-head"><span class="kicker">beach guide</span><h3>Mahamodara Beach</h3><div class="meta">Free · Galle · Sri Lanka</div></div><ul class="sidebar-list"><li class="overview current" aria-current="page"><a href="#quick-answer"><span class="num" aria-hidden="true">★</span><span class="label"><strong>Quick answer</strong><small>You are here</small></span></a></li>%s</ul>'
                '<div class="sidebar-foot"><a class="sidebar-next" href="../../../../gallery/sri-lanka/galle/%s/">See all 9 photos →</a><div class="sidebar-tabs"><a href="../../../../countries/?country=srilanka">More in Sri Lanka</a><a href="../../../../trips/">All trips</a></div></div></div></aside>') % (li, GS)
    items = [('g-sea', 'Sea and shoreline', 4), ('g-beach', 'Sand, palms and people', 3), ('g-turtles', 'Baby turtles', 2)]
    li = ''.join('<li><a href="#%s"><span class="num">%d</span><span class="label"><strong>%s</strong><small>%d photos</small></span></a></li>' % (a, i, b, n) for i, (a, b, n) in enumerate(items, 1))
    return ('<aside class="sidebar fade-in" aria-label="Gallery info"><div class="sidebar-card"><div class="sidebar-head"><span class="kicker">photo gallery</span><h3>Mahamodara Beach</h3><div class="meta">3 sections · 9 photos · Galle</div></div><ul class="sidebar-list"><li class="overview current" aria-current="page"><a href="#main"><span class="num" aria-hidden="true">★</span><span class="label"><strong>All photos</strong><small>You are here</small></span></a></li>%s</ul>'
            '<div class="sidebar-foot"><a class="sidebar-next" href="../../../../trips/sri-lanka/galle/%s/">Read the beach guide →</a><div class="sidebar-tabs"><a href="../../../../gallery/">All galleries</a><a href="../../../../trips/">All trips</a></div></div></div></aside>') % (li, TS)

def ld_trip():
    imgs = [src(k) for k in ('hero', 'calm', 'people', 'palms', 'turtle1')]
    return {"@context": "https://schema.org", "@graph": [
      {"@type": "Organization", "@id": DOM + "/#org", "name": "Tuk Or Walk", "url": DOM + "/", "email": SITE['email'], "sameAs": [SITE['mapsProfile']]},
      {"@type": "WebSite", "@id": DOM + "/#website", "url": DOM + "/", "name": "Tuk Or Walk", "publisher": {"@id": DOM + "/#org"}, "inLanguage": "en"},
      {"@type": "Article", "headline": "Mahamodara Beach, Galle: Calm Sea Bath, Baby Turtles and Real Costs", "description": DESC, "image": imgs, "thumbnailUrl": imgs[0], "datePublished": PUB, "dateModified": PUB,
       "author": {"@type": "Organization", "name": "Tuk Or Walk", "url": DOM + "/"}, "publisher": {"@id": DOM + "/#org"}, "mainEntityOfPage": TURL, "inLanguage": "en",
       "about": {"@type": "Beach", "name": "Mahamodara Beach", "isAccessibleForFree": True, "address": {"@type": "PostalAddress", "addressLocality": "Galle", "addressRegion": "Southern Province", "addressCountry": "LK"}, "image": imgs[0]}},
      {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Trips", "item": DOM + "/trips/"}, {"@type": "ListItem", "position": 3, "name": "Mahamodara Beach, Galle"}]},
      {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}

def head_swap(t, title, desc, kw, canon_old, canon_new, img_old, img_new, alt_new, ld, og_type='article'):
    i = t.index('<body'); head, body = t[:i], t[i:]
    head = head.replace(canon_old, canon_new).replace(img_old, img_new)
    head = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % E(title), head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(desc), head, count=1)
    head = re.sub(r'(<meta name="keywords" content=")[^"]*', lambda m: m.group(1) + E(kw), head, count=1)
    for pr in ('og:title', 'twitter:title'): head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + E(title), head, count=1)
    for pr in ('og:description', 'twitter:description'): head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + E(desc), head, count=1)
    for pr in ('og:image:alt', 'twitter:image:alt'): head = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + E(alt_new), head, count=1)
    head = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m.group(1) + json.dumps(ld, ensure_ascii=False) + m.group(2), head, count=1, flags=re.S)
    return head, body

def make_trip():
    t = rd(VT)
    head, body = head_swap(t, TITLE, DESC, KEYW, OLD_T, TURL, OLD_IMG, src('hero'), P['hero'][1], ld_trip())
    a = body.index('<div class="layout">'); b = body.index('<div class="bottom-nav-strip')
    pre = body[:a]
    post = body[b:]
    post = re.sub(r'<div class="bottom-nav-strip.*?</div>', '<div class="bottom-nav-strip fade-in"><a href="../../../../trips/">← All trips</a><a class="next-link" href="../../../../gallery/sri-lanka/galle/%s/">Photo gallery →</a></div>' % GS, post, count=1, flags=re.S)
    post = re.sub(r'<script>\s*\(function\(\)\{try\{\s*var f=new Intl.*?</script>\s*', '', post, flags=re.S)  # Vijit-only schedule script
    page = head + pre + '<div class="layout">\n<main id="main">\n' + main_html() + '\n</main>\n' + sidebar('trip') + '\n</div>\n' + post
    assert 'tonight-badge' not in page and 'Wat Arun' not in re.sub(r'<script.*?</script>', '', page, flags=re.S), 'leftover Vijit text'
    wr(TDIR + 'index.html', page)

GAL_SECS = [('g-sea', 'Sea and shoreline', ['rocks', 'calm', 'turq', 'hero']), ('g-beach', 'Sand, palms and people', ['palms', 'people', 'foot']), ('g-turtles', 'Baby turtles', ['turtle1', 'turtle2'])]
GFAQ = [('What is in the Mahamodara Beach gallery?', '9 original photos of Mahamodara Beach near Galle, Sri Lanka: the rocky shoreline and sunset, calm turquoise water, palm trees, local beachgoers and baby sea turtles.'),
        ('Can I use these photos?', 'You can share the gallery link freely, including its preview image. For any other use, read the photo and image rights page first.'),
        ('I appear in a photo. Can it be removed?', 'Yes. Photos were taken at a public beach; email hello@tukorwalk.com and the photo will be removed promptly.'),
        ('Where are the costs, bus route and safety advice?', 'The Mahamodara Beach guide covers the bus from Galle, real costs in rupees and dollars, swimming safety, facilities and turtle etiquette.')]
def make_gallery():
    g = rd(VG)
    GT, GD = 'Mahamodara Beach Galle Photos: Calm Sea, Baby Turtles', '9 original photos of Mahamodara Beach near Galle, Sri Lanka: rocky shoreline sunset, calm turquoise waves, palm trees and baby sea turtles. Free to view.'
    ld = {"@context": "https://schema.org", "@graph": [
      {"@type": "Organization", "@id": DOM + "/#org", "name": "Tuk Or Walk", "url": DOM + "/", "email": SITE['email'], "sameAs": [SITE['mapsProfile']]},
      {"@type": "WebSite", "@id": DOM + "/#website", "url": DOM + "/", "name": "Tuk Or Walk", "publisher": {"@id": DOM + "/#org"}, "inLanguage": "en"},
      {"@type": ["ImageGallery", "CollectionPage"], "@id": GURL + "#page", "url": GURL, "name": "Mahamodara Beach photo gallery", "description": GD, "inLanguage": "en", "datePublished": PUB, "dateModified": PUB, "isPartOf": {"@id": DOM + "/#website"}, "publisher": {"@id": DOM + "/#org"},
       "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": src('hero'), "caption": P['hero'][1]},
       "image": [{"@type": "ImageObject", "contentUrl": src(k), "caption": P[k][1], "creator": {"@type": "Organization", "name": "Tuk Or Walk"}, "creditText": "Tuk Or Walk", "copyrightNotice": "© 2026 Tuk Or Walk", "acquireLicensePage": DOM + "/image-rights"} for k in P]},
      {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Gallery", "item": DOM + "/gallery/"}, {"@type": "ListItem", "position": 3, "name": "Mahamodara Beach Photo Gallery"}]},
      {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in GFAQ]}]}
    head, body = head_swap(g, GT, GD, 'mahamodara beach photos, galle beach photos, baby sea turtle sri lanka, sri lanka beach gallery, tuk or walk', OLD_G, GURL, OLD_GIMG, src('hero'), P['hero'][1], ld)
    head = head.replace(OLD_T, TURL)
    a = body.index('<div class="layout">'); b = body.index('<div class="bottom-nav-strip')
    pre, post = body[:a], body[b:]
    post = re.sub(r'<div class="bottom-nav-strip.*?</div>', '<div class="bottom-nav-strip fade-in"><a href="../../../../gallery/">← All galleries</a><a class="next-link" href="../../../../trips/sri-lanka/galle/%s/">Beach guide →</a></div>' % TS, post, count=1, flags=re.S)
    m = []
    A = m.append
    A('<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../../../../">Home</a></li><li><a href="../../../../gallery/">Gallery</a></li><li><span aria-current="page">Mahamodara Beach Photo Gallery</span></li></ol></nav>')
    A('<header class="hero"><span class="eyebrow fade-in">Gallery · Galle, Sri Lanka</span><h1 class="fade-in">Mahamodara Beach Photos<br><em>calm sea, palms and baby turtles near Galle</em></h1><p class="lede fade-in">A quiet beach just outside Galle Town: rocky shoreline at sunset, calm turquoise water and the odd baby turtle. Going yourself? See the <a href="../../../../trips/sri-lanka/galle/%s/">Mahamodara Beach guide with bus costs and safety tips</a>.</p><div class="trip-badges fade-in"><span>✓ Shot in person</span><span>✓ No stock, no filters</span><span>✓ 9 photos</span></div></header>' % TS)
    A('<div class="trip-nav-row fade-in"><a href="../../../../gallery/">← All galleries</a><a href="../../../../trips/sri-lanka/galle/%s/">Beach guide →</a></div>' % TS)
    A('<div class="trip-meta fade-in"><div>Photos<strong>9</strong></div><div>Sections<strong>3</strong></div><div>Place<strong>Mahamodara</strong></div><div>Entry<strong>Free</strong></div></div>')
    A(HERO_FIG)
    A('<p class="intro-p fade-in">This is the photo gallery for Mahamodara Beach near Galle. Tap any photo to open it full size. For the bus route, costs and swimming safety, read the <a href="../../../../trips/sri-lanka/galle/%s/">full beach guide</a>.</p>' % TS)
    for sid, name, ks in GAL_SECS:
        A('<section class="gsec" id="%s"><h2 class="fade-in">%s</h2><p class="sec-count fade-in">%d photos</p><div class="place-grid">%s</div></section>' % (sid, E(name), len(ks), ''.join('<a href="%s" data-lightbox="%s"><img src="%s" alt="%s" loading="lazy" decoding="async"></a>' % (src(k), sid, src(k), E(P[k][1])) for k in ks)))
    A('<h2 class="fade-in" style="margin-top:2.6rem">Photo questions</h2><div class="faq fade-in">%s</div>' % ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(q), E(a)) for i, (q, a) in enumerate(GFAQ)))
    A('<a class="next-place fade-in" href="../../../../trips/sri-lanka/galle/%s/"><span class="next-place-inner"><span class="next-place-thumb"><img src="%s" alt="%s" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Beach guide</span><span class="next-place-title">Mahamodara Beach guide</span><span class="next-place-desc">Bus route, real costs, swimming safety, facilities and turtle etiquette.</span><span class="next-place-arrow">Read the guide →</span></span></span></a>' % (TS, src('calm'), E(P['calm'][1])))
    page = head + pre + '<div class="layout">\n<main id="main">\n' + ''.join(m) + '\n</main>\n' + sidebar('gal') + '\n</div>\n' + post
    assert 'Wat Arun' not in re.sub(r'<script.*?</script>', '', page, flags=re.S), 'leftover Vijit text'
    wr(GDIR + 'index.html', page)

def update_data():
    t = json.load(open('data/trips.json', encoding='utf-8'))
    for x in t:
        if x['id'] == 'galle-coast-walk':
            x.update(id=TS, status='live', date=PUB, url=TDIR, label='Mahamodara Beach, Galle', homeTitle='Mahamodara Beach, Galle: a calm sea bath and baby turtles',
                     desc='A quiet, free beach near Galle for a calm sea bath, sunset and the odd baby turtle. Local bus about 100 LKR ($0.35), safety tips, facilities and real costs.',
                     image=src('hero'), alt=P['hero'][1], stats=["<strong>Free</strong> entry", "<strong>~100 LKR</strong> bus", "<strong>Galle</strong>"], home=["Free entry", "Calm sea bath", "Galle"], gallery=GDIR)
            x.pop('homeOrder', None)
        if x['id'] == 'vijit-chao-phraya-2026': x['homeOrder'] = 1
    json.dump(t, open('data/trips.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    g = json.load(open('data/galleries.json', encoding='utf-8'))
    for x in g:
        if x['id'] == 'galle':
            x.update(id=GS, status='live', date=PUB, url=GDIR, label='Mahamodara Beach photos', photos=9, desc='A quiet beach near Galle: rocky shoreline sunset, calm turquoise water, palm trees and baby sea turtles. 9 original photos, free to view.',
                     image=src('hero'), alt=P['hero'][1], stats=["<strong>9</strong> photos", "<strong>Free</strong> beach", "<strong>Galle</strong>"], trip=TDIR)
    json.dump(g, open('data/galleries.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    X = json.load(open('data/seo.json', encoding='utf-8'))
    X[TDIR + 'index.html'] = {'title': TITLE, 'description': DESC}
    X[GDIR + 'index.html'] = {'title': 'Mahamodara Beach Galle Photos: Calm Sea, Baby Turtles', 'description': '9 original photos of Mahamodara Beach near Galle, Sri Lanka: rocky shoreline sunset, calm turquoise waves, palm trees and baby sea turtles. Free to view.'}
    json.dump(X, open('data/seo.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    R = json.load(open('data/related.json', encoding='utf-8'))
    json.dump(R, open('data/related.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    make_trip(); make_gallery(); update_data(); print('Mahamodara trip + gallery written')
