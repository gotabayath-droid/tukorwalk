#!/usr/bin/env python3
"""Writes the ICONSIAM trip page + photo gallery (Vijit pages as layout templates) and updates data/*.json.
Edit the DATA section, run this, then run: python3 tools/build.py"""
import re, os, json, html, sys
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import make_mahamodara as M
rd, wr, E, head_swap = M.rd, M.wr, M.E, M.head_swap
SITE = M.SITE; DOM = M.DOM
import openpyxl
BASE = 'https://pub-073bb9ec0405497288c023970f27deee.r2.dev/'
TS = GS = 'iconsiam-bangkok'
TDIR, GDIR = 'trips/thailand/bangkok/%s/' % TS, 'gallery/thailand/bangkok/%s/' % GS
TURL, GURL = DOM + '/' + TDIR, DOM + '/' + GDIR
PUB = '2026-12-16'

# ---------- images: URLs from the user's list, alt text/captions from the spreadsheet ----------
UP = '/mnt/user-data/uploads/'
urls = [re.sub(r'^\d+\s+', '', l.strip()) for l in open(UP + 'ca28d20e-images.txt', encoding='utf-8').read().split('\n')]
urls = [u for u in urls if u.startswith('http')]
ws = openpyxl.load_workbook(UP + '7b97d8d4-iconsiam_45_images_r2_folders_and_alt_text.xlsx')['45 Image SEO Master']
XL = {r[2]: (r[3], r[4]) for r in ws.iter_rows(min_row=2, values_only=True) if r[2]}
EXTRA = {  # not in the spreadsheet: written from the filenames; verify against the photos
 'bts-gold-line-iconsiam-bangkok.webp': ('BTS Gold Line train and platform serving ICONSIAM, Bangkok', 'BTS Gold Line'),
 'charoen-nakhon-bts-station-iconsiam.webp': ('Charoen Nakhon BTS Gold Line station beside ICONSIAM, Bangkok', 'Charoen Nakhon station'),
 'taxi-stand-iconsiam-bangkok.webp': ('Taxi stand at ICONSIAM, Bangkok', 'Taxi stand'),
 'to-skytrain-gold-line-iconsiam.webp': ('Sign pointing to the Skytrain and Gold Line inside ICONSIAM, Bangkok', 'Sign to the Gold Line'),
 'iconsiam-floor-directory-map.webp': ('Floor directory map inside ICONSIAM, Bangkok', 'Floor directory'),
 'ics-skybridge-sign-iconsiam.webp': ('ICS skybridge direction sign at ICONSIAM, Bangkok', 'ICS skybridge sign'),
 'smoking-area-iconsiam-bangkok.webp': ('Designated smoking area at ICONSIAM, Bangkok', 'Smoking area'),
 'dinner-cruise-boarding-iconsiam-pier.webp': ('Dinner cruise boarding area at ICONSIAM Pier, Bangkok', 'Dinner cruise boarding'),
 'dinner-cruise-counters-iconsiam-pier.webp': ('Dinner cruise ticket counters at ICONSIAM Pier, Bangkok', 'Dinner cruise counters'),
 'chao-phraya-dinner-cruise-iconsiam.webp': ('Dinner cruise boat on the Chao Phraya River at ICONSIAM, Bangkok', 'Dinner cruise boat'),
}
IMG = {}
for u in urls:
    f = u.rsplit('/', 1)[1]; a, c = XL.get(f) or EXTRA[f]
    IMG[f] = dict(src=u, alt=a, cap=c)
def im(f): return IMG[f]
def fig(f):
    d = im(f); return '<figure><img loading="lazy" decoding="async" src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (d['src'], E(d['alt']), E(d['cap']))
def grid(*fs): return '<div class="photo-grid fade-in">%s</div>' % ''.join(fig(f) for f in fs)
HERO = 'iconsiam-fountain-lasers-bangkok.webp'
HERO_FIG = '<figure class="feature fade-in"><img src="%s" alt="%s" width="1600" height="900" fetchpriority="high" decoding="async"><figcaption>The free evening fountain and laser show at River Park.</figcaption></figure>' % (im(HERO)['src'], E(im(HERO)['alt']))

TITLE = 'ICONSIAM Bangkok: BTS Gold Line Route, Costs, Fountain Show'
DESC = 'How to reach ICONSIAM from Siam BTS: 43฿ ($1.25) plus 17฿ Gold Line, free entry, River Park fountain show, floor guide, boat, food prices and tips.'
KEYW = 'iconsiam, iconsiam bangkok, how to get to iconsiam, siam to iconsiam bts, bts gold line charoen nakhon, iconsiam fountain show, river park iconsiam, sook siam, iconsiam shuttle boat, bangkok shopping mall, tuk or walk'
H1 = 'ICONSIAM Bangkok'
H1EM = 'the BTS Gold Line route, River Park and real costs'
LEDE = 'A huge riverside mall you can enjoy without buying anything: free entry, an air-conditioned indoor market, river views and a free fountain show. Here is the cheapest way from Siam BTS, the floors, the food prices and the tips.'
GMAP = 'https://www.google.com/maps/search/?api=1&query=ICONSIAM+Bangkok'

FAQ = [
 ('How do I get from Siam BTS to ICONSIAM?', 'Take the Silom Line from Siam (platform 3) seven stops to Krung Thon Buri, follow the signs at Exit 3 to the Gold Line on the same floor, then ride one stop to Charoen Nakhon, which connects to ICONSIAM by a covered skywalk. The fare is about 43฿ ($1.25) on the Silom Line plus 17฿ ($0.50) on the Gold Line.'),
 ('Is entry to ICONSIAM free?', 'Yes. Walking into the mall, River Park and the fountain show area is free. You only pay for what you buy, for the dinner cruise or for parking.'),
 ('Do BTS day passes work on the Gold Line?', 'No. The Gold Line needs a separate ticket, and BTS One-Day Passes are not valid on it.'),
 ('Is there a boat to ICONSIAM?', 'Yes. From BTS Saphan Taksin (S6) exit 2, walk to Sathorn Pier and join the ICONSIAM shuttle boat queue; boats run roughly every 10 to 15 minutes. Some guides call it free, but the ICONSIAM site lists a fare and the pier has a ticket booth, so carry small cash and check at the pier.'),
 ('When is the ICONSIAM fountain and laser show?', 'The free multimedia fountain show runs in the evening at River Park at set times, and the times change on holidays and event days. Check the ICONSIAM website or the River Park signs on the day, and arrive 15 to 30 minutes early for a good spot.'),
 ('What are the ICONSIAM opening hours?', 'Most guides list the shopping centre as open daily from 10:00 AM to 10:00 PM. Hours of individual shops, restaurants and the pier can differ, so check on the day.'),
 ('How much does a meal at ICONSIAM cost?', 'Plan on about 200฿ to 300฿ ($5.70 to $8.60) for a normal meal. Prices in the mall are a bit higher than outside it.'),
 ('How long should I spend at ICONSIAM?', 'Two to three hours is enough for a walk through, a meal and the river view. Add more time if you are shopping or staying for the fountain show.'),
]
ROWS = [('BTS Siam to Krung Thon Buri', '43฿', 'Silom Line, 7 stops'),
        ('BTS Gold Line to Charoen Nakhon', '17฿', 'Separate ticket, 1 stop'),
        ('Total train fare, one way', '60฿', 'Same again for the return'),
        ('Entry to the mall and River Park', '0฿', 'Free'),
        ('A normal meal inside', '200฿ to 300฿', 'A bit higher than outside the mall'),
        ('Dinner cruise from the ICONSIAM pier', '1,000฿', 'Per person, busy in high season'),
        ('Locker for your bag', 'Priced at the kiosk', 'Self-service lockers, check the price on the touchscreen')]
def table():
    return '<div class="tbl plain fade-in"><table><tr><th>Item</th><th>Cost</th><th>Notes</th></tr>%s</table></div>' % ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % tuple(E(x) for x in r) for r in ROWS)
FLOORS = [('8', 'The Pinnacle'), ('7', 'Convention centre and fitness: ICONSIAM Hall, Fitness First, Suralai Hall, Napalai and Pimarn terraces'),
 ('6', 'Dining, cinema and entertainment: ICON CINECONIC, Tasanakorn Terrace Bar, Alangkarn, Mega HarborLand'), ('5', 'Kids, family, banks and services: Icon Education, ICONVILLE, Kids Avenue'),
 ('4', 'Technology, home and crafts: Siam Takashimaya, ICONCRAFT, Rose Dining'), ('3', 'Sport, technology and specialty: Siam Takashimaya, Wattana Hall'),
 ('2', 'Fashion and lifestyle: Siam Takashimaya, ICONSIAM Park, Apple'), ('1', 'Accessories, fashion and street fashion: ICONLUXE, Siam Takashimaya, ICONACTIVE, OneSiam Global Visitor Lounge'),
 ('M', 'International fashion: ICONLUXE, Siam Takashimaya, Charoennakorn Hall, Thara Hall'), ('UG', 'Food and specialty: SOOK SIAM, Siam Takashimaya'),
 ('G', 'Dining, food and souvenirs: ICONLUXE, SOOK SIAM, Siam Takashimaya, The Veranda, River Park and ICON Fountain, Naraya, Dear Tummy'),
 ('B1', 'Parking and services: ICONLUXE concierge, valet parking, post office and delivery'), ('B2', 'Parking and services: prayer room (Lobby A)')]
def ftable():
    return '<div class="tbl plain fade-in"><table><tr><th>Floor</th><th>What is there</th></tr>%s</table></div>' % ''.join('<tr><td><strong>%s</strong></td><td>%s</td></tr>' % (E(a), E(b)) for a, b in FLOORS)

def main_html():
    A = []; a = A.append
    a('<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../../../../">Home</a></li><li><a href="../../../../trips/">Trips</a></li><li><span aria-current="page">ICONSIAM Bangkok</span></li></ol></nav>')
    a('<header class="hero"><span class="eyebrow fade-in">Bangkok · Riverside mall · Any day of the year</span><h1 class="fade-in">%s<br><em>%s</em></h1><p class="lede fade-in">%s</p>' % (E(H1), E(H1EM), E(LEDE)))
    a('<div class="trip-badges fade-in"><span>✓ Free to enter</span><span>✓ Free fountain show</span><span>✓ Covered all the way by train</span><span>✓ 60฿ each way from Siam</span></div></header>')
    a('<div class="trip-nav-row fade-in"><a href="../../../../trips/">← All trips</a><a href="../../../../gallery/thailand/bangkok/%s/">Photo gallery →</a></div>' % GS)
    a('<div class="trip-meta fade-in"><div>Place<strong>Khlong San, Bangkok</strong></div><div>Entry<strong>Free</strong></div><div>Open<strong>10 AM to 10 PM</strong></div><div>Time needed<strong>2 to 3 hours</strong></div></div>')
    a(HERO_FIG)
    a('<article class="article">')
    a('<div class="info-box fade-in" id="quick-answer"><h3>Quick answer</h3><p class="lead">The cheapest and easiest way to ICONSIAM from Siam is the BTS: Silom Line seven stops to Krung Thon Buri, then the Gold Line one stop to Charoen Nakhon. It costs 43฿ plus 17฿ one way and you are indoors almost the whole way. Entry is free, and you can walk through the whole mall to the river, watch the evening fountain show and look at the Bangkok skyline without buying anything. Plan two to three hours.</p></div>')
    a('<div class="info-box fade-in" id="mall-glance"><h3>ICONSIAM at a glance</h3><ul>'
      '<li><span>What</span> A huge riverside mall with an indoor market, River Park and a free fountain show</li>'
      '<li><span>Where</span> Charoen Nakhon Road, Khlong San, on the west bank of the Chao Phraya</li>'
      '<li><span>Entry</span> Free</li>'
      '<li><span>Hours</span> Listed as 10:00 AM to 10:00 PM daily; check on the day</li>'
      '<li><span>Best route</span> BTS Silom Line to Krung Thon Buri, then Gold Line to Charoen Nakhon</li>'
      '<li><span>Train fare</span> About 60฿ one way from Siam</li>'
      '<li><span>Meal</span> Usually 200฿ to 300฿</li></ul></div>')
    a('<p class="fade-in"><a href="%s" target="_blank" rel="noopener">Open ICONSIAM on Google Maps →</a></p>' % GMAP)
    a('<h2 class="fade-in">Contents</h2><ol class="toc fade-in"><li><a href="#why-iconsiam">1. Why go, even if you do not shop</a></li><li><a href="#getting-there">2. Getting there from Siam</a></li><li><a href="#floors">3. Floor guide</a></li><li><a href="#shopping">4. Shopping and what is fun</a></li><li><a href="#food">5. Food and Sook Siam</a></li><li><a href="#river-park">6. River Park, views and the fountain show</a></li><li><a href="#services">7. Lockers, toilets and services</a></li><li><a href="#budget">8. Budget and tips</a></li><li><a href="#faq">9. FAQ</a></li></ol>')
    a('<h2 id="why-iconsiam" class="fade-in">Why go, even if you do not shop</h2><p class="fade-in">ICONSIAM is the big riverside mall on the Thonburi side of the Chao Phraya. Most of the shops are premium brands and the prices are high, but the products are genuine. If you do not want to buy anything you can still visit: it is free, it is air-conditioned, and it is a good evening out with art, an indoor market, the river and a free fountain and laser show.</p><p class="fade-in">It is also easy to enjoy on a budget. The train costs 60฿ each way from Siam, a normal meal is about 200฿ to 300฿, and the best parts cost nothing.</p>' + grid('iconsiam-bangkok-main-entrance.webp', 'iconsiam-sign-exterior-night.webp'))
    a('<h2 id="getting-there" class="fade-in">Getting there from Siam</h2><h3 class="fade-in">Best: BTS and the Gold Line</h3><p class="fade-in">I recommend the train. It is fast, covered and cheap.</p>'
      '<ol class="fade-in"><li><strong>Silom Line:</strong> board at Siam, platform 3, and ride 7 stops to Krung Thon Buri. The fare from Siam is 43฿.</li>'
      '<li><strong>Transfer to the Gold Line:</strong> follow the signs to Exit 3. The Gold Line is on the same floor and the direction signs are clear. It needs a separate ticket, and BTS One-Day Passes are not valid on it.</li>'
      '<li><strong>Charoen Nakhon:</strong> ride 1 stop. Fare 17฿. The station connects to ICONSIAM by a covered skywalk.</li></ol>'
      '<p class="fade-in">Total: <strong>60฿</strong> one way. The train brings you in at the back of the mall, not the riverfront, which I think is the best way: the whole mall is covered, and you walk through it to the river afterwards.</p>' + grid('to-skytrain-gold-line-iconsiam.webp', 'bts-gold-line-iconsiam-bangkok.webp', 'charoen-nakhon-bts-station-iconsiam.webp') +
      '<h3 class="fade-in">By river: BTS and the shuttle boat</h3><p class="fade-in">Take the BTS to Saphan Taksin (S6), leave by exit 2, walk to Sathorn Pier (Central Pier) and look for the ICONSIAM shuttle boat queue. Boats run about every 10 to 15 minutes and the ride is scenic, so many visitors like it for the views. Times given on other guides: Sathorn to ICONSIAM 10:00 to 23:00 and ICONSIAM to Sathorn 10:00 to 23:30. Guides disagree on whether it is free, and the ICONSIAM pier has a ticket booth for the Supatra shuttle boat, so carry small cash and check the fare at the pier. The cons are the wait and the crowds at busy times.</p>' + grid('iconsiam-pier-boat-ticket-booth.webp') +
      '<h3 class="fade-in">Taxi, and going home</h3><p class="fade-in">For the way back I also recommend the BTS and Gold Line. If you prefer a taxi, walk from the riverfront along the left-side path to the taxi area and road. It is usually heavy traffic and there is a queue, so expect a wait.</p>' + grid('taxi-stand-iconsiam-bangkok.webp'))
    a('<h2 id="floors" class="fade-in">Floor guide</h2><p class="fade-in">The mall has a directory at the entrances. This is the floor list, from the top down. Shop names change, so confirm a specific store on the directory.</p>' + ftable() + grid('iconsiam-floor-directory-map.webp'))
    a('<h2 id="shopping" class="fade-in">Shopping and what is fun</h2><p class="fade-in">There are many shopping areas: clothes, shoes, cosmetics, toys, electronics and premium brands. Prices are premium and high, but you are buying genuine products. You can also just walk and look.</p>'
      '<ul class="fade-in"><li><strong>Fashion and luxury:</strong> Charoennakorn Hall and Thara Hall on the M floor, and ICONLUXE.</li><li><strong>Electronics:</strong> Apple on the 2nd floor and technology on floors 3 and 4.</li><li><strong>Toys and collectibles:</strong> POP MART, Toys R Us and the HAUS NOWHERE concept store.</li><li><strong>Gaming:</strong> esports events and watch parties run in the gaming area on the 6th floor.</li><li><strong>Kids:</strong> Mega HarborLand and the kids train for a fun time with children.</li></ul>' +
      grid('thara-hall-iconsiam-bangkok.webp', 'luxury-fashion-atrium-iconsiam-bangkok.webp', 'apple-store-iconsiam-bangkok.webp') + grid('pop-mart-store-iconsiam-bangkok.webp', 'toys-r-us-store-iconsiam-bangkok.webp', 'haus-nowhere-iconsiam-bangkok.webp') + grid('mega-harborland-iconsiam-bangkok.webp', 'kids-train-ride-iconsiam-bangkok.webp'))
    a('<h2 id="food" class="fade-in">Food and Sook Siam</h2><p class="fade-in">There are many food courts and shops. I did not try to list dishes or prices for each one, since it depends what you want. Normally meals start around 200฿ to 300฿, a bit higher than outside the mall.</p>'
      '<p class="fade-in"><strong>Sook Siam</strong> is on the UG floor: a fully indoor, air-conditioned traditional-style market with local Thai food stalls. It is the best place to eat for the price. The 6th floor has the main restaurant zone, with bakeries, cafes and the Alangkarn indoor waterfall.</p>' + grid('iconsiam-6th-floor-restaurants.webp', 'iconsiam-dining-zone-patisserie.webp', 'indoor-waterfall-iconsiam-bangkok.webp'))
    a('<h2 id="river-park" class="fade-in">River Park, views and the fountain show</h2><p class="fade-in">Go to the top and you can see the Chao Phraya River and the Bangkok night skyline. The riverside end is super nice, but at night it is fully crowded, and it is busier still during seasonal events with lights and decorations. At Christmas the River Park has a giant tree and light tunnel.</p>'
      '<p class="fade-in">The water fountain and laser show runs at set times in the evening. It is free and it is worth seeing. Be careful with your camera lens: the laser beams are strong and the water splashes. Allow 2 to 3 hours in total, depending on how much you shop.</p>' + grid('iconsiam-fountain-show-bangkok.webp', 'iconsiam-water-show-river-park.webp', 'iconsiam-multimedia-fountain-night.webp') + grid('chao-phraya-night-view-iconsiam.webp', 'bangkok-skyline-night-iconsiam.webp') +
      '<h3 class="fade-in">Dinner cruise</h3><p class="fade-in">A dinner cruise leaves from the ICONSIAM pier and costs about 1,000฿ per person. You can walk into the pier area and look at the counters. In high season the pier is a huge crowd, and the slots I saw ran from about 4:30 PM to 8 PM.</p>' + grid('dinner-cruise-counters-iconsiam-pier.webp', 'dinner-cruise-boarding-iconsiam-pier.webp', 'chao-phraya-dinner-cruise-iconsiam.webp'))
    a('<h2 id="services" class="fade-in">Lockers, toilets and services</h2><ul class="fade-in"><li><strong>Luggage lockers:</strong> self-service lockers with a touchscreen kiosk.</li><li><strong>Toilets, lifts and ATM:</strong> the sign for ICON Dining Rooms at Lobby C lists restrooms, an accessible restroom, a lift and an ATM.</li><li><strong>Prayer room:</strong> B2, Lobby A.</li><li><strong>Smoking area:</strong> there is a designated area.</li><li><strong>Other services:</strong> post office and delivery on B1, and the OneSiam Global Visitor Lounge on floor 1.</li></ul>' + grid('luggage-lockers-iconsiam-bangkok.webp', 'ics-skybridge-sign-iconsiam.webp'))
    a('<h2 id="budget" class="fade-in">Budget and tips</h2><p class="fade-in">Prices in baht, from Siam BTS, per person.</p>' + table() +
      '<h3 class="fade-in">Tips</h3><ul class="fade-in"><li>Take the Gold Line out and back. It is the cheapest and you stay indoors.</li><li>Buy a separate Gold Line ticket. BTS One-Day Passes do not work on it.</li><li>Go in the late afternoon, eat, then watch the fountain show at dusk.</li><li>Protect your camera lens from the lasers and the water spray.</li><li>Evenings, weekends and festival seasons are crowded. Weekdays are calmer.</li><li>You do not have to buy anything. Just visit.</li></ul>')
    a('<h2 id="faq" class="fade-in">ICONSIAM: questions</h2><div class="faq fade-in">%s</div>' % ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(q), E(an)) for i, (q, an) in enumerate(FAQ)))
    a('<h3 class="fade-in">About the photos</h3><p class="fade-in">Photos were taken inside and outside the mall. If you appear in a photo and would like it removed, email <a href="mailto:hello@tukorwalk.com">hello@tukorwalk.com</a> and it will be taken down promptly.</p>')
    a('<a class="next-place fade-in" href="../../../../gallery/thailand/bangkok/%s/"><span class="next-place-inner"><span class="next-place-thumb"><img src="%s" alt="%s" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Photo gallery · %d photos</span><span class="next-place-title">ICONSIAM gallery</span><span class="next-place-desc">The river park, fountain show, halls, shops and the way there.</span><span class="next-place-arrow">Open the gallery →</span></span></span></a>' % (GS, im(HERO)['src'], E(im(HERO)['alt']), len(IMG)))
    a('</article>')
    return ''.join(A)

GAL = [('g-exterior', 'Outside and architecture', ['iconsiam-bangkok-main-entrance.webp', 'iconsiam-sign-exterior-night.webp', 'iconsiam-roof-architecture-night.webp', 'siam-takashimaya-entrance-iconsiam.webp']),
 ('g-river', 'River Park and the fountain show', ['iconsiam-fountain-lasers-bangkok.webp', 'iconsiam-fountain-show-bangkok.webp', 'iconsiam-water-show-river-park.webp', 'iconsiam-multimedia-fountain-night.webp', 'iconsiam-river-park-night-plaza.webp']),
 ('g-views', 'River and skyline views', ['chao-phraya-night-view-iconsiam.webp', 'bangkok-skyline-night-iconsiam.webp']),
 ('g-halls', 'Halls, atriums and waterfalls', ['charoennakorn-hall-iconsiam-bangkok.webp', 'thara-hall-iconsiam-bangkok.webp', 'thara-hall-atrium-iconsiam.webp', 'iconsiam-shopping-galleria-bangkok.webp', 'indoor-waterfall-iconsiam-bangkok.webp', 'alangkarn-waterfall-iconsiam-bangkok.webp']),
 ('g-art', 'Art and installations', ['gold-ceiling-sculpture-iconsiam.webp', 'red-hanging-sculpture-iconsiam.webp', 'thai-art-installation-iconsiam.webp', 'peru-art-sculpture-iconsiam-bangkok.webp']),
 ('g-shops', 'Shops', ['luxury-fashion-atrium-iconsiam-bangkok.webp', 'luxury-cosmetics-hall-iconsiam-bangkok.webp', 'fashion-stores-iconsiam-bangkok.webp', 'apple-store-iconsiam-bangkok.webp', 'pop-mart-store-iconsiam-bangkok.webp', 'pop-mart-interior-iconsiam-bangkok.webp', 'toys-r-us-store-iconsiam-bangkok.webp', 'haus-nowhere-iconsiam-bangkok.webp', 'thai-perfume-kiosk-iconsiam-bangkok.webp']),
 ('g-fun', 'Family, gaming and events', ['mega-harborland-iconsiam-bangkok.webp', 'kids-train-ride-iconsiam-bangkok.webp', 'esports-watch-party-iconsiam.webp', 'mobile-legends-cosplay-iconsiam.webp', 'true-icon-hall-cosplay-iconsiam.webp', 'iconsiam-river-park-night-performer.webp']),
 ('g-food', 'Food and dining', ['iconsiam-6th-floor-restaurants.webp', 'iconsiam-dining-zone-patisserie.webp']),
 ('g-lights', 'Christmas and light displays', ['iconsiam-bangkok-illumination-night.webp', 'iconsiam-christmas-light-tunnel.webp', 'iconsiam-christmas-tree-bangkok.webp', 'iconsiam-river-park-christmas-tree.webp', 'iconsiam-thai-light-sculptures.webp']),
 ('g-transport', 'Getting there: train, boat and taxi', ['to-skytrain-gold-line-iconsiam.webp', 'bts-gold-line-iconsiam-bangkok.webp', 'charoen-nakhon-bts-station-iconsiam.webp', 'iconsiam-pier-boat-ticket-booth.webp', 'taxi-stand-iconsiam-bangkok.webp']),
 ('g-cruise', 'Dinner cruise', ['dinner-cruise-counters-iconsiam-pier.webp', 'dinner-cruise-boarding-iconsiam-pier.webp', 'chao-phraya-dinner-cruise-iconsiam.webp']),
 ('g-services', 'Visitor services', ['iconsiam-floor-directory-map.webp', 'ics-skybridge-sign-iconsiam.webp', 'luggage-lockers-iconsiam-bangkok.webp', 'smoking-area-iconsiam-bangkok.webp'])]
assert sorted(f for _, _, fs in GAL for f in fs) == sorted(IMG), set(IMG) ^ {f for _, _, fs in GAL for f in fs}
N = len(IMG)
GFAQ = [('What is in the ICONSIAM gallery?', '%d original photos of ICONSIAM in Bangkok: the exterior, River Park fountain and laser show, halls and waterfalls, art, shops, food, Christmas lights, and the train, boat and pier you use to get there.' % N),
        ('Can I use these photos?', 'You can share the gallery link freely, including its preview image. For any other use, read the photo and image rights page first.'),
        ('I appear in a photo. Can it be removed?', 'Yes. Photos were taken in and around a public mall; email hello@tukorwalk.com and the photo will be removed promptly.'),
        ('Where are the route, costs and floor guide?', 'The ICONSIAM guide covers the BTS Gold Line route from Siam, fares, the floor list, food prices, the fountain show and tips.')]

def sidebar(kind):
    if kind == 'trip':
        items = [('why-iconsiam', 'Why go'), ('getting-there', 'Getting there'), ('floors', 'Floor guide'), ('shopping', 'Shopping and fun'), ('food', 'Food and Sook Siam'), ('river-park', 'River Park and fountain'), ('services', 'Lockers and services'), ('budget', 'Budget and tips'), ('faq', 'FAQ')]
        li = ''.join('<li><a href="#%s"><span class="num">%d</span><span class="label"><strong>%s</strong><small>On this page</small></span></a></li>' % (a, i, b) for i, (a, b) in enumerate(items, 1))
        return ('<aside class="sidebar fade-in" aria-label="Trip info"><div class="sidebar-card"><div class="sidebar-head"><span class="kicker">mall guide</span><h3>ICONSIAM Bangkok</h3><div class="meta">Free entry · 60฿ by train</div></div><ul class="sidebar-list"><li class="overview current" aria-current="page"><a href="#quick-answer"><span class="num" aria-hidden="true">★</span><span class="label"><strong>Quick answer</strong><small>You are here</small></span></a></li>%s</ul>'
                '<div class="sidebar-foot"><a class="sidebar-next" href="../../../../gallery/thailand/bangkok/%s/">See all %d photos →</a><div class="sidebar-tabs"><a href="../../../../countries/?country=thailand">More in Thailand</a><a href="../../../../trips/">All trips</a></div></div></div></aside>') % (li, GS, N)
    li = ''.join('<li><a href="#%s"><span class="num">%d</span><span class="label"><strong>%s</strong><small>%d photos</small></span></a></li>' % (s, i, n, len(fs)) for i, (s, n, fs) in enumerate(GAL, 1))
    return ('<aside class="sidebar fade-in" aria-label="Gallery info"><div class="sidebar-card"><div class="sidebar-head"><span class="kicker">photo gallery</span><h3>ICONSIAM Bangkok</h3><div class="meta">%d sections · %d photos · Bangkok</div></div><ul class="sidebar-list"><li class="overview current" aria-current="page"><a href="#main"><span class="num" aria-hidden="true">★</span><span class="label"><strong>All photos</strong><small>You are here</small></span></a></li>%s</ul>'
            '<div class="sidebar-foot"><a class="sidebar-next" href="../../../../trips/thailand/bangkok/%s/">Read the ICONSIAM guide →</a><div class="sidebar-tabs"><a href="../../../../gallery/">All galleries</a><a href="../../../../trips/">All trips</a></div></div></div></aside>') % (len(GAL), N, li, TS)

def ld_trip():
    imgs = [im(f)['src'] for f in (HERO, 'iconsiam-bangkok-main-entrance.webp', 'chao-phraya-night-view-iconsiam.webp', 'bts-gold-line-iconsiam-bangkok.webp')]
    return {"@context": "https://schema.org", "@graph": [
      {"@type": "Organization", "@id": DOM + "/#org", "name": "Tuk Or Walk", "url": DOM + "/", "email": SITE['email'], "sameAs": [SITE['mapsProfile']]},
      {"@type": "WebSite", "@id": DOM + "/#website", "url": DOM + "/", "name": "Tuk Or Walk", "publisher": {"@id": DOM + "/#org"}, "inLanguage": "en"},
      {"@type": "Article", "headline": "ICONSIAM Bangkok: BTS Gold Line Route from Siam, Costs, Fountain Show and Tips", "description": DESC, "image": imgs, "thumbnailUrl": imgs[0], "datePublished": PUB, "dateModified": PUB,
       "author": {"@type": "Organization", "name": "Tuk Or Walk", "url": DOM + "/"}, "publisher": {"@id": DOM + "/#org"}, "mainEntityOfPage": TURL, "inLanguage": "en",
       "about": {"@type": "ShoppingCenter", "name": "ICONSIAM", "isAccessibleForFree": True, "openingHours": "Mo-Su 10:00-22:00", "address": {"@type": "PostalAddress", "streetAddress": "299 Charoen Nakhon Road, Khlong Ton Sai, Khlong San", "addressLocality": "Bangkok", "postalCode": "10600", "addressCountry": "TH"}, "image": imgs[0]}},
      {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Trips", "item": DOM + "/trips/"}, {"@type": "ListItem", "position": 3, "name": "ICONSIAM Bangkok"}]},
      {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": an}} for q, an in FAQ]}]}

def make_trip():
    t = rd(M.VT)
    head, body = head_swap(t, TITLE, DESC, KEYW, M.OLD_T, TURL, M.OLD_IMG, im(HERO)['src'], im(HERO)['alt'], ld_trip())
    a = body.index('<div class="layout">'); b = body.index('<div class="bottom-nav-strip')
    pre, post = body[:a], body[b:]
    post = re.sub(r'<div class="bottom-nav-strip.*?</div>', '<div class="bottom-nav-strip fade-in"><a href="../../../../trips/">← All trips</a><a class="next-link" href="../../../../gallery/thailand/bangkok/%s/">Photo gallery →</a></div>' % GS, post, count=1, flags=re.S)
    post = re.sub(r'<script>\s*\(function\(\)\{try\{\s*var f=new Intl.*?</script>\s*', '', post, flags=re.S)
    page = head + pre + '<div class="layout">\n<main id="main">\n' + main_html() + '\n</main>\n' + sidebar('trip') + '\n</div>\n' + post
    assert 'Wat Arun' not in re.sub(r'<script.*?</script>', '', page, flags=re.S), 'leftover Vijit text'
    wr(TDIR + 'index.html', page)

def make_gallery():
    g = rd(M.VG)
    GT = 'ICONSIAM Bangkok Photos: River Park, Fountain Show, Shops'
    GD = '%d original photos of ICONSIAM in Bangkok: River Park fountain and laser show, halls, art, shops, food, Christmas lights and the BTS Gold Line route. Free to view.' % N
    ld = {"@context": "https://schema.org", "@graph": [
      {"@type": "Organization", "@id": DOM + "/#org", "name": "Tuk Or Walk", "url": DOM + "/", "email": SITE['email'], "sameAs": [SITE['mapsProfile']]},
      {"@type": "WebSite", "@id": DOM + "/#website", "url": DOM + "/", "name": "Tuk Or Walk", "publisher": {"@id": DOM + "/#org"}, "inLanguage": "en"},
      {"@type": ["ImageGallery", "CollectionPage"], "@id": GURL + "#page", "url": GURL, "name": "ICONSIAM Bangkok photo gallery", "description": GD, "inLanguage": "en", "datePublished": PUB, "dateModified": PUB, "isPartOf": {"@id": DOM + "/#website"}, "publisher": {"@id": DOM + "/#org"},
       "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": im(HERO)['src'], "caption": im(HERO)['alt']},
       "image": [{"@type": "ImageObject", "contentUrl": d['src'], "caption": d['alt'], "creator": {"@type": "Organization", "name": "Tuk Or Walk"}, "creditText": "Tuk Or Walk", "copyrightNotice": "© 2026 Tuk Or Walk", "acquireLicensePage": DOM + "/image-rights"} for d in IMG.values()]},
      {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Gallery", "item": DOM + "/gallery/"}, {"@type": "ListItem", "position": 3, "name": "ICONSIAM Bangkok Photo Gallery"}]},
      {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": an}} for q, an in GFAQ]}]}
    head, body = head_swap(g, GT, GD, 'iconsiam photos, iconsiam bangkok photos, iconsiam fountain show photos, river park iconsiam, bangkok mall photos, tuk or walk', M.OLD_G, GURL, M.OLD_GIMG, im(HERO)['src'], im(HERO)['alt'], ld)
    head = head.replace(M.OLD_T, TURL)
    a = body.index('<div class="layout">'); b = body.index('<div class="bottom-nav-strip')
    pre, post = body[:a], body[b:]
    post = re.sub(r'<div class="bottom-nav-strip.*?</div>', '<div class="bottom-nav-strip fade-in"><a href="../../../../gallery/">← All galleries</a><a class="next-link" href="../../../../trips/thailand/bangkok/%s/">ICONSIAM guide →</a></div>' % TS, post, count=1, flags=re.S)
    m = []; A = m.append
    A('<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../../../../">Home</a></li><li><a href="../../../../gallery/">Gallery</a></li><li><span aria-current="page">ICONSIAM Bangkok Photo Gallery</span></li></ol></nav>')
    A('<header class="hero"><span class="eyebrow fade-in">Gallery · Bangkok</span><h1 class="fade-in">ICONSIAM Bangkok Photos<br><em>River Park, fountain show, halls and shops</em></h1><p class="lede fade-in">The riverside mall in photos: the free fountain and laser show, golden halls and waterfalls, art, shops, Christmas lights and the way there. Going yourself? See the <a href="../../../../trips/thailand/bangkok/%s/">ICONSIAM guide with the BTS Gold Line route and costs</a>.</p><div class="trip-badges fade-in"><span>✓ Shot in person</span><span>✓ No stock, no filters</span><span>✓ %d photos</span></div></header>' % (TS, N))
    A('<div class="trip-nav-row fade-in"><a href="../../../../gallery/">← All galleries</a><a href="../../../../trips/thailand/bangkok/%s/">ICONSIAM guide →</a></div>' % TS)
    A('<div class="trip-meta fade-in"><div>Photos<strong>%d</strong></div><div>Sections<strong>%d</strong></div><div>Place<strong>Khlong San</strong></div><div>Entry<strong>Free</strong></div></div>' % (N, len(GAL)))
    A(HERO_FIG)
    A('<p class="intro-p fade-in">This is the photo gallery for ICONSIAM in Bangkok. Tap any photo to open it full size. For the route from Siam, fares, floor list and tips, read the <a href="../../../../trips/thailand/bangkok/%s/">full ICONSIAM guide</a>.</p>' % TS)
    for sid, name, fs in GAL:
        A('<section class="gsec" id="%s"><h2 class="fade-in">%s</h2><p class="sec-count fade-in">%d photos</p><div class="place-grid">%s</div></section>' % (sid, E(name), len(fs), ''.join('<a href="%s" data-lightbox="%s"><img src="%s" alt="%s" loading="lazy" decoding="async"></a>' % (im(f)['src'], sid, im(f)['src'], E(im(f)['alt'])) for f in fs)))
    A('<h2 class="fade-in" style="margin-top:2.6rem">Photo questions</h2><div class="faq fade-in">%s</div>' % ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(q), E(an)) for i, (q, an) in enumerate(GFAQ)))
    A('<a class="next-place fade-in" href="../../../../trips/thailand/bangkok/%s/"><span class="next-place-inner"><span class="next-place-thumb"><img src="%s" alt="%s" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Trip guide</span><span class="next-place-title">ICONSIAM Bangkok guide</span><span class="next-place-desc">BTS Gold Line route, costs, floors and the fountain show.</span><span class="next-place-arrow">Read the guide →</span></span></span></a>' % (TS, im('iconsiam-bangkok-main-entrance.webp')['src'], E(im('iconsiam-bangkok-main-entrance.webp')['alt'])))
    page = head + pre + '<div class="layout">\n<main id="main">\n' + ''.join(m) + '\n</main>\n' + sidebar('gal') + '\n</div>\n' + post
    assert 'Wat Arun' not in re.sub(r'<script.*?</script>', '', page, flags=re.S), 'leftover Vijit text'
    wr(GDIR + 'index.html', page)

def update_data():
    t = json.load(open('data/trips.json', encoding='utf-8')); t = [x for x in t if x['id'] != TS]
    for x in t:
        if x['id'] == 'vijit-chao-phraya-2026':
            x.pop('homeOrder', None)
            x.update(desc='A Bangkok riverside festival guide: the 800-drone Wat Arun drone show, fireworks near Memorial Bridge and the MRT route. The 2026 festival ended on 13 December; kept here as a record.',
                     stats=["<strong>Free</strong> entry", "<strong>800</strong> drones", "<strong>Ended 13 Dec</strong>"], home=["Festival ended", "Free show", "Bangkok"], homeTitle='Vijit Chao Phraya 2026: the Wat Arun drone show (ended)')
    t.append(dict(id=TS, status='live', country='thailand', countryName='Thailand', flag='🇹🇭', city='bangkok', cityLabel='Bangkok', date=PUB, url=TDIR,
        label='ICONSIAM Bangkok', homeTitle='ICONSIAM Bangkok: the cheap train route, free fountain show and real costs',
        desc='A free riverside mall visit: BTS Silom and Gold Line from Siam for 60฿ one way, River Park fountain show, indoor market, floor guide and food prices.',
        image=im(HERO)['src'], alt=im(HERO)['alt'], stats=["<strong>Free</strong> entry", "<strong>60฿</strong> by train", "<strong>2–3 hrs</strong>"], home=["Free entry", "BTS Gold Line", "Bangkok"], gallery=GDIR, homeOrder=1))
    json.dump(t, open('data/trips.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    g = json.load(open('data/galleries.json', encoding='utf-8')); g = [x for x in g if x['id'] != GS]
    g.append(dict(id=GS, status='live', country='thailand', flag='🇹🇭', city='bangkok', cityLabel='Bangkok', date=PUB, url=GDIR, label='ICONSIAM Bangkok photos', places=len(GAL), photos=N,
        desc='ICONSIAM in photos: the free River Park fountain and laser show, golden halls and waterfalls, art, shops, Christmas lights and the way there. %d original photos.' % N,
        image=im(HERO)['src'], alt=im(HERO)['alt'], stats=["<strong>%d</strong> photos" % N, "<strong>Free</strong> to visit", "<strong>Bangkok</strong>"], trip=TDIR))
    json.dump(g, open('data/galleries.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    X = json.load(open('data/seo.json', encoding='utf-8'))
    X[TDIR + 'index.html'] = {'title': TITLE, 'description': DESC}
    X[GDIR + 'index.html'] = {'title': 'ICONSIAM Bangkok Photos: River Park, Fountain Show, Shops', 'description': '%d original photos of ICONSIAM in Bangkok: River Park fountain and laser show, halls, art, shops, food, Christmas lights and the BTS Gold Line route. Free to view.' % N}
    json.dump(X, open('data/seo.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    make_trip(); make_gallery(); update_data(); print('ICONSIAM trip + gallery written;', N, 'photos')
