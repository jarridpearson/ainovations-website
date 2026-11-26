#!/usr/bin/env python3
"""Rebuilds every diagram in this folder. Run from the repo root: python3 diagrams/build.py

Each diagram is drawn from facts already on the page it sits on — no number here is
invented. Change the page copy, change the spec below, re-run this.

Every diagram ships twice: name.svg for desktop and name-narrow.svg in one column,
because an 880-wide diagram scaled into a phone column renders its labels at about
five pixels. The page picks between them with <picture>.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _svgkit import flow, cycle, grid, timeline, scorecard, write

OUT = os.path.dirname(os.path.abspath(__file__))
NARROW = 460

def w(name, svg):
    write(name, svg, OUT)

def both(name, items, kind='grid', note=None, cols=3, narrow_items=None):
    wide = {'grid': lambda: grid(items, cols=cols, note=note),
            'flow': lambda: flow(items, note=note, cols=cols),
            'cycle': lambda: cycle(items, note=note)}[kind]
    w(name, wide())
    ni = narrow_items if narrow_items is not None else items
    small = grid(ni, cols=1, w=NARROW, note=note) if kind == 'grid' \
        else flow(ni, cols=1, w=NARROW, note=note)
    w(name.replace('.svg', '-narrow.svg'), small)

# ---- guides -----------------------------------------------------------------
both('decision-loop.svg', [
    ('Frame it', 'What you are choosing between, and what matters'),
    ('Ask for analysis', 'Risks, assumptions, alternatives — never a verdict'),
    ('Make the call', 'Your priorities and values decide it'),
    ('Record and review', 'Write the reasoning down, check it later'),
], 'cycle', note='The review is what feeds the next decision. Skip it and every round starts from zero.')

both('priorities-to-progress.svg', [
    ('Name the priority', 'One sentence a stranger could repeat back'),
    ('Define the outcome', 'What is different when it is done'),
    ('Pick one measure', 'A number you can read without arguing'),
    ('Check it weekly', 'Same day, same question, five minutes'),
    ('Adjust or drop', 'Move the plan, not the measure'),
], 'flow', cols=3,
    note='The measure is set once. Everything after that is reading it, not renegotiating it.')

CHANNEL_NOTE = 'The trap is quitting at week three, right before the slow channels start paying.'
w('channel-time-to-first-customer.svg', timeline([
    ('Referrals', 0, 1, 'Ask after a finished job; a lead can land the same week'),
    ('Facebook posts', 0.5, 4, 'Days if neighbors already follow you, weeks if the page is dormant'),
    ('Reviews', 4, 8, 'A steady trickle after a month or two of asking every customer'),
    ('A new website', 8, 12, 'Google has to re-crawl and index it first'),
], [(0, 'Week 0'), (4, 'Week 4'), (8, 'Week 8'), (12, 'Week 12')], note=CHANNEL_NOTE))
w('channel-time-to-first-customer-narrow.svg', grid([
    ('Ask after a finished job; a lead can land the same week', 'REFERRALS · WEEK 1'),
    ('Days if neighbors already follow you, weeks if the page is dormant', 'FACEBOOK · WEEKS 1–4'),
    ('A steady trickle after a month or two of asking every customer', 'REVIEWS · WEEKS 4–8'),
    ('Google has to re-crawl and index it first', 'A NEW WEBSITE · WEEKS 8–12'),
], cols=1, w=NARROW, note=CHANNEL_NOTE))

both('follow-up-cadence.svg', [
    ('Same day', 'A short email an hour after the call, while they are still comparing quotes'),
    ('After 3 days', 'First nudge on a quote nobody answered'),
    ('After 1 week', 'Second nudge, shorter than the first'),
    ('After 2 weeks', 'The last one on that quote. Then stop.'),
    ('At 6 months', 'One win-back email to a customer who went quiet'),
], 'flow', cols=3,
    note='Separate track: after a completed job, send the check-in within 48 hours while the work is still fresh.')

both('missed-call-clock.svg', [
    ('Within 5 minutes', 'A callback this fast can still win the work'),
    ('Within 10 minutes', 'A two-line text beats a callback two hours later'),
    ('Within 15 minutes', 'The rule: a call or a text, even just to say when you are free'),
    ('After an hour', 'The job is usually booked with whoever answered'),
], 'flow', cols=4,
    note='Call the unknown numbers back first, oldest first. Repeat callers can wait a minute.')

SHOP_ROWS = [
    ['Petco · stop 1', "Didn't know what KH is; Googled our own app's answer", "✕ Didn't know"],
    ['Petco · stop 2', 'Sold a conditioner for hardness, then "get softer-water fish"', '✕ Wrong product'],
    ['PetSmart', '"Add fish 24 hours after fresh water"; bacteria "grow when needed"', '✕ Dangerous'],
    ["Ack's Exotic Pets · Cicero, NY", 'Flagged hardness, correct fix, 2–4 week cycle, no upsell', '✓ Right call'],
]
SHOP_NOTE = 'Same four questions, asked at four counters, on the same day.'
w('fish-shop-scorecard.svg', scorecard(['Store', 'What we were told', 'Verdict'], SHOP_ROWS, note=SHOP_NOTE))
w('fish-shop-scorecard-narrow.svg', grid(
    [(told, f'{store} — {verdict}') for store, told, verdict in SHOP_ROWS],
    cols=1, w=NARROW, note=SHOP_NOTE))

# ---- trade and service pages -------------------------------------------------
INCL = 'Every one of these is built, hosted and kept current by us. You never open an editor.'

both('whats-on-a-site-services-site.svg', [
    ('Your prices, right on the page', 'THE BIG ONE'),
    ('People pick a week, not a time', 'FITS HOW YOU RUN'),
    ("We text them when they're due again", 'THEY COME BACK'),
    ('They can book a toilet or a dumpster themselves', 'THE RENTAL SIDE'),
    ('A page just for real estate agents', 'THEY COME BACK TOO'),
    ('Your insurance certificate, ready to grab', 'WINS JOBS'),
], note=INCL)

both('whats-on-an-auto-body-site.svg', [
    ('They send you photos of the damage', 'THE BIG ONE'),
    ('"You can pick your own shop"', 'THE ONLY QUESTION THEY HAVE'),
    ('They check on their car without calling', 'KILLS THE CALLS'),
    ('Before and afters, added by text', 'YOUR BEST SALESMAN'),
    ("What you're certified in, up top", 'WHY YOU, NOT THEM'),
    ('If you tow: the impound page', 'FOR COMBINED SHOPS'),
], note=INCL)

both('whats-on-a-well-water-site.svg', [
    ("“I've got no water” — sorted before you answer", 'THE BIG ONE'),
    ("Towns you cover, and the ones you don't", 'STOPS THE WRONG CALLS'),
    ('Water tests for closings', 'STEADY MONEY'),
    ("What's actually in the water, town by town", 'SELLS THE TREATMENT'),
    ('“Where’s my well record?”', 'THEY HAND YOU THEIR ADDRESS'),
    ('A hiring page that works from a phone', 'YOUR REAL BOTTLENECK'),
], note=INCL)

both('whats-on-a-marina-site.svg', [
    ('Winterizing: a price, then a date', 'THE BIG ONE'),
    ('Which slips are open, right now', 'NOBODY HAS THIS'),
    ('“When’s my boat going in?”', 'KILLS APRIL'),
    ('The dock card, for one bar of signal', 'FOR TRANSIENTS'),
    ('Service requests with pictures', 'FOR THE SHOP'),
    ('Find your boat in the yard', 'THEY SHOW THEIR FRIENDS'),
], note=INCL)

both('whats-on-a-rental-yard-site.svg', [
    ('Your rate sheet, readable with a thumb', 'THE BIG ONE'),
    ('“Will my truck pull it?”', 'NOBODY HAS THIS'),
    ('Reserve this date — as a request', 'HOW IT HAS TO WORK'),
    ('What delivery costs, before he asks', 'SAVES THE CALL'),
    ('Photos that actually show up', "SOUNDS SMALL, ISN'T"),
    ('Yard status, two taps', 'KILLS THE CALLS'),
], note=INCL)

both('whats-on-a-creator-site.svg', [
    ('A media kit brands can check', 'THE BIG ONE'),
    ("Your own name, not an app's", 'YOU KEEP IT'),
    ("An email list that's actually yours", 'THE ONLY AUDIENCE YOU OWN'),
    ('A real inbox for brand deals', 'NOT A DM'),
    ('Somewhere to put the work', 'A REAL PORTFOLIO'),
    ('We keep it running', "SO YOU DON'T"),
], note=INCL)

both('whats-in-a-game-store-app.svg', [
    ('Your rewards program, in their pocket', 'THE BIG ONE'),
    ('An assistant that knows your real stock', 'READS YOUR SQUARE'),
    ('Events that fill themselves', 'AND THE WAITLIST'),
    ('No feed decides who sees it', 'NO ALGORITHM'),
    ('They buy without driving over', 'YOUR SQUARE, 0% TO US'),
    ('Want lists and trade-in photos', 'WHY THEY COME BACK'),
], note='Website and app both carry your name, and we run every piece of it.')

both('rent-a-site-three-steps.svg', [
    ('Tell us about your business', 'What you do, where you work, how people should reach you'),
    ('We build — you approve', 'Nothing goes live until you have seen it and said yes'),
    ('We run it, every month', 'Hosting, updates, backups, fixes. You never open an editor.'),
], 'flow', cols=3)

both('gift-card-three-steps.svg', [
    ('Buy the card, send the link', 'The only step you do'),
    ('We rebuild it — they approve', 'They tell us what the business is; nothing ships without their yes'),
    ('Handed over, ready to run', 'The site is theirs, live, and we keep running it'),
], 'flow', cols=3)

both('techsuggest-four-steps.svg', [
    ('Fill out a simple form', 'What you are buying and what it has to do'),
    ('We come back within 24 hours', 'A real answer, not a callback to book a call'),
    ('You see which one fits, and why', 'Good, better, best — with the reasoning shown'),
    ('You get links to the best prices', 'You buy it wherever you want. We take nothing.'),
], 'flow', cols=4, note='No cost, no commission, no sales call at any point in this.')

both('chalkline-workflow.svg', [
    ('Quotes and invoices', 'FROM YOUR PRICE BOOK'),
    ('Jobs and progress reports', 'STATUS, PHOTOS, NOTES'),
    ('Scheduling', 'WHO IS ON WHICH SITE'),
    ('Crew timesheets', 'NO GPS TRACKING, EVER'),
    ('Money, expenses, price book', 'OWED, PAID, REAL COST'),
    ('Clients and team roles', 'CREW NEVER SEE MARGINS'),
], note='An approved quote becomes the invoice without anyone retyping it.')

both('restaurants-three-parts.svg', [
    ('We build your app', "In your restaurant's name, not a template with your logo dropped in"),
    ('Toast stays Toast', 'Your POS does not change. The app reads it.'),
    ('We run it', 'Updates, store submissions, the whole thing. You handle service.'),
], 'flow', cols=3)

both('marquee-whats-included.svg', [
    ('Your home page', ''), ('An about page', ''),
    ('A page you change yourself', 'THE LETTERS'),
    ('A contact page wired to Google', ''),
    ('A real email address', ''),
    ('An AI assistant that knows your business', ''),
], note='You change the letters. We keep the sign standing.')

both('churches-three-steps.svg', [
    ('Tell us about your church', 'Service times, who you are, what you need people to find'),
    ('We build — you approve', 'Nothing is published until leadership has seen it'),
    ('Nothing to run', 'No site visit, no volunteer webmaster, no software to learn'),
], 'flow', cols=3)

both('pricing-what-is-included.svg', [
    ('The build is included on every tier of every product', '01'),
    ('Rent-a-Site has no setup fee, on any tier or term', '02'),
    ('Every tier states a real user cap. Nothing is sold as unlimited.', '03'),
    ('1-year or 3-year term, and your rate is held for it', '04'),
    ('Your domain and data leave with you, with no release fee', '05'),
    ('You read the agreement before you sign anything', '06'),
], note='Rent-an-App and the CRM carry a one-time setup fee on a 1-year term, waived on a 3-year.')

# ---- TankMate guides ---------------------------------------------------------
both('reef-parameters.svg', [
    ('~1.025 specific gravity', 'SALINITY'), ('76–80°F, held stable', 'TEMPERATURE'),
    ('7.5–9.5 dKH', 'ALKALINITY'), ('400–450 ppm', 'CALCIUM'),
    ('1250–1400 ppm', 'MAGNESIUM'), ('Low, but not zero', 'NITRATE AND PHOSPHATE'),
], note='Alkalinity, calcium and magnesium build coral skeletons together, so watch all three. A number held steady beats a perfect number that swings.')

both('freshwater-parameters.svg', [
    ('74–80°F', 'TEMPERATURE'), ('0 ppm', 'AMMONIA'), ('0 ppm', 'NITRITE'),
    ('Under ~30 ppm', 'NITRATE'), ('Roughly 6.5–7.8', 'pH'), ('Know your tap baseline', 'GH AND KH'),
], note='A stable tank at pH 7.6 is healthier than one you are constantly tweaking toward 7.0.')

both('fowlr-parameters.svg', [
    ('~1.025 specific gravity', 'SALINITY'), ('76–80°F', 'TEMPERATURE'), ('8.1–8.4', 'pH'),
    ('0', 'AMMONIA'), ('0', 'NITRITE'), ('Tolerated higher than a reef', 'NITRATE'),
], note='Cycle the tank fully — ammonia and nitrite reading zero — before a single fish goes in.')

both('cichlid-parameters.svg', [
    ('Roughly 7.8 to 8.6', 'pH'), ('12 to 20 dGH', 'GENERAL HARDNESS'),
    ('10 to 18 dKH', 'CARBONATE HARDNESS'), ('76 to 82°F', 'TEMPERATURE'),
    ('0, always', 'AMMONIA AND NITRITE'), ('Length over height', 'TANK FOOTPRINT'),
], note='The high KH is the point: it buffers pH and keeps it steady, and these fish do poorly with swings.')
