#!/usr/bin/env python3
"""One-time scaffolder: writes the Ayutthaya day-trip page (2 tabs) and the Ayutthaya historical-park gallery.

Uses the Sathon trip page and the Sathon gallery page as the layout template (head CSS, nav, footer, scripts).
After running this, add the JSON entries (see bottom of this file) and run:  python3 tools/build.py

Edit the content in the DATA section below, then run this file again to regenerate both pages.
"""
import re, os, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DOM = 'https://tukorwalk.com'
R2 = 'https://pub-073bb9ec0405497288c023970f27deee.r2.dev/thailand/ayutthaya/'
E = lambda s: html.escape(s, quote=True)
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)

TRIP_SLUG = 'ayutthaya-day-trip-from-bangkok'
GAL_SLUG = 'ayutthaya-historical-park'
TRIP_DIR = 'trips/thailand/ayutthaya/%s/' % TRIP_SLUG
GAL_DIR = 'gallery/thailand/ayutthaya/%s/' % GAL_SLUG
TRIP_URL = DOM + '/' + TRIP_DIR
GAL_URL = DOM + '/' + GAL_DIR
UPDATED = '2026-12-04'
UP = '../../../../'            # both pages are 4 folders deep
GAL_REL = UP + GAL_DIR
TRIP_REL = UP + TRIP_DIR

# ======================================================================= DATA: historical places
HP = 'historical-places/'
PLACES = [
 dict(slug='wihan-phra-mongkhon-bophit', name='Wihan Phra Mongkhon Bophit', zone='Central cluster', kind='Historic hall', entry='Free',
  q='Wihan Phra Mongkhon Bophit Ayutthaya',
  lead='The route starts here. Entrance is free, and the main historical park ticket booth sits right next to it.',
  body=['A pink GSB ATM and a water cooler stand right outside. There are no ATMs inside the ruin grounds, so this is the place to get cash and fill a bottle before the day starts.',
        'Buy the ticket first, then photograph the display map, the attractions list and the admission fee chart at the booth.'],
  notes=[('Entry', 'Free'), ('Ticket booth', 'Right next to the hall'), ('Facilities', 'Pink GSB ATM and a water cooler outside'), ('Time', 'Short stop')],
  photos=[('wihan-phra-mongkhon-bophit/wat-phra-si-sanphet-ayutthaya-temple.webp', 'Wat Phra Si Sanphet temple beside Wihan Phra Mongkhon Bophit, Ayutthaya, Thailand'),
          ('wihan-phra-mongkhon-bophit/ayutthaya-temple-pathway-view.webp', 'Temple pathway view in Ayutthaya Historical Park, Thailand'),
          ('wihan-phra-mongkhon-bophit/bronze-buddha-head-ayutthaya-museum.webp', 'Bronze Buddha head in the Ayutthaya museum, Thailand'),
          ('wihan-phra-mongkhon-bophit/temple-bells-wat-phra-si-sanphet-ayutthaya.webp', 'Bronze temple bells hanging inside a pavilion at Wihan Phra Mongkhon Bophit with Wat Phra Si Sanphet in the background')]),
 dict(slug='wat-phra-si-sanphet', name='Wat Phra Si Sanphet', zone='Central cluster', kind='Royal temple ruins', entry='80฿ or combo',
  q='Wat Phra Si Sanphet Ayutthaya',
  lead='Walk straight in from the ticket booth to the iconic row of three bell-shaped royal stupas and the surrounding brick ruins.',
  body=['A free umbrella rack stands at the entrance, so you can stay shaded while walking around. Return the umbrella on the way out.'],
  notes=[('Entry', '80฿, or covered by the 300฿ combo pass'), ('Facilities', 'Free umbrella rack at the entrance'), ('Sights', 'Three bell-shaped royal stupas, brick ruins'), ('From the booth', 'Straight in on foot')],
  photos=[('wat-phra-si-sanphet/wat-phra-si-sanphet-two-stupas-ayutthaya.webp', 'Two bell-shaped stupas at Wat Phra Si Sanphet, Ayutthaya, Thailand'),
          ('wat-phra-si-sanphet/three-stupas-ayutthaya-ruins.webp', 'Three stupas in the ruins of Wat Phra Si Sanphet, Ayutthaya'),
          ('wat-phra-si-sanphet/wat-phra-si-sanphet-brick-stupas-ayutthaya.webp', 'Brick stupas at Wat Phra Si Sanphet, Ayutthaya'),
          ('wat-phra-si-sanphet/ayutthaya-sunlit-stupa-ruins.webp', 'Sunlit stupa ruins at Wat Phra Si Sanphet, Ayutthaya'),
          ('wat-phra-si-sanphet/ancient-stupa-ayutthaya-ruins.webp', 'Ancient stupa in the Ayutthaya ruins at Wat Phra Si Sanphet')]),
 dict(slug='wat-phra-ram', name='Wat Phra Ram', zone='Central cluster', kind='Temple ruins', entry='80฿ or combo',
  q='Wat Phra Ram Ayutthaya',
  lead='A short walk from Wat Phra Si Sanphet. Staff stamp your combo pass at the gate.',
  body=['The towering main stupa (prang) and the surrounding grounds are a great spot for photos, including a row of three weathered brick chedis on the grass. The same grounds host the free evening Light and Sound show in some seasons.'],
  notes=[('Entry', '80฿, or covered by the 300฿ combo pass'), ('Combo pass', 'Stamped at the gate'), ('Sights', 'Towering main prang, brick chedis, grounds'), ('From the previous stop', 'Short walk')],
  photos=[('wat-phra-ram/wat-phra-ram-prang-ayutthaya.webp', 'Main prang of Wat Phra Ram, Ayutthaya, Thailand'),
          ('wat-phra-ram/wat-phra-ram-brick-chedis-ayutthaya.webp', 'Row of three weathered ancient brick chedis on green grass at Wat Phra Ram in Ayutthaya'),
          ('wat-phra-ram/wat-phra-ram-ruins-sunlight-ayutthaya.webp', 'Wat Phra Ram ruins in sunlight, Ayutthaya'),
          ('wat-phra-ram/elephant-ride-wat-phra-ram-ayutthaya.webp', 'Elephant ride at Wat Phra Ram, Ayutthaya')]),
 dict(slug='wat-thammikarat', name='Wat Thammikarat', zone='Central cluster', kind='Active temple', entry='Small fee may apply',
  q='Wat Thammikarat Ayutthaya',
  lead='Continue walking from Wat Phra Ram past Wat Thammikarat. It does not need a long stay, so it is an easy, pleasant stop along the walking route.',
  body=['Wat Thammikarat is an active temple. Active temples in Ayutthaya can charge foreigners a small admission fee that is not part of the combo pass, so keep some small notes ready.'],
  notes=[('Entry', 'A small fee may apply to foreigners; not on the combo pass list'), ('Time', 'Short stop'), ('Sights', 'Standing Buddha under a golden umbrella, temple interior and altar'), ('Next', 'Bueng Phra Ram Park')],
  photos=[('wat-thammikarat/standing-buddha-golden-umbrella-ayutthaya.webp', 'Standing Buddha under a golden umbrella at Wat Thammikarat, Ayutthaya'),
          ('wat-thammikarat/thai-temple-interior-altar-ayutthaya.webp', 'Thai temple interior and altar at Wat Thammikarat, Ayutthaya')]),
 dict(slug='bueng-phra-ram-park', name='Bueng Phra Ram Park', zone='Central cluster', kind='Park', entry='Fee not recorded',
  q='Bueng Phra Ram Park Ayutthaya',
  lead='Keep walking through Bueng Phra Ram Park. Like Wat Thammikarat, it does not need a long stay.',
  body=['The park is a calm break between the temples and a pleasant stretch of the walking loop.'],
  notes=[('Entry', 'Fee not recorded'), ('Time', 'Short stop'), ('Sights', 'Bridge and pavilion'), ('Next', 'Wat Mahathat')],
  photos=[('bueng-phra-ram-park/bueng-phra-ram-park-bridge-pavilion-ayutthaya-thailand.webp', 'Bridge and pavilion at Bueng Phra Ram Park, Ayutthaya, Thailand')]),
 dict(slug='wat-mahathat', name='Wat Mahathat', zone='Central cluster', kind='Temple ruins, main highlight', entry='80฿ or combo',
  q='Wat Mahathat Ayutthaya',
  lead='Wat Mahathat is the most famous landmark in Ayutthaya, known worldwide for the Buddha head entwined in tree roots.',
  body=['The combo pass is checked at the entrance. Many tour groups gather here, so plan to spend a bit of time waiting for your turn to get a clear photo.',
        'Signs right next to the Buddha head ask visitors not to take photos with their backs turned to it. When you pose, sit or crouch so your head is lower than the Buddha\'s head, and always be respectful of Thai Buddhist culture.',
        'Along the main loop near Wat Mahathat there are clean public washrooms, a coffee and bakery shop for breakfast or cold drinks, and souvenir stalls selling local crafts and brass elephant wind chimes.'],
  notes=[('Entry', '80฿, or covered by the 300฿ combo pass'), ('Combo pass', 'Checked at the entrance'), ('Crowds', 'Tour groups; expect a short wait for the Buddha head photo'), ('Facilities', 'Washrooms, coffee and bakery shop, souvenir stalls')],
  photos=[('wat-mahathat/buddha-head-tree-roots-wat-mahathat-ayutthaya.webp', 'Buddha head entwined in tree roots at Wat Mahathat, Ayutthaya, Thailand'),
          ('wat-mahathat/wat-mahathat-ruined-stupas-ayutthaya.webp', 'Ruined stupas at Wat Mahathat, Ayutthaya'),
          ('wat-mahathat/buddha-head-wat-mahathat-ayutthaya.webp', 'Buddha head at Wat Mahathat, Ayutthaya'),
          ('wat-mahathat/closeup-buddha-head-ayutthaya-ruins.webp', 'Close-up of the Buddha head in the Ayutthaya ruins at Wat Mahathat'),
          ('wat-mahathat/seated-buddha-wat-mahathat-ayutthaya.webp', 'Seated Buddha at Wat Mahathat, Ayutthaya'),
          ('wat-mahathat/seated-buddha-ruins-ayutthaya.webp', 'Seated Buddha among the ruins at Wat Mahathat, Ayutthaya')]),
 dict(slug='wat-ratchaburana', name='Wat Ratchaburana', zone='Central cluster', kind='Temple ruins', entry='80฿ or combo',
  q='Wat Ratchaburana Ayutthaya',
  lead='Wat Ratchaburana sits directly across the street from Wat Mahathat and wraps up the walkable central cluster.',
  body=['It is a very popular spot for photography, and you can climb inside the main stupa to look out over an elevated view of the surrounding ruins.'],
  notes=[('Entry', '80฿, or covered by the 300฿ combo pass'), ('Location', 'Directly across the street from Wat Mahathat'), ('Highlight', 'Climb inside the main stupa for a view over the ruins'), ('Ends', 'The walkable central cluster (stops 1 to 7)')],
  photos=[('wat-ratchaburana/wat-ratchaburana-central-prang-ayutthaya.webp', 'Central prang of Wat Ratchaburana, Ayutthaya, Thailand'),
          ('wat-ratchaburana/wat-ratchaburana-facade-ayutthaya.webp', 'Facade of Wat Ratchaburana, Ayutthaya'),
          ('wat-ratchaburana/wat-ratchaburana-prang-framed-doorway.webp', 'Prang of Wat Ratchaburana framed by a doorway, Ayutthaya'),
          ('wat-ratchaburana/wat-ratchaburana-aerial-ruins-ayutthaya.webp', 'View over the ruins from Wat Ratchaburana, Ayutthaya'),
          ('wat-ratchaburana/pink-lotus-flower-offering-ayutthaya.webp', 'Pink lotus flower offering at Wat Ratchaburana, Ayutthaya')]),
 dict(slug='wat-lokaya-sutha', name='Wat Lokaya Sutha', zone='Outer temples', kind='Reclining Buddha', entry='Fee not recorded',
  q='Wat Lokaya Sutha Ayutthaya',
  lead='Wat Lokaya Sutha is home to Ayutthaya\'s giant outdoor sleeping (reclining) Buddha statue.',
  body=['It sits too far from the central cluster to reach comfortably by bicycle, so take a motorbike or a tuk-tuk.'],
  notes=[('Entry', 'Fee not recorded; not on the combo pass list'), ('Getting there', 'Motorbike or tuk-tuk (too far by bicycle)'), ('Sights', 'Giant outdoor reclining Buddha, brick prang ruins next door'), ('Zone', 'Outer temples (stops 8 to 10)')],
  photos=[('wat-lokaya-sutha/reclining-buddha-ayutthaya-statue.webp', 'Giant reclining Buddha statue at Wat Lokaya Sutha, Ayutthaya, Thailand'),
          ('wat-lokaya-sutha/reclining-buddha-wat-lokayasutharam-ayutthaya.webp', 'Giant outdoor Reclining Buddha resting its head on lotus petals at Wat Lokaya Sutha in Ayutthaya'),
          ('wat-lokaya-sutha/seated-buddha-brick-backdrop-ayutthaya.webp', 'Seated Buddha with a brick backdrop at Wat Lokaya Sutha, Ayutthaya'),
          ('wat-lokaya-sutha/wat-phra-ram-prang-ruins-ayutthaya.webp', 'Ancient brick prang tower and temple foundation ruins adjacent to Wat Lokaya Sutha in Ayutthaya')]),
 dict(slug='wat-chaiwatthanaram', name='Wat Chaiwatthanaram', zone='Outer temples', kind='Riverside temple complex', entry='80฿ or combo',
  q='Wat Chaiwatthanaram Ayutthaya',
  lead='Wat Chaiwatthanaram is an absolute must-visit, on the outer riverside edge across from the central island.',
  body=['The massive temple complex draws lots of local visitors. It is too far from the central cluster for a comfortable bicycle ride, so take a motorbike or a tuk-tuk.',
        'Many visitors dress up in traditional Thai outfits (Chut Thai) for photos among the ruins. Several rental shops sit right across from the temple entrance with costumes starting from 200฿, and local photographers can be hired on the spot.'],
  notes=[('Entry', '80฿, or covered by the 300฿ combo pass'), ('Getting there', 'Motorbike or tuk-tuk (too far by bicycle)'), ('Extras', 'Thai outfit rental from 200฿, photographers for hire'), ('Zone', 'Outer riverside edge')],
  photos=[('wat-chaiwatthanaram/wat-chaiwatthanaram-panoramic-view-ayutthaya.webp', 'Panoramic view of Wat Chaiwatthanaram, Ayutthaya, Thailand'),
          ('wat-chaiwatthanaram/wat-chaiwatthanaram-central-prang-ayutthaya.webp', 'Central prang of Wat Chaiwatthanaram, Ayutthaya'),
          ('wat-chaiwatthanaram/wat-chaiwatthanaram-prang-low-angle-ayutthaya.webp', 'Low-angle view of a prang at Wat Chaiwatthanaram, Ayutthaya'),
          ('wat-chaiwatthanaram/wat-chaiwatthanaram-prangs-ayutthaya.webp', 'Prangs of Wat Chaiwatthanaram, Ayutthaya'),
          ('wat-chaiwatthanaram/seated-buddha-statues-wat-chaiwatthanaram.webp', 'Seated Buddha statues at Wat Chaiwatthanaram, Ayutthaya'),
          ('wat-chaiwatthanaram/headless-buddha-statues-wat-chaiwatthanaram.webp', 'Headless Buddha statues at Wat Chaiwatthanaram, Ayutthaya')]),
 dict(slug='wat-maheyong', name='Wat Maheyong', zone='Outer temples', kind='Quiet temple ruins', entry='80฿ or combo',
  q='Wat Maheyong Ayutthaya',
  lead='Located far outside the main island cluster, Wat Maheyong sees very few tourists.',
  body=['If you have extra time in your schedule, it is a peaceful, quiet ruin to explore, and there is an active meditation center right next door.'],
  notes=[('Entry', '80฿, or covered by the 300฿ combo pass'), ('Getting there', 'Motorbike or tuk-tuk (too far by bicycle)'), ('Crowds', 'Very few tourists'), ('Next door', 'An active meditation center')],
  photos=[('wat-maheyong/wat-maheyong-ruins-ayutthaya.webp', 'Peaceful brick ruins at Wat Maheyong, Ayutthaya, Thailand'),
          ('wat-maheyong/wat-maheyong-pathway-ruins-ayutthaya.webp', 'Pathway through the ruins at Wat Maheyong, Ayutthaya'),
          ('wat-maheyong/wat-maheyong-bell-stupa-ayutthaya.webp', 'Bell-shaped stupa at Wat Maheyong, Ayutthaya'),
          ('wat-maheyong/wat-maheyong-brick-pathway-ayutthaya.webp', 'Brick pathway at Wat Maheyong, Ayutthaya')]),
]

for i, p in enumerate(PLACES, 1):
    p['n'] = i
    p['id'] = 'place-%d-%s' % (i, p['slug'])
GALPLACES = [p for p in PLACES if p['photos']]
NPHOTOS = sum(len(p['photos']) for p in GALPLACES)

def src(p, f): return R2 + HP + f
def maps(q): return 'https://www.google.com/maps/search/?api=1&query=' + q.replace(' ', '+')

# other (non-historical) photos used on the plan tab
IMG = {
 'connex': ('transport/srt-bangkok-connex-train-bangkok-to-ayutthaya-route.webp', 'SRT Bangkok Connex train on the Bangkok to Ayutthaya route'),
 'train': ('transport/thai-train-interior-blue-seats-passengers-ayutthaya-thailand.webp', 'Blue seats and passengers inside a Thai train to Ayutthaya'),
 'crowd': ('transport/crowded-thai-train-interior-passengers-corridor-thailand.webp', 'Crowded ordinary Thai train corridor, passengers standing'),
 'station': ('transport/ayutthaya-railway-station-sign-platform-thailand.webp', 'Ayutthaya Railway Station sign and platform, Thailand'),
 'platform': ('transport/ayutthaya-railway-station-platform-train-thailand.webp', 'Train at the Ayutthaya Railway Station platform, Thailand'),
 'tickets': ('transport/ayutthaya-railway-station-ticket-counters-thailand.webp', 'Ticket counters at Ayutthaya Railway Station, Thailand'),
 'cafe': ('visitor-facilities/ayutthaya-railway-station-platform-cafe-benches-thailand.webp', 'Platform cafe with wooden benches at Ayutthaya Railway Station'),
 'vending': ('visitor-facilities/ayutthaya-railway-station-7-eleven-vending-machine-thailand.webp', '7-Eleven vending machine and coffee machine inside Ayutthaya Railway Station'),
 'lockers': ('visitor-facilities/ayutthaya-railway-station-luggage-lockers-thailand.webp', 'Luggage lockers inside Ayutthaya Railway Station, Thailand'),
 'seven_store': ('visitor-facilities/7-eleven-storefront-thailand.webp', '7-Eleven storefront just outside Ayutthaya Railway Station'),
 'atms': ('visitor-facilities/thai-bank-atm-machines-scb-kasikorn-street-ayutthaya-thailand.webp', 'SCB and Kasikornbank ATMs next to the 7-Eleven outside Ayutthaya Railway Station'),
 'seven': ('visitor-facilities/ayutthaya-7-eleven-convenience-store-thailand.webp', '7-Eleven convenience store near the Ayutthaya Historical Park junction and night market'),
 'tuk': ('transport/ayutthaya-orange-tuk-tuk-street-scene-thailand.webp', 'Orange tuk-tuk on an Ayutthaya street, Thailand'),
 'tukprice': ('transport/ayutthaya-tuk-tuk-tour-price-list-sign-thailand.webp', 'Tuk-tuk tour price list sign at Saifon Ayutthaya'),
 'rickshaw': ('transport/pink-bicycle-rickshaw-ayutthaya.webp', 'Pink bicycle rickshaw (samlor) in Ayutthaya'),
 'rental': ('bike-rental/ayutthaya-motorbike-scooter-rental-price-sign-thailand.webp', 'Motorbike and scooter rental price sign in Ayutthaya, Thailand'),
 'rentshop': ('bike-rental/ayutthaya-motorcycle-scooter-rental-shop-tuk-tuk-thailand.webp', 'Motorcycle and scooter rental shop in Ayutthaya, Thailand'),
 'booth': ('visitor-facilities/ayutthaya-historical-park-ticket-booth-admission-fee-thailand.webp', 'Ayutthaya Historical Park ticket booth and admission fee sign'),
 'attractions': ('maps/ayutthaya-historical-park-temples-attractions-list-sign-thailand.webp', 'Ayutthaya Historical Park temples and attractions list sign'),
 'fees': ('maps/ayutthaya-historical-park-admission-fee-temples-chart-thailand.jpeg', 'Ayutthaya Historical Park admission fee chart for temples'),
 'tmap': ('maps/ayutthaya-historical-park-tourist-map-wat-phra-si-sanphet-thailand.jpeg', 'Ayutthaya Historical Park tourist map near Wat Phra Si Sanphet'),
 'ticket': ('maps/ayutthaya-historical-park-ticket.webp', 'Ayutthaya Historical Park admission ticket'),
 'dress': ('maps/ayutthaya-historical-park-dress-code-rules-sign-thailand.webp', 'Dress code rules sign at Ayutthaya Historical Park'),
 'respect': (HP + 'wat-mahathat/wat-mahathat-buddha-head-respect-rules.webp', 'Sign next to the Buddha head at Wat Mahathat asking visitors to show respect'),
 'umbrella': ('visitor-facilities/ayutthaya-historical-park-free-umbrella-station.webp', 'Free umbrella station at Ayutthaya Historical Park'),
 'bikepark': ('visitor-facilities/bicycle-parking-ayutthaya-historical-park.webp', 'Bicycle parking racks at Ayutthaya Historical Park'),
 'toilet': ('visitor-facilities/public-toilet-ayutthaya-historical-park.webp', 'Public toilet at Ayutthaya Historical Park'),
 'gsb': ('visitor-facilities/pink-gsb-atm-machine-water-cooler-night-ayutthaya-thailand.webp', 'Pink GSB ATM and water cooler outside Wihan Phra Mongkhon Bophit, Ayutthaya'),
 'cafemenu': ('visitor-facilities/coffee-bakery-menu-ayutthaya-shop.webp', 'Coffee and bakery menu at a cafe in Ayutthaya Historical Park'),
 'souv1': ('visitor-facilities/ayutthaya-souvenir-shop-interior.webp', 'Inside a souvenir shop in Ayutthaya'),
 'souv2': ('visitor-facilities/ayutthaya-souvenir-shops-tourists.webp', 'Souvenir stalls and tourists near the Ayutthaya ruins'),
 'chimes': ('visitor-facilities/brass-elephant-wind-chimes-ayutthaya.webp', 'Brass elephant wind chimes for sale in Ayutthaya'),
 'dressshop': ('visitor-facilities/thai-dress-rental-shop-ayutthaya.webp', 'Traditional Thai costume rental shop across from Wat Chaiwatthanaram advertising outfits from 200 baht'),
 'dresstour': ('visitor-facilities/tourists-traditional-thai-dress-ayutthaya.webp', 'Visitors wearing traditional Thai outfits walking along brick pathways with a photographer at Wat Chaiwatthanaram'),
 'room': ('accommodation/siri-guesthouse-ayutthaya-single-room.webp', 'Single room at Siri Guesthouse, Ayutthaya, Thailand'),
 'room2': ('accommodation/siri-guesthouse-ayutthaya-room-tv-mini-fridge.webp', 'Siri Guesthouse room with TV and mini-fridge, Ayutthaya'),
 'sink': ('accommodation/siri-guesthouse-ayutthaya-private-bathroom-sink.webp', 'Private bathroom sink at Siri Guesthouse, Ayutthaya'),
 'toiletries': ('accommodation/siri-guesthouse-ayutthaya-complimentary-bathroom-toiletries.webp', 'Complimentary bathroom toiletries at Siri Guesthouse, Ayutthaya'),
 'board': ('accommodation/ayutthaya-guesthouse-bicycle-rental-boat-tour-price-board-thailand.webp', 'Bicycle rental and boat tour price board at an Ayutthaya guesthouse'),
 'van': ('transport/ayutthaya-bangkok-minivan-bus-terminal-route-sign-thailand.webp', 'Ayutthaya to Bangkok minivan and bus terminal route sign, Chao Phrom Market'),
}
def im(k): return R2 + IMG[k][0]
def fig(k, cap=None, eager=False):
    c = cap or IMG[k][1]
    return '<figure class="fade-in"><img %ssrc="%s" alt="%s" decoding="async"><figcaption>%s</figcaption></figure>' % ('' if eager else 'loading="lazy" ', im(k), E(IMG[k][1]), E(c))
def strip(keys):
    return '<div class="place-photos fade-in">%s</div>' % ''.join('<img loading="lazy" decoding="async" src="%s" alt="%s">' % (im(k), E(IMG[k][1])) for k in keys)
MAPS = json.load(open('data/ayutthaya-maps.json', encoding='utf-8'))
def mapbox(key, label, q):
    return ('<div class="map-embed fade-in" data-src="%s" data-title="%s"><span class="map-cap">%s</span><button type="button" class="map-btn">Show map</button>'
            '<a href="%s" target="_blank" rel="noopener">Open in Google Maps</a></div>') % (E(MAPS[key]), E(label), E('Map: ' + label), maps(q))

def tbl(head, rows, plain=True):
    h = ''.join('<th>%s</th>' % c for c in head)
    r = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in row) for row in rows)
    return '<div class="tbl%s fade-in"><table><tr>%s</tr>%s</table></div>' % (' plain' if plain else '', h, r)

def infobox(title, rows, id_=None):
    li = ''.join('<li><span>%s</span> %s</li>' % (a, b) for a, b in rows)
    return '<div class="info-box fade-in"%s><h3>%s</h3><ul>%s</ul></div>' % (' id="%s"' % id_ if id_ else '', title, li)

# ======================================================================= FAQ (also used for JSON-LD)
FAQ = [
 ('Is one day enough for Ayutthaya?',
  'Yes, for the main historical places. Seven of the ten stops sit close together in a walkable central cluster, and the last three need a motorbike or tuk-tuk. Start as early as possible to beat the tour groups and the midday heat, and plan to finish before the last trains back to Bangkok.'),
 ('How do I get from Bangkok to Ayutthaya by train?',
  'Take the SRT Bangkok Connex from Krung Thep Aphiwat Central Terminal. It runs refurbished Japanese KiHa 40 and KiHa 48 air-conditioned railcars with unreserved 2nd class seats, four round trips a day, and fares of 30฿ to 50฿ (about US$0.85 to US$1.45). The journey takes about 1 hour 5 minutes to 1 hour 15 minutes. You cannot book online: buy your ticket at the station counter shortly before departure. Avoid the standard ordinary train, which was hot, packed and standing-room-only.'),
 ('What time are the Bangkok Connex trains to Ayutthaya?',
  'From Krung Thep Aphiwat: 05:25 (Mon to Fri), 08:05 (weekends), 09:05 (daily), 12:55 (weekends), 16:25 (Mon to Fri) and 18:15 (daily). Back from Ayutthaya: 06:50 (Mon to Fri), 10:40 (weekends), 15:00 (daily), 17:55 (daily) and 19:50 (daily). Always check the board at the station, because timetables change.'),
 ('How much does a day trip to Ayutthaya cost?',
  'About 650฿ (about US$19) before food: up to 50฿ each way by train (100฿), the 300฿ combo ticket and about 250฿ for a daytime motorbike. A bicycle is cheaper at 80฿ a day. A private tuk-tuk tour costs 500฿ for 3 hours up to 900฿ for a full day. Food, water and fuel are not included.'),
 ('How much is the Ayutthaya Historical Park ticket?',
  'Foreigners pay 80฿ (about US$2.30) per paid temple, or 300฿ (about US$8.55) for the 8-site combo pass. Buying all 8 paid temples one by one costs 640฿, so the combo pass saves 340฿. This route has six paid sites, which is 480฿ one by one, so the combo pass still saves 180฿. Fees can change, so check the board at the ticket booth.'),
 ('Which temples are included in the Ayutthaya combo ticket?',
  'The 8 paid sites are Wat Phra Si Sanphet, Wat Mahathat, Wat Ratchaburana, Wat Phra Ram, Wat Chaiwatthanaram, Wat Yai Chai Mongkhon, Wat Kudi Dao and Wat Maheyong. Only these 8 temples check tickets; many other ruins around the park are free to enter. Wihan Phra Mongkhon Bophit is free, and active temples such as Wat Thammikarat can charge foreigners a separate small fee.'),
 ('Where can I rent a motorbike or bicycle in Ayutthaya?',
  'Several rental shops line up across the road from Ayutthaya Railway Station. Expect about 250฿ for a daytime motorbike or 400฿ overnight. Most shops hold your passport as a deposit, but one friendly shop run by a local lady accepted any standard ID card. Saifon Ayutthaya, a little way down the road, rents motorbikes and runs fixed-rate tuk-tuk tours. Siri Guesthouse rents bicycles for 80฿ a day plus a refundable 80฿ deposit.'),
 ('How much is a tuk-tuk tour in Ayutthaya?',
  'At Saifon Ayutthaya the posted rates are 150฿ one way to a single temple, 500฿ for 3 hours, 700฿ for 4 hours and 900฿ for an all-day tour of the main temples (about US$4.30, US$14, US$20 and US$26). A bicycle rickshaw (samlor) driver offered a short tour of a few inner temples for 200฿. For families and groups of 3 or 4, a private tuk-tuk is more comfortable than renting bikes.'),
 ('How far is Ayutthaya Railway Station from the historical park?',
  'About 2 km. A one-way tuk-tuk, taxi or motorcycle taxi ride to the park should cost 150฿ to 200฿ at most. Tuk-tuk drivers waiting at the station exit can be pushy, so walk out to the main roadside or to a fixed-rate shop instead of accepting the first offer.'),
 ('What time is the last train from Ayutthaya back to Bangkok?',
  'The last Bangkok Connex leaves Ayutthaya at 19:50 and reaches Krung Thep Aphiwat at 20:55. Other southbound trains run into the evening, with final express trains around 9:00 PM to 9:22 PM. Minivans and buses from Chao Phrom Market run from 4:00 AM until 7:00 PM.'),
 ('Can I store my luggage at Ayutthaya Railway Station?',
  'Yes. Automated self-service luggage lockers are inside the station corridor and work 24/7, so you can explore hands-free on a day trip.'),
 ('Are there ATMs and shops at Ayutthaya Historical Park?',
  'There are no ATMs inside the ruin grounds. Withdraw cash at the SCB and KBank ATMs beside the 7-Eleven outside the station, or at the pink GSB ATM and water cooler outside Wihan Phra Mongkhon Bophit. Inside the park there are very few shops, and alcohol and smoking are prohibited. Wat Mahathat has a cafe, souvenir stalls and public washrooms.'),
 ('Where should I stay overnight in Ayutthaya?',
  'Siri Guesthouse is clean, safe and welcoming to international travelers: 550฿ (about US$15.70) per night, check-in 2:00 PM and check-out 11:00 AM. Rooms have air-conditioning and a fan, a private bathroom with hot water, TV, mini-fridge, free Wi-Fi and morning coffee.'),
 ('What should I wear and how should I behave at the temples?',
  'Avoid short shorts, mini-skirts and revealing tops, never climb on the ancient brickwork, and do not strike disrespectful poses next to Buddha statues. At the Buddha head in Wat Mahathat, sit or crouch so your head is lower than the Buddha head, and do not pose with your back turned to it.'),
 ('Is there anything to watch for when buying tickets?',
  'Check your change before leaving the ticket booth. When a 500฿ note was handed over for a 300฿ pass, the 200฿ change was not given until it was asked for. Take photos of the display map, attractions list and fee chart, because paper maps are not handed out.'),
]

# ======================================================================= template slicing
def clean_head(h, title, desc, canon, img, kind):
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), h, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(desc), h, count=1)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + canon, h, count=1)
    for pr in ('og:title', 'twitter:title'):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + E(title), h)
    for pr in ('og:description', 'twitter:description'):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + E(desc), h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + canon, h)
    for pr in ('og:image', 'twitter:image'):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % pr, lambda m: m.group(1) + img, h)
    h = re.sub(r'<meta name="keywords"[^>]*>\n?', '', h)
    h = re.sub(r'<link rel="stylesheet" href="https://cdnjs[^"]*leaflet[^"]*">\n?', '', h)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', h, flags=re.S)
    return h

def jsonld(obj): return '<script type="application/ld+json">\n%s\n</script>\n' % json.dumps(obj, ensure_ascii=False)

def sidebar(kind, items, current, foot_next, foot_links, title, meta, kicker):
    lis = ''
    for hid, num, label, small, cls in items:
        c = ' class="%s"' % cls if cls else ''
        cur = ' aria-current="page"' if hid == current else ''
        if hid == current: c = ' class="%s current"' % (cls or '')
        lis += '<li%s><a href="#%s"%s><span class="num"%s>%s</span><span class="label"><strong>%s</strong><small>%s</small></span></a></li>' % (c, hid, cur, ' aria-hidden="true"' if num in ('★', '·') else '', num, label, small)
    fl = ''.join('<a href="%s">%s</a>' % (h, t) for h, t in foot_links)
    return ('<aside class="sidebar fade-in" aria-label="%s"><div class="sidebar-card"><div class="sidebar-head"><span class="kicker">%s</span><h3>%s</h3><div class="meta">%s</div></div>'
            '<ul class="sidebar-list">%s</ul><div class="sidebar-foot"><a class="sidebar-next" href="%s">%s</a><div class="sidebar-tabs">%s</div></div></div></aside>'
            % (kind, kicker, title, meta, lis, foot_next[0], foot_next[1], fl))

def tabs(cur):
    a = '<a href="#overview"%s>Plan &amp; travel info</a>' % (' aria-current="page"' if cur == 'overview' else '')
    b = '<a href="#historical-places"%s>10 historical places</a>' % (' aria-current="page"' if cur == 'historical-places' else '')
    return '<nav class="ay-tabs fade-in" aria-label="Guide sections">%s%s</nav>' % (a, b)

# ======================================================================= TRIP PAGE
def trip_page():
    tpl = rd('trips/thailand/bangkok/sathon-temples-walk/index.html')
    i0 = tpl.index('<div class="view" id="v-overview">')
    i1 = tpl.index('<!-- BOTTOM LANGUAGES LIST -->')
    head, tail = tpl[:i0], tpl[i1:]
    title = 'Ayutthaya Day Trip from Bangkok: 1-Day Guide · Tuk Or Walk'
    desc = 'Ayutthaya one day trip from Bangkok by train: 10 temples in order, ticket prices, bike rental, real costs and where to stay. Free solo budget guide.'
    cover = R2 + HP + 'wat-mahathat/buddha-head-tree-roots-wat-mahathat-ayutthaya.webp'
    head = clean_head(head, title, desc, TRIP_URL, cover, 'trip')
    hl = 'Ayutthaya Day Trip from Bangkok: One-Day Guide with Train, Tickets, Temples and Costs'
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": hl, "description": desc, "image": cover, "datePublished": UPDATED, "dateModified": UPDATED,
         "inLanguage": "en", "mainEntityOfPage": TRIP_URL, "author": {"@type": "Organization", "name": "Tuk Or Walk", "url": DOM + "/"},
         "publisher": {"@type": "Organization", "name": "Tuk Or Walk", "url": DOM + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOM + "/"},
            {"@type": "ListItem", "position": 2, "name": "Trips", "item": DOM + "/trips/"},
            {"@type": "ListItem", "position": 3, "name": "Ayutthaya day trip from Bangkok"}]},
        {"@type": "TouristTrip", "name": "Ayutthaya one-day trip from Bangkok", "touristType": "Budget travelers", "itinerary": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": p['n'], "item": {"@type": "TouristAttraction", "name": p['name'], "address": {"@type": "PostalAddress", "addressLocality": "Phra Nakhon Si Ayutthaya", "addressCountry": "TH"}}} for p in PLACES]}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}
    head = head.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', jsonld(graph) + '<link rel="preconnect" href="https://fonts.googleapis.com">', 1)

    # ---------------- tab 1: plan and travel info
    toc = [('how-it-works', 'How the day works'), ('at-a-glance', 'Trip at a glance'), ('getting-there', 'Getting to Ayutthaya from Bangkok'), ('station', 'At Ayutthaya Railway Station'),
           ('getting-around', 'Getting around: tuk-tuk, motorbike or bicycle'), ('tickets', 'Tickets, ticket booth and etiquette'), ('facilities', 'Facilities, shops and night market'), ('itinerary', 'One-day itinerary'),
           ('places', 'The 10 historical places'), ('stay', 'Where to stay and the sunset boat tour'), ('getting-back', 'Getting back to Bangkok'), ('cost', 'Full cost breakdown'),
           ('tips', 'Tips and honest notes'), ('faq', 'FAQ')]
    toc_html = ''.join('<li><a href="#%s">%d. %s</a></li>' % (a, i, b) for i, (a, b) in enumerate(toc, 1))
    place_list = ''.join('<li><a href="#%s"><strong>%s</strong></a> · %s · %s</li>' % (p['id'], p['name'], p['zone'], p['entry']) for p in PLACES)

    cost_rows = [
        ('Train, Bangkok to Ayutthaya (SRT Bangkok Connex)', '30฿ to 50฿'),
        ('Train back to Bangkok (Connex or express)', 'About 50฿'),
        ('Combo ticket, 8 sites (covers 6 paid stops here)', '300฿'),
        ('Daytime motorbike rental', 'About 250฿'),
        ('Total before food, water and fuel', 'About 650฿ (about US$19)')]
    sched = [
        ('08:30', 'Arrive at Ayutthaya Railway Station', 'Use the lockers if you carry bags, rent a motorbike or bicycle across the road'),
        ('09:00', 'Ticket booth, then 1 Wihan Phra Mongkhon Bophit', 'Buy the combo pass, count your change, photograph the map and fee chart'),
        ('09:45', '2 Wat Phra Si Sanphet', 'Take a free umbrella from the rack'),
        ('10:30', '3 Wat Phra Ram', 'Staff stamp your combo pass'),
        ('11:00', '4 Wat Thammikarat and 5 Bueng Phra Ram Park', 'Short stops on the walking route'),
        ('11:30', '6 Wat Mahathat', 'Wait your turn for the Buddha head photo, then take a coffee break on the loop'),
        ('13:00', '7 Wat Ratchaburana', 'Climb inside the main stupa for the view'),
        ('14:00', '8 Wat Lokaya Sutha', 'Outer temple: motorbike or tuk-tuk needed'),
        ('15:00', '9 Wat Chaiwatthanaram', 'Outer riverside temple, Thai outfit rentals nearby'),
        ('16:30', '10 Wat Maheyong', 'Only if time and light allow'),
        ('17:30', 'Return the bike and eat', 'Trains run into the evening, final express trains leave about 9:00 to 9:22 PM')]
    sched_html = tbl(['Suggested time', 'Stop', 'Notes'], [(a, '<strong>%s</strong>' % b, c) for a, b, c in sched])

    ov = '''<div class="view" id="v-overview">
<div class="layout">
<main>
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="%(UP)s">Home</a></li><li><a href="%(UP)strips/">Trips</a></li><li><span aria-current="page">Ayutthaya day trip from Bangkok</span></li></ol></nav>

  <header class="hero">
    <span class="eyebrow fade-in">Free guide for solo budget travelers · Ayutthaya, Thailand</span>
    <h1 class="fade-in">Ayutthaya Day Trip from Bangkok<br><em>one-day guide: train, 10 temples, tickets &amp; real costs</em></h1>
    <p class="lede fade-in">A one-day, self-guided trip from Bangkok to Ayutthaya by train: 10 historical places in visiting order, real ticket prices, motorbike and bicycle rental, where to sleep and how to get back. Based on a first-hand solo visit.</p>
<div class="trip-badges fade-in"><span>✓ One day from Bangkok</span><span>✓ Real prices paid</span><span>✓ Visited in person, solo</span></div>
  </header>

  %(tabs1)s

  <div class="trip-meta fade-in">
    <div>Places<strong>10</strong></div>
    <div>Train<strong>Up to 50฿</strong></div>
    <div>Combo ticket<strong>300฿</strong></div>
    <div>Day cost<strong>~650฿</strong></div>
  </div>

  <figure class="feature fade-in">
    <img src="%(cover)s" alt="Buddha head entwined in tree roots at Wat Mahathat, Ayutthaya, Thailand" width="1600" height="900" fetchpriority="high" decoding="async">
    <figcaption>The Buddha head in the tree roots at Wat Mahathat, the most famous sight on the route.</figcaption>
  </figure>

  <article class="article">

    <div class="info-box fade-in" id="who-for">
      <h3>Who this guide is for</h3>
      <ul>
        <li><span>You travel</span> Alone or in a small group, by train from Bangkok, on a budget</li>
        <li><span>You want</span> A one-day plan with the order of the temples, prices in baht and honest notes, not a sales pitch</li>
        <li><span>The promise</span> Free to read. Prices are what was paid or seen on signs during the visit, and they can change</li>
        <li><span>Total spend</span> About 650฿ for train, ticket and a motorbike, before food</li>
      </ul>
    </div>

    <div class="info-box fade-in" id="quick-answer">
      <h3>Quick answer</h3>
      <p class="lead">You can see the main historical places of Ayutthaya in one day from Bangkok. Take the SRT Bangkok Connex train (30฿ to 50฿), rent a motorbike (about 250฿) or a bicycle (80฿), buy the 300฿ combo ticket and follow the 10-stop route in order. Only the 8 main temples check tickets, and many other ruins are free. Budget about 650฿ (about US$19) before food, start early, and catch a train back (the last Connex leaves Ayutthaya at 19:50, final express trains about 9:00 to 9:22 PM).</p>
    </div>

    <h2 class="fade-in">Contents</h2>
    <ol class="toc fade-in">%(toc)s</ol>

    <h2 id="how-it-works" class="fade-in">How the Ayutthaya day trip works</h2>
    <p class="fade-in">Ayutthaya feels like a different world compared with the modern rush of Bangkok: old shophouses, quieter streets and a slower pace. This guide follows one simple day: train in from Bangkok, rent wheels near the station, buy one combo ticket, then walk and ride through 10 historical places in a logical order.</p>
    <p class="fade-in">The first seven stops sit close together in a walkable central cluster. The last three (Wat Lokaya Sutha, Wat Chaiwatthanaram and Wat Maheyong) are spread far out and are too far for a comfortable bicycle ride, so take a motorbike or a tuk-tuk. Start as early as possible to beat the tour groups and the midday heat.</p>
    <p class="fade-in">The second tab, <a href="#historical-places">10 historical places</a>, has a section for every stop with photos, entry fees and notes. Every photo is also in the <a href="%(GAL_REL)s">Ayutthaya historical park photo gallery</a>.</p>

    <h2 id="at-a-glance" class="fade-in">Ayutthaya trip at a glance</h2>
    %(glance)s

    <h2 id="getting-there" class="fade-in">How to get from Bangkok to Ayutthaya by train</h2>
    <p class="fade-in">The SRT Bangkok Connex connects Bangkok's Krung Thep Aphiwat Central Terminal directly to Ayutthaya, using refurbished Japanese KiHa 40 and KiHa 48 diesel railcars. It is the most comfortable way to go.</p>
    %(fig_connex)s
    %(train_tbl)s
    <ul class="fade-in">
      <li><strong>How to buy tickets:</strong> you cannot book online or far in advance. Buy at the station counter shortly before departure.</li>
      <li><strong>Seating:</strong> all seats are unreserved, so sit wherever you find a spot. Tickets do not sell out, but you may stand at peak hours.</li>
    </ul>
    %(fig_train)s
    <h3 class="fade-in">Bangkok Connex timetable (KiHa 40/48)</h3>
    %(timetable)s
    <p class="fade-in">Check the departure board on the day, because timetables can change.</p>
    <h3 class="fade-in">What to avoid: the standard ordinary train</h3>
    <p class="fade-in">On the return trip from Ayutthaya to Chiang Rak Station, a standard ordinary train (30฿) turned out to be hot, standing-room-only and packed. It is not worth saving 20฿ when the Connex or an express train offers air-conditioned comfort.</p>
    %(fig_crowd)s

    <h2 id="station" class="fade-in">At Ayutthaya Railway Station: tickets, lockers and food</h2>
    <p class="fade-in">The station is busy almost all the time. Departure boards are clear and the ticket counter officers speak English. Keep your physical passport handy when buying train tickets in Thailand. Snacks, coffee, convenience stores and cash machines are on the platform and right outside.</p>
    <ul class="fade-in">
      <li><strong>Platform cafe:</strong> grab a drink or wait on the wooden benches.</li>
      <li><strong>Vending machines:</strong> inside the concourse, a 7-Eleven vending machine and a 15฿ (about US$0.45) hot or cold coffee machine.</li>
      <li><strong>24/7 luggage lockers:</strong> automated self-service lockers inside the station corridor, so a day trip can be hands-free.</li>
      <li><strong>7-Eleven and ATMs:</strong> a full 7-Eleven just outside the station, with SCB (purple) and KBank (green) ATMs next to it. Withdraw baht here before the temples.</li>
      <li><strong>Food stalls:</strong> several casual street stalls near the station, but very basic. For a cleaner cafe, wait until you reach the historical park.</li>
    </ul>
    %(fig_station)s
    %(fig_lockers)s
    %(strip_station)s
    %(map_station)s

    <h2 id="getting-around" class="fade-in">Getting around Ayutthaya: tuk-tuk, motorbike or bicycle</h2>
    <p class="fade-in">The main Ayutthaya Historical Park area is about 2 km from the train station, so you need some form of transport. Solo travelers and couples who can ride should rent a motorbike or bicycle, the fastest and cheapest way. Families and groups of 3 or 4 are more comfortable in a private tuk-tuk.</p>
    %(around)s
    <h3 class="fade-in">Tuk-tuk, taxi or motorcycle taxi</h3>
    <p class="fade-in">Tuk-tuk drivers waiting right at the station exit can be pushy with pricing. Do not decide in a rush: walk out to the main roadside, where plenty of tuk-tuks, taxis and motorcycle taxis wait. A fair one-way price from the station to the historical park is 150฿ to 200฿ at most (about US$4.30 to US$5.70).</p>
    %(fig_tuk)s
    <h3 class="fade-in">Saifon Ayutthaya: fixed-rate tuk-tuk tours and motorbikes</h3>
    <p class="fade-in">A little way down the road from the station, Saifon Ayutthaya is a reliable local shop offering motorbike rental and transparent, fixed-rate tuk-tuk tours with no haggling. Contact: +66 84 882 0245 or Line ID 0848820245.</p>
    %(saifon_tbl)s
    %(fig_tukprice)s
    %(map_saifon)s
    <h3 class="fade-in">Bicycle rickshaw (samlor)</h3>
    <p class="fade-in">For short hops around the inner island temples you can hire a traditional bicycle rickshaw. A local driver offered to take us around a few of the inner temples for 200฿ (about US$5.70).</p>
    %(fig_rickshaw)s
    <h3 class="fade-in">Renting a motorbike or bicycle</h3>
    <p class="fade-in">For total freedom to explore, walk across the road from the station, where several motorbike and bicycle rental shops line up next to local food stalls. Expect about 250฿ for a daytime motorbike or 400฿ overnight. The three outer temples (stops 8 to 10) are too far for a comfortable bicycle ride, so use a motorbike or a tuk-tuk for those.</p>
    <p class="fade-in">Most shops insist on holding your physical passport as a deposit. A friendly local shop run by a very helpful lady was easy to deal with and accepted any standard ID card instead.</p>
    %(fig_rental)s

    <h2 id="tickets" class="fade-in">Ayutthaya Historical Park tickets and the ticket booth</h2>
    <p class="fade-in">Begin at Wihan Phra Mongkhon Bophit. Entrance to the hall is free, and the main historical park ticket booth sits right next to it.</p>
    %(ticket_tbl)s
    <p class="fade-in">Only the 8 main temples check tickets, and many other ruins around the park are completely free to enter. The 8-site combo pass (300฿) covers Wat Phra Si Sanphet, Wat Mahathat, Wat Ratchaburana, Wat Phra Ram, Wat Chaiwatthanaram, Wat Yai Chai Mongkhon, Wat Kudi Dao and Wat Maheyong. Buying all 8 one by one costs 640฿, so the pass saves 340฿. This route visits six of them (480฿ one by one, so 180฿ saved). Fees may change, so check the board at the booth.</p>
    <ul class="fade-in">
      <li><strong>Photograph the display map.</strong> Paper maps are not handed out. Staff point to display boards, so take clear photos of the route map, the attractions list and the admission fee chart.</li>
      <li><strong>Check your change immediately.</strong> A sign at the booth warns visitors to check their change carefully. After handing over a 500฿ note for a 300฿ pass, the officer gave the ticket and then distracted with the map, without returning the 200฿ change, until it was asked for. Always count your change before stepping away.</li>
      <li><strong>Park and walk.</strong> With a combo pass, park your bicycle or scooter at the designated parking area and explore the central temples on foot.</li>
    </ul>
    %(fig_booth)s
    %(strip_signs)s

    <h3 class="fade-in">Dress code and etiquette</h3>
    <ul class="fade-in">
      <li><strong>Dress appropriately:</strong> avoid short shorts, mini-skirts and overly revealing tops in temple grounds.</li>
      <li><strong>Respect the ruins:</strong> never climb on ancient brickwork, alter structures or strike disrespectful poses next to Buddha statues.</li>
      <li><strong>Buddha head photo rule:</strong> at the famous Buddha head in the tree roots at Wat Mahathat, sit or crouch so your head is lower than the Buddha head, and do not pose with your back turned to it.</li>
    </ul>
    %(fig_dress)s
    %(fig_respect)s

    <h2 id="facilities" class="fade-in">Facilities, shops and the night market</h2>
    <ul class="fade-in">
      <li><strong>Free umbrellas:</strong> borrow a complimentary sun umbrella at the park's umbrella stations.</li>
      <li><strong>Bicycle parking:</strong> racks near temple entrances.</li>
      <li><strong>Restrooms:</strong> clean public washrooms at the main temple complexes.</li>
      <li><strong>ATMs:</strong> none inside the ruin grounds, but a pink GSB ATM and water cooler stand outside Wihan Phra Mongkhon Bophit.</li>
      <li><strong>Cafes and souvenirs:</strong> major stops, especially Wat Mahathat, have cafes for coffee, bakery items and cold drinks, plus shops selling brass elephant wind chimes and crafts.</li>
      <li><strong>Few shops, no alcohol or smoking:</strong> inside the inner park and temple grounds there are very few shops, and alcohol and smoking are strictly prohibited.</li>
    </ul>
    %(strip_fac)s
    <h3 class="fade-in">Nearest 7-Eleven and the night market</h3>
    <p class="fade-in">For drinks, snacks or supplies near the central ruins, head to the 7-Eleven near the main junction. Directly in front of it a night market opens in the evening with street food and beer. It only operates at night and is closed in the daytime.</p>
    %(fig_seven)s
    %(map_night)s
    <h3 class="fade-in">Traditional Thai dress rentals near Wat Chaiwatthanaram</h3>
    <p class="fade-in">Many visitors dress up in traditional Thai outfits (Chut Thai) for photos among the ruins. Several rental shops sit right across from the temple entrance with costumes from 200฿ (about US$5.70), and you can hire local photographers on the spot.</p>
    %(strip_dress)s

    <h2 id="itinerary" class="fade-in">One-day Ayutthaya itinerary from Bangkok</h2>
    <p class="fade-in">This is a suggested pace for the 10-stop route, not a measured timetable. Stops 1 to 7 are walkable; for stops 8 to 10 use a motorbike or a tuk-tuk. If you run short of time, the quickest stops to trim are Wat Thammikarat, Bueng Phra Ram Park and Wat Maheyong. Opening hours were not checked, so confirm them at the ticket booth.</p>
    %(sched)s

    <h2 id="places" class="fade-in">The 10 historical places in visiting order</h2>
    <p class="fade-in">Each place has its own section with photos on the <a href="#historical-places">10 historical places</a> tab.</p>
    <ol class="fade-in">%(place_list)s</ol>
    <a class="next-place fade-in" href="#historical-places"><span class="next-place-inner"><span class="next-place-thumb"><img src="%(cover)s" alt="Buddha head in tree roots at Wat Mahathat, Ayutthaya" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Tab 2 of 2</span><span class="next-place-title">10 historical places</span><span class="next-place-desc">Every stop in order, with photos, entry fees and notes.</span><span class="next-place-arrow">Open the places tab →</span></span></span></a>

    <h2 id="stay" class="fade-in">Where to stay in Ayutthaya and the sunset boat tour</h2>
    <p class="fade-in">An overnight stay lets you start exploring early in the morning. <a href="%(siri)s" target="_blank" rel="noopener">Siri Guesthouse</a> is clean, safe, welcoming to international travelers and good value.</p>
    %(stay_box)s
    %(fig_room)s
    %(strip_room)s
    %(fig_board)s
    <p class="fade-in">The evening three-temple sunset boat tour (250฿ per person) runs from 3:30 PM to 6:00 PM and includes a tuk-tuk pickup. The boat visits three riverside temples with 20-minute stops at each. Watching the ancient temples glow at sunset from the water is a completely different vibe. If you continue north, reception also books onward bus tickets to Sukhothai (800฿) and Chiang Mai (1,000฿), including the tuk-tuk transfer to the bus station.</p>
    <p class="fade-in">If your visit falls in the season of the free evening show, see the <a href="../ayutthaya-light-and-sound-show/">Ayutthaya Light and Sound Show guide</a> for timings and seating.</p>

    <h2 id="getting-back" class="fade-in">Getting back from Ayutthaya to Bangkok</h2>
    <p class="fade-in">Two easy options take you back toward Rangsit, Thammasat or Bangkok:</p>
    <ol class="fade-in">
      <li><strong>By train from Ayutthaya Railway Station.</strong> Head back across the river to the station. Southbound trains run throughout the day and into the evening, with the final express trains leaving around 9:00 PM to 9:22 PM.</li>
      <li><strong>By van or bus from Chao Phrom Market.</strong> The minivan and bus terminal is on the main island at 9 Naresuan Rd, Hua Ro, Phra Nakhon Si Ayutthaya 13000. Minivans and buses run continuously from 4:00 AM until 7:00 PM, a convenient way to ride straight back to Bangkok or Future Park Rangsit.</li>
    </ol>
    %(fig_van)s

    <h2 id="cost" class="fade-in">Ayutthaya day trip cost breakdown</h2>
    %(cost_tbl)s
    <p class="fade-in">Food, drinking water and motorbike fuel were not recorded, so add your own estimate. Cheaper options: a bicycle at 80฿ a day (Siri Guesthouse rate) instead of a motorbike brings the total to about 480฿. An overnight stay adds 550฿ for a room, plus 250฿ if you take the sunset boat tour. Exchange rates vary.</p>

    <h2 id="tips" class="fade-in">Practical tips for Ayutthaya</h2>
    <ul class="fade-in">
      <li>Start as early as possible to beat tour groups and the midday heat, and bring a hat, sunglasses and water.</li>
      <li>Take the Connex or an express train both ways, not the ordinary train.</li>
      <li>Photograph the park map and fee chart at the booth, and count your change.</li>
      <li>Keep small notes ready for active temples that charge a separate fee.</li>
      <li>Dress modestly and be respectful at the Buddha head in Wat Mahathat.</li>
      <li>Use the free umbrella rack at Wat Phra Si Sanphet and return the umbrella on the way out.</li>
    </ul>
    <div class="info-box fade-in" id="honest-notes">
      <h3>Honest notes from the visit</h3>
      <ul>
        <li><span>Change</span> The ticket booth shorted the change until asked. Count it</li>
        <li><span>Crowds</span> Wat Mahathat has tour groups, so expect a wait for a clear Buddha head photo</li>
        <li><span>Station food</span> Stalls near the station are very basic. Eat in the park area for a cleaner cafe</li>
        <li><span>Hours</span> Opening hours were not checked, so confirm at the booth</li>
        <li><span>Tuk-tuk touts</span> Drivers at the station exit can be pushy. Walk down the road to a fixed-rate shop</li>
      </ul>
    </div>

    <h2 id="faq" class="fade-in">FAQ: Ayutthaya day trip from Bangkok</h2>
    <div class="faq fade-in">
      %(faq)s
    </div>
    <p class="fade-in">Last updated %(updated)s. Prices and timetables change, so confirm locally.</p>

  </article>
</main>
%(side1)s
</div>

<div class="bottom-nav-strip fade-in">
  <a href="%(UP)strips/">← All trips</a>
  <a class="next-link" href="#historical-places">10 historical places →</a>
</div>

</div>
'''
    glance = infobox('Field notes — Ayutthaya day trip', [
        ('From', 'Bangkok (Krung Thep Aphiwat), or Rangsit and Chiang Rak'),
        ('Train', 'SRT Bangkok Connex, 30฿ to 50฿, about 1 hr 5 to 1 hr 15, 4 round trips a day'),
        ('Park', 'Ayutthaya Historical Park, about 2 km from the station'),
        ('Tickets', '80฿ per temple, or 300฿ combo pass for 8 sites'),
        ('Wheels', 'Motorbike about 250฿ a day, bicycle 80฿, tuk-tuk 150฿ to 200฿ one way or 900฿ all day at Saifon'),
        ('Stops', '10 historical places: 7 walkable, 3 outer'),
        ('Back', 'Final express trains about 9:00 to 9:22 PM, vans from Chao Phrom Market until 7:00 PM'),
        ('Best for', 'Solo travelers, budget travelers, history lovers, photographers')])
    around = tbl(['Option', 'Cost', 'Good for'], [
        ('Tuk-tuk, taxi or motorcycle taxi', '150฿ to 200฿ one way, station to park', 'No driving, short stay'),
        ('Motorbike rental', 'About 250฿ daytime, 400฿ overnight', 'Central ruins and outer temples at your own pace'),
        ('Bicycle rental', '80฿ a day at Siri Guesthouse (plus 80฿ refundable chain deposit)', 'Central cluster, cheapest option (not for the 3 outer temples)'),
        ('Private tuk-tuk tour', '500฿ for 3 hours up to 900฿ all day at Saifon', 'Families and groups of 3 to 4'),
        ('Bicycle rickshaw (samlor)', 'About 200฿ for a few inner temples', 'Short hops on the island')])
    train_tbl = tbl(['Feature', 'Details'], [
        ('Class', '2nd class air-conditioned, unreserved seating'),
        ('Seats', 'KiHa 40: 68 seats, KiHa 48: 82 seats'),
        ('Fares', '30฿ to 50฿ depending on distance'),
        ('Frequency', '4 round trips daily'),
        ('Journey time', 'About 1 hr 15 min (train 9003 takes 1 hr 10 min, limited-stop trains 9001 and 9012 take 1 hr 5 min)')])
    timetable = tbl(['Direction', 'Train', 'Departs', 'Arrives', 'Runs'], [
        ('Bangkok to Ayutthaya', '9001', '05:25', '06:30', 'Mon to Fri'), ('Bangkok to Ayutthaya', '9003', '08:05', '09:15', 'Weekends'),
        ('Bangkok to Ayutthaya', '9005', '09:05', '10:20', 'Daily'), ('Bangkok to Ayutthaya', '9007', '12:55', '14:10', 'Weekends'),
        ('Bangkok to Ayutthaya', '9009', '16:25', '17:40', 'Mon to Fri'), ('Bangkok to Ayutthaya', '9011', '18:15', '19:30', 'Daily'),
        ('Ayutthaya to Bangkok', '9002', '06:50', '08:05', 'Mon to Fri'), ('Ayutthaya to Bangkok', '9006', '10:40', '11:55', 'Weekends'),
        ('Ayutthaya to Bangkok', '9008', '15:00', '16:15', 'Daily'), ('Ayutthaya to Bangkok', '9010', '17:55', '19:10', 'Daily'),
        ('Ayutthaya to Bangkok', '9012', '19:50', '20:55', 'Daily')])
    saifon_tbl = tbl(['Saifon Ayutthaya tuk-tuk rate', 'Price'], [
        ('One way to 1 temple', '150฿ (about US$4.30)'), ('3 hours', '500฿ (about US$14)'), ('4 hours', '700฿ (about US$20)'), ('All day, all main temples', '900฿ (about US$26)')])
    ticket_tbl = tbl(['Ticket', 'Price for foreigners', 'Notes'], [
        ('Wihan Phra Mongkhon Bophit', 'Free', 'Next to the ticket booth'),
        ('One temple', '80฿', 'Per place'),
        ('Combo pass, 8 sites', '300฿', 'Wat Phra Ram staff stamp it at the gate, Wat Mahathat checks it at the entrance')])
    stay_box = infobox('Field notes — Siri Guesthouse', [
        ('Room', '550฿ per night, single room with air-conditioning and a wall fan'),
        ('Check in / out', '2:00 PM / 11:00 AM'),
        ('Amenities', 'Private bathroom with hot water, flat-screen TV, mini-fridge, desk, free drinking water, toiletries, free Wi-Fi, morning coffee'),
        ('Bicycles', '80฿ per day plus a refundable 80฿ deposit for the lock chain'),
        ('Sunset boat tour', '250฿ per person, 3:30 PM to 6:00 PM, 3 riverside temples, tuk-tuk pickup included')])
    cost_tbl = tbl(['Item', 'Cost'], cost_rows, plain=False)
    faq_html = ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', E(q), E(a)) for i, (q, a) in enumerate(FAQ))
    side1 = sidebar('Trip info', [
        ('overview', '★', 'Plan &amp; travel info', 'You are here', 'overview'),
        ('historical-places', '2', '10 historical places', 'Photos, fees, notes', ''),
        ('getting-there', '·', 'Train from Bangkok', 'Jump to section', ''),
        ('tickets', '·', 'Tickets', 'Jump to section', ''),
        ('itinerary', '·', 'One-day itinerary', 'Jump to section', ''),
        ('cost', '·', 'Cost breakdown', 'Jump to section', ''),
        ('faq', '·', 'FAQ', 'Jump to section', '')], 'overview',
        ('#historical-places', 'See the 10 places →'), [(UP + 'countries/?country=thailand', 'More in Thailand'), (GAL_REL, 'Photo gallery')],
        'Ayutthaya day trip', '10 places · one day · Ayutthaya', 'free solo budget guide')
    side1 = side1.replace('<li class="overview current"><a href="#overview" aria-current="page">', '<li class="overview current"><a href="#overview" aria-current="page">')
    ov = ov % dict(UP=UP, GAL_REL=GAL_REL, tabs1=tabs('overview'), cover=cover, toc=toc_html, glance=glance, around=around, ticket_tbl=ticket_tbl, sched=sched_html,
                   place_list=place_list, stay_box=stay_box, cost_tbl=cost_tbl, faq=faq_html, updated='4 December 2026', side1=side1,
                   siri=maps('Siri Guesthouse Ayutthaya'), fig_connex=fig('connex'), train_tbl=train_tbl, timetable=timetable, saifon_tbl=saifon_tbl, fig_tukprice=fig('tukprice'), fig_rickshaw=fig('rickshaw'),
                   strip_station=strip(['cafe', 'vending', 'seven_store', 'atms']), map_station=mapbox('station-7-eleven', '7-Eleven and ATMs near Ayutthaya Station', '7-Eleven Ayutthaya Railway Station'),
                   map_saifon=mapbox('saifon', 'Saifon Ayutthaya, bike rental and tuk-tuk tours', 'Saifon Ayutthaya'),
                   strip_signs=strip(['attractions', 'fees', 'tmap', 'ticket']), fig_dress=fig('dress'), fig_respect=fig('respect'),
                   strip_fac=strip(['umbrella', 'bikepark', 'toilet', 'gsb', 'cafemenu', 'souv1', 'souv2', 'chimes']), fig_seven=fig('seven'),
                   map_night=mapbox('night-market-7-eleven', '7-Eleven and night market, inner island junction', '7-Eleven Ayutthaya night market'),
                   strip_dress=strip(['dressshop', 'dresstour']),
                   fig_train=fig('train'), fig_crowd=fig('crowd', 'The standard ordinary train: hot, packed and standing room only.'),
                   fig_station=fig('station'), fig_lockers=fig('lockers'), fig_tuk=fig('tuk'), fig_rental=fig('rental'), fig_booth=fig('booth'),
                   fig_room=fig('room'), strip_room=strip(['room2', 'sink', 'toiletries']), fig_board=fig('board'), fig_van=fig('van'))

    # ---------------- tab 2: the 10 historical places
    rows = [('%d' % p['n'], '<a href="#%s"><strong>%s</strong></a>' % (p['id'], p['name']), p['zone'], p['entry']) for p in PLACES]
    route_tbl = tbl(['#', 'Place', 'Zone', 'Entry (foreigners)'], rows)
    secs = ''
    for k, p in enumerate(PLACES):
        photos = p['photos']
        feat = ''
        if photos:
            feat = '<figure class="fade-in"><img loading="lazy" decoding="async" src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (src(p, photos[0][0]), E(photos[0][1]), E(photos[0][1].split(', Ayutthaya')[0]))
            rest = photos[1:5]
            if rest:
                feat += '<div class="place-photos fade-in">%s</div>' % ''.join('<img loading="lazy" decoding="async" src="%s" alt="%s">' % (src(p, f), E(a)) for f, a in rest)
        body = ''.join('<p class="fade-in">%s</p>' % E(t) for t in p['body'])
        nx = PLACES[k + 1]['id'] if k + 1 < len(PLACES) else None
        links = '<p class="place-links fade-in"><a href="%s" target="_blank" rel="noopener">Open %s in Google Maps</a>%s%s</p>' % (
            maps(p['q']), E(p['name']),
            ' · <a href="%s#%s">All %d photos in the gallery</a>' % (GAL_REL, p['slug'], len(photos)) if photos else '',
            ' · <a href="#%s">Next stop →</a>' % nx if nx else ' · <a href="#overview">Back to the plan →</a>')
        secs += '''<section class="place-sec" aria-labelledby="%(id)s">
<h2 id="%(id)s" class="fade-in"><span class="place-n">%(n)d</span> %(name)s<br><em>%(kind)s · %(zone)s</em></h2>
<p class="lead fade-in">%(lead)s</p>
%(body)s
%(feat)s
%(notes)s
%(mapb)s
%(links)s
</section>
''' % dict(id=p['id'], n=p['n'], name=E(p['name']), kind=E(p['kind']), zone=E(p['zone']), lead=E(p['lead']), body=body, feat=feat,
           notes=infobox('Field notes — %s' % E(p['name']), [(E(a), E(b)) for a, b in p['notes']]), mapb=mapbox(p['slug'], p['name'], p['q']), links=links)
    side2 = sidebar('Trip info', [('overview', '1', 'Plan &amp; travel info', 'Train, tickets, costs', ''), ('historical-places', '★', '10 historical places', 'You are here', 'overview')] +
                    [(p['id'], '%d' % p['n'], E(p['name']), p['zone'], '') for p in PLACES], 'historical-places',
                    ('#overview', '← Back to the plan'), [(UP + 'countries/?country=thailand', 'More in Thailand'), (GAL_REL, 'Photo gallery')],
                    'Ayutthaya day trip', '10 places · one day · Ayutthaya', 'free solo budget guide')
    hp = '''<div class="view" id="v-historical-places" hidden>
<div class="layout">
<main>
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="%(UP)s">Home</a></li><li><a href="%(UP)strips/">Trips</a></li><li><a href="#overview">Ayutthaya day trip from Bangkok</a></li><li><span aria-current="page">10 historical places</span></li></ol></nav>
<header class="hero">
  <span class="eyebrow fade-in">Tab 2 of 2 · Ayutthaya Historical Park</span>
  <h2 class="stop-title fade-in">10 Historical Places in Ayutthaya<br><em>in exact visiting order, with photos and entry fees</em></h2>
  <p class="lede fade-in">The full route through Ayutthaya Historical Park: Wihan Phra Mongkhon Bophit, Wat Phra Si Sanphet, Wat Phra Ram, Wat Mahathat, Wat Ratchaburana, Wat Chaiwatthanaram and more. Seven stops are walkable, the last three need a motorbike or tuk-tuk.</p>
  <div class="trip-badges fade-in"><span>✓ Visiting order</span><span>✓ Entry fees</span><span>✓ Photos from every stop</span></div>
</header>
%(tabs2)s
<div class="trip-meta fade-in"><div>Places<strong>10</strong></div><div>Walkable<strong>Stops 1 to 7</strong></div><div>Outer<strong>Stops 8 to 10</strong></div><div>Combo ticket<strong>300฿</strong></div></div>
<p class="fade-in">Start as early as possible, buy the 300฿ combo pass at the booth beside Wihan Phra Mongkhon Bophit, and follow the numbers. Need the train, rental and cost details? They are on the <a href="#overview">plan &amp; travel info</a> tab.</p>
%(route)s
%(secs)s
<a class="next-place fade-in" href="%(GAL_REL)s"><span class="next-place-inner"><span class="next-place-thumb"><img src="%(cover)s" alt="Buddha head in tree roots at Wat Mahathat, Ayutthaya" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Photo gallery</span><span class="next-place-title">Ayutthaya historical park photos</span><span class="next-place-desc">%(nph)d original photos from %(ng)d places. Tap a place to open its full set.</span><span class="next-place-arrow">Open the gallery →</span></span></span></a>
</main>
%(side2)s
</div>
<div class="bottom-nav-strip fade-in"><a href="#overview">← Plan &amp; travel info</a><a class="next-link" href="%(GAL_REL)s">Photo gallery →</a></div>
</div>

''' % dict(UP=UP, tabs2=tabs('historical-places'), route=route_tbl, secs=secs, side2=side2, GAL_REL=GAL_REL, cover=cover, nph=NPHOTOS, ng=len(GALPLACES))

    # ---------------- router script
    views = ['overview', 'historical-places']
    titles = {'overview': title, 'historical-places': '10 Historical Places in Ayutthaya, in Order · Tuk Or Walk'}
    js = ('var VIEWS=%s,TITLES=%s;\n' % (json.dumps(views), json.dumps(titles, ensure_ascii=False)) +
          '''function show(id,top){
  document.querySelectorAll('.view').forEach(function(v){v.hidden=(v.id!=='v-'+id);});
  document.title=TITLES[id]||TITLES.overview;
  if(top)window.scrollTo(0,0);
}
function route(){
  var id=decodeURIComponent(location.hash.slice(1));
  if(!id){show('overview',false);return;}
  if(VIEWS.indexOf(id)>-1){show(id,true);return;}
  var el=document.getElementById(id);
  if(!el){show('overview',false);return;}
  var v=el.closest('.view');
  if(v&&v.hidden)show(v.id.replace(/^v-/,''),false);
  setTimeout(function(){el.scrollIntoView({behavior:'smooth'});},30);
}
document.addEventListener('click',function(e){
  var b=e.target.closest&&e.target.closest('.map-btn');
  if(!b)return;
  var box=b.closest('.map-embed');
  if(!box||box.querySelector('iframe'))return;
  var f=document.createElement('iframe');
  f.src=box.getAttribute('data-src');f.title=box.getAttribute('data-title')||'Google Map';
  f.loading='lazy';f.referrerPolicy='no-referrer-when-downgrade';f.allowFullscreen=true;
  box.innerHTML='';box.appendChild(f);
});
window.addEventListener('hashchange',route);
ready(route);
''')
    tail = re.sub(r'var VIEWS=.*?(?=</script>\n<script src="[^"]*lang\.js")', lambda m: js, tail, flags=re.S)
    tail = re.sub(r'<script src="https://cdnjs[^"]*leaflet[^"]*"></script>\n?', '', tail)
    out = head + ov + hp + tail
    wr(TRIP_DIR + 'index.html', out)
    return out

# ======================================================================= GALLERY PAGE
def gallery_page():
    tpl = rd('gallery/thailand/bangkok/sathon/index.html')
    i0 = tpl.index('<div class="view" id="v-overview">')
    i1 = tpl.index('<!-- LIGHTBOX -->')
    head, tail = tpl[:i0], tpl[i1:]
    langs = re.search(r'<!-- BOTTOM LANGUAGES LIST \(SEAMLESS\) -->.*?\n</div>\n', tpl[i0:i1], re.S)
    langs = langs.group(0) if langs else ''
    title = 'Ayutthaya Historical Park Photos · Gallery · Tuk Or Walk'
    desc = '%d original photos of Ayutthaya\'s historical temples: the Wat Mahathat Buddha head, Wat Phra Si Sanphet stupas, Wat Chaiwatthanaram and more.' % NPHOTOS
    cover = R2 + HP + 'wat-mahathat/buddha-head-tree-roots-wat-mahathat-ayutthaya.webp'
    head = clean_head(head, title, desc, GAL_URL, cover, 'gal')
    head = head.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', jsonld({"@context": "https://schema.org", "@graph": [
        {"@type": "ImageGallery", "name": "Ayutthaya Historical Park photos", "description": desc, "url": GAL_URL, "inLanguage": "en", "primaryImageOfPage": {"@type": "ImageObject", "contentUrl": cover},
         "about": {"@type": "Place", "name": "Ayutthaya Historical Park", "address": {"@type": "PostalAddress", "addressLocality": "Phra Nakhon Si Ayutthaya", "addressCountry": "TH"}}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Gallery", "item": DOM + "/gallery/"}, {"@type": "ListItem", "position": 3, "name": "Ayutthaya historical park photos"}]}]}) +
        '<link rel="preconnect" href="https://fonts.googleapis.com">', 1)
    n = len(GALPLACES)
    cards = ''
    for k, p in enumerate(GALPLACES, 1):
        f, a = p['photos'][0]
        cards += '''
    <a class="cover-card fade-in" href="#%s">
      <img src="%s" alt="%s" width="600" height="450" loading="lazy" decoding="async">
      <span class="cover-body"><span class="cover-kicker">Place %d of %d</span><span class="cover-title">%s</span><span class="cover-count">%d photo%s</span></span>
    </a>
''' % (p['slug'], src(p, f), E(a), k, n, E(p['name']), len(p['photos']), '' if len(p['photos']) == 1 else 's')

    def side(cur):
        items = [('overview', '★', 'Overview · all places', 'Gallery home' if cur != 'overview' else 'You are here', 'overview')] + [(p['slug'], '%d' % k, E(p['name']), p['kind'], '') for k, p in enumerate(GALPLACES, 1)]
        return sidebar('Gallery info', items, cur, (TRIP_REL, 'Read the day-trip guide →'), [(UP + 'gallery/', 'All galleries'), (UP + 'trips/', 'All trips')],
                       'Ayutthaya historical park', '%d places · %d photos · Ayutthaya' % (n, NPHOTOS), 'photo gallery')

    first = GALPLACES[0]['slug']
    ov = '''<div class="view" id="v-overview">
<div class="layout">
<main>
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="%(UP)s">Home</a></li><li><a href="%(UP)sgallery/">Gallery</a></li><li><span aria-current="page">Ayutthaya historical park photos</span></li></ol></nav>
  <header class="hero">
    <span class="eyebrow fade-in">Gallery · Ayutthaya, Thailand</span>
    <h1 class="fade-in">Ayutthaya Historical Park Photos<br><em>one cover per historical place</em></h1>
    <p class="lede fade-in">The historical places of Ayutthaya in photos: the Buddha head in the tree roots, rows of ancient stupas, a giant reclining Buddha and a riverside temple complex. Tap a place to open its full photo set.</p>
    <div class="trip-badges fade-in"><span>✓ Original photos</span><span>✓ No stock, no filters</span><span>✓ %(n)d places</span></div>
  </header>
  <div class="trip-nav-row fade-in"><a href="%(UP)sgallery/">← All galleries</a><a href="#%(first)s">First place →</a></div>
  <div class="trip-meta fade-in"><div>Places<strong>%(n)d</strong></div><div>Photos<strong>%(nph)d</strong></div><div>Where<strong>Ayutthaya</strong></div><div>Guide<strong><a href="%(TRIP_REL)s">Day trip plan</a></strong></div></div>
  <figure class="feature fade-in">
    <img src="%(cover)s" alt="Buddha head entwined in tree roots at Wat Mahathat, Ayutthaya, Thailand" width="1600" height="900" fetchpriority="high" decoding="async">
    <figcaption>Wat Mahathat — the Buddha head in the tree roots.</figcaption>
  </figure>
  <p class="fade-in">Planning the trip? The <a href="%(TRIP_REL)s">Ayutthaya day trip from Bangkok guide</a> has the train, ticket prices, bike rental and the full one-day route.</p>
  <h2 class="fade-in">Historical places in Ayutthaya</h2>
  <div class="cover-grid">%(cards)s  </div>
  <a class="next-place fade-in" href="%(TRIP_REL)s"><span class="next-place-inner"><span class="next-place-thumb"><img src="%(cover)s" alt="Wat Mahathat Buddha head, Ayutthaya" width="160" height="160" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Trip guide</span><span class="next-place-title">Ayutthaya day trip from Bangkok</span><span class="next-place-desc">Train, tickets, bike rental, costs and the 10-stop route in order.</span><span class="next-place-arrow">Read the guide →</span></span></span></a>
</main>
%(side)s
</div>
<div class="bottom-nav-strip fade-in"><a href="%(UP)sgallery/">← All galleries</a><a class="next-link" href="#%(first)s">%(firstname)s →</a></div>
%(langs)s</div>

''' % dict(UP=UP, n=n, nph=NPHOTOS, first=first, firstname=E(GALPLACES[0]['name']), TRIP_REL=TRIP_REL, cover=cover, cards=cards, side=side('overview'), langs=langs)
    views = ''
    for k, p in enumerate(GALPLACES):
        prev = GALPLACES[k - 1] if k > 0 else None
        nxt = GALPLACES[k + 1] if k + 1 < n else None
        grid = ''.join('  <a href="%s" data-lightbox="%s"><img src="%s" alt="%s" width="400" height="300" loading="lazy" decoding="async"></a>\n' % (src(p, f), p['slug'], src(p, f), E(a)) for f, a in p['photos'])
        nxt_card = ('<a class="next-place" href="#%s"><span class="next-place-inner"><span class="next-place-thumb"><img src="%s" alt="%s" width="160" height="160" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Next place</span><span class="next-place-title">%s</span><span class="next-place-arrow">Open →</span></span></span></a>' % (
            nxt['slug'], src(nxt, nxt['photos'][0][0]), E(nxt['photos'][0][1]), E(nxt['name'])) if nxt else
            '<a class="next-place" href="%s"><span class="next-place-inner"><span class="next-place-thumb"><img src="%s" alt="%s" width="160" height="160" loading="lazy" decoding="async"></span><span class="next-place-body"><span class="next-place-kicker">Trip guide</span><span class="next-place-title">Ayutthaya day trip from Bangkok</span><span class="next-place-arrow">Read the guide →</span></span></span></a>' % (TRIP_REL, cover, 'Wat Mahathat Buddha head, Ayutthaya'))
        views += '''<div class="view" id="v-%(slug)s" hidden>
<div class="layout">
<main>
<header class="hero">
  <span class="eyebrow fade-in">Place %(k)d of %(n)d · %(kind)s</span>
  <h2 class="stop-title fade-in">%(name)s<br><em>%(cnt)d photo%(pl)s</em></h2>
  <p class="lede fade-in">%(lead)s</p>
  <div class="trip-badges fade-in"><span>✓ %(entry)s</span><span>✓ %(cnt)d photo%(pl)s</span><span>✓ Original photos</span></div>
</header>
<div class="trip-nav-row fade-in"><a href="#overview">← Overview</a><a href="%(nextlink)s">%(nexttxt)s</a></div>
<div class="trip-meta fade-in"><div>Place<strong>%(k)d of %(n)d</strong></div><div>Type<strong>%(kind)s</strong></div><div>Entry<strong>%(entry)s</strong></div><div>Photos<strong>%(cnt)d</strong></div></div>
<div class="place-grid">
%(grid)s</div>
<p class="fade-in">Details, entry fees and how to get here are in the <a href="%(TRIP_REL)s#%(pid)s">Ayutthaya day trip guide</a>.</p>
%(nxt)s
</main>
%(side)s
</div>
<div class="bottom-nav-strip fade-in"><a href="%(prevlink)s">%(prevtxt)s</a><a class="next-link" href="%(nextlink)s">%(nexttxt)s</a></div>
</div>

''' % dict(slug=p['slug'], k=k + 1, n=n, kind=E(p['kind']), name=E(p['name']), cnt=len(p['photos']), pl='' if len(p['photos']) == 1 else 's', lead=E(p['lead']),
           entry=E(p['entry']), grid=grid, TRIP_REL=TRIP_REL, pid=p['id'], nxt=nxt_card, side=side(p['slug']),
           nextlink='#' + nxt['slug'] if nxt else TRIP_REL, nexttxt=(E(nxt['name']) + ' →') if nxt else 'Day trip guide →',
           prevlink='#' + prev['slug'] if prev else '#overview', prevtxt=('← ' + E(prev['name'])) if prev else '← Overview')
    vl = ['overview'] + [p['slug'] for p in GALPLACES]
    tl = {'overview': title}
    for p in GALPLACES: tl[p['slug']] = '%s · Gallery · Tuk Or Walk' % p['name']
    js = 'var VIEWS=%s;\nvar TITLES=%s;\n' % (json.dumps(vl), json.dumps(tl, ensure_ascii=False))
    tail = re.sub(r'var VIEWS=.*?(?=function show\()', lambda m: js, tail, flags=re.S)
    out = head + ov + views + tail
    wr(GAL_DIR + 'index.html', out)
    return out

if __name__ == '__main__':
    t = trip_page(); g = gallery_page()
    print('trip page %d bytes, gallery page %d bytes, %d places with photos, %d photos' % (len(t), len(g), len(GALPLACES), NPHOTOS))
