#!/usr/bin/env python3
"""Diagrams for the article pages that had no visual. Run from the repo root:
python3 diagrams/build_articles.py

Same rule as build.py: every number and every label below is already on the page
the diagram sits on. Nothing here is invented. Each one ships twice - name.svg at
880 wide and name-narrow.svg at 460 - because an 880-wide diagram scaled into a
phone column renders its labels at about five pixels.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _svgkit import flow, cycle, grid, compare, scorecard, timeline, write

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


def pair(name, lt, left, rt, right, note=None):
    """A two-column comparison, stacked into one column on a phone."""
    w(name, compare(lt, left, rt, right, note=note))
    w(name.replace('.svg', '-narrow.svg'),
      grid([(t, lab) for lab, items in ((lt.upper(), left), (rt.upper(), right))
            for t in items], cols=1, w=NARROW, note=note))


def card(name, headers, rows, note=None, widths=(0.26, 0.52, 0.22)):
    w(name, scorecard(headers, rows, note=note, widths=widths))
    w(name.replace('.svg', '-narrow.svg'),
      grid([(f'{r[0]}: {r[1]}', r[2].replace('✓', '').strip().upper()) for r in rows],
           cols=1, w=NARROW, note=note))


# ---- small business guides --------------------------------------------------

both('booked-solid-four-reasons.svg', [
    ('Cuts the repeat calls you are already taking', 'REASON 1'),
    ('The money already lost is lost quietly', 'REASON 2'),
    ('Being full protects less than being full feels like', 'REASON 3'),
    ('Picks the work, not just more of the work', 'REASON 4'),
], cols=2,
    note='A full schedule is a fact about the current season only.')

pair('profile-vs-website.svg',
     'A Google Business Profile', [
         'Hours, phone, directions, photos',
         'Carries your reviews',
         'Often the first thing a phone shows',
         'Google owns the surface and the rules',
     ],
     'A website you own', [
         'Explains pricing and service area',
         'Shows the work already finished',
         'Pages you keep and control',
         'Answers a stranger at eleven at night',
     ],
     note='Finish the profile first. The two work together rather than one replacing the other.')

card('rented-site-handover.svg',
     ('What', 'What happens when you leave', 'Yours?'), [
         ('Domain', 'Transferred at the registrar’s own cost', '✓ Yours'),
         ('Text, images, logos', 'Handed over', '✓ Yours'),
         ('DNS records', 'Moved, so email keeps working', '✓ Yours'),
         ('Form submissions', 'Exported with the customer list', '✓ Yours'),
         ('Analytics', 'Account access, not a screenshot', '✓ Yours'),
         ('The build and hosting', 'Stays with the provider', 'Not yours'),
     ],
     note='On a rented website you do not own the build. Everything above is the honest trade.')

pair('app-worth-building.svg',
     'Skip the app when', [
         'A customer deals with you twice a year',
         'A website already answers the question',
         'Nobody would keep the icon installed',
     ],
     'An app pays when', [
         'A restaurant somebody visits weekly',
         'A rewards balance worth checking',
         'A schedule a customer looks at often',
     ],
     note='Installation is the question that decides the build, and installation has almost nothing to do with the app itself.')

pair('page-vs-website.svg',
     'A Facebook page', [
         'Free, familiar, already followed',
         'A feed that buries older posts',
         'Rented ground an automated system can suspend',
         'No ranking on your own domain',
     ],
     'A website', [
         'A layout you control',
         'Pages that stay where you put them',
         'Ground nobody can lock you out of',
         'Ranks on a domain that is yours',
     ],
     note='Keep the page, add the site. The page keeps doing the job a page does.')

both('website-build-timeline.svg', [
    ('A site is live the moment the site answers at your domain', 'LIVE'),
    ('Google has to crawl, index and place the pages first', 'FINDABLE'),
    ('For a brand-new domain the wait is weeks, not days', 'WEEKS, NOT DAYS'),
    ('First calls off organic search land around month two or three', 'MONTH 2–3'),
], cols=2,
    note='The launch date and the findable-on-Google date are weeks apart. Conflating the two causes most of the disappointment.')

card('website-cost-parts.svg',
     ('Part of the figure', 'What the part actually covers', 'When'), [
         ('Hosting', 'A small part of any honest monthly number', 'Monthly'),
         ('Maintenance', 'Patches, backups, certificates, uptime monitoring', 'Ongoing'),
         ('Content work', 'Hours changing prices, hours, services and photos', 'Through the year'),
         ('The build', 'Spread across the term when there is no setup fee', 'Up front or spread'),
     ],
     note='Quotes much cheaper than the rest are usually selling hosting alone and calling the quote all four parts.')

both('maintenance-line-items.svg', [
    ('The domain name: small, annual, catastrophic the year a renewal card expires', 'DOMAIN'),
    ('Backups: worth nothing until the single day a backup is worth everything', 'BACKUPS'),
    ('Platform and plugin updates: mostly security patches', 'UPDATES'),
    ('Analytics: free to run, not free to have read by somebody', 'ANALYTICS'),
], cols=2,
    note='The real cost is hours, not dollars. In a small business the somebody doing the maintenance is usually the owner.')

both('update-cadence.svg', [
    ('Quarterly at the outside, monthly is better', 'SOFTWARE'),
    ('The day a price, an hour or a service changes', 'CONTENT'),
    ('Only if you want to gain ground', 'NEW CONTENT'),
], cols=3,
    note='Skip patches long enough and you are not running an old website, you are running a known vulnerability with your logo on the front.')

both('monthly-review-steps.svg', [
    ('Gather the month’s evidence', 'Not only what felt most memorable'),
    ('Evaluate each priority', 'Did the priority get the time, money and decisions'),
    ('Review important decisions', 'Against what was known on the day'),
    ('Identify repeated patterns', 'A pattern deserves a system, not another promise'),
    ('Make the tradeoffs visible', 'Which were chosen, which just happened'),
    ('Decide what should change', 'One change, written down'),
], 'flow', cols=3,
    note='A weekly review and a monthly review look for different things.')

both('weekly-review-steps.svg', [
    ('Gather the evidence', 'Calendar, inbox, invoices, notes'),
    ('Review each priority', 'Ahead, on track, or slipping'),
    ('Examine the decisions', 'What was decided, and on what basis'),
    ('Look for patterns', 'Not isolated bad days'),
    ('Name the conflicts', 'Two priorities pulling against each other'),
    ('Choose the next actions', 'Short enough to still be doing in a year'),
], 'flow', cols=3,
    note='Ten minutes a week. A quarter is really twelve weekly reviews in a row.')

both('decision-journal-entry.svg', [
    ('Record the decision clearly', 'ENTRY 1'),
    ('Connect the decision to a priority', 'ENTRY 2'),
    ('Separate facts from assumptions', 'ENTRY 3'),
    ('List the realistic alternatives', 'ENTRY 4'),
    ('State the tradeoffs and risks', 'ENTRY 5'),
    ('Record the expected outcome', 'ENTRY 6'),
    ('Name a confidence level', 'ENTRY 7'),
    ('Set a review date', 'ENTRY 8'),
], cols=4,
    note='Short enough that you will still be writing entries in a year.')

both('check-in-anatomy.svg', [
    ('Keep the check-in short and fixed', 'LENGTH'),
    ('Run on data, not on memory', 'EVIDENCE'),
    ('End in a decision, or nothing happened', 'OUTCOME'),
    ('Change the ask when silence arrives', 'SILENCE'),
], cols=2,
    note='A status report tells you what happened. A check-in tells you what to do next.')

both('quarterly-priorities-loop.svg', [
    ('Pick three to five', 'More than five is a wish list competing with itself'),
    ('Write each as an outcome', 'A number and a date attached'),
    ('Connect daily decisions', 'Which priority does the commitment serve'),
    ('Check weekly', 'Ahead, on track, or slipping'),
    ('Close the loop and reset', 'Kill a dead priority deliberately'),
], 'cycle',
    note='The single biggest predictor of hitting quarterly goals is whether a short, honest weekly check happens.')

both('priority-triage.svg', [
    ('List the competing demands', 'STEP 1'),
    ('Separate urgent from important', 'STEP 2'),
    ('Examine the cost of neglect', 'STEP 3'),
    ('Name the non-negotiables', 'STEP 4'),
    ('Consider the current season', 'STEP 5'),
    ('Choose a small number', 'STEP 6'),
    ('Test against real decisions', 'STEP 7'),
    ('Agree a conflict rule in advance', 'STEP 8'),
], cols=4,
    note='A priority that changes nothing on the calendar or the budget may not be a priority at all.')

both('calibration-four-steps.svg', [
    ('State your confidence', 'A percentage, written when you decide'),
    ('Record the context', 'What was known at the time'),
    ('Come back and score', 'Did the call work out'),
    ('Look for the pattern', 'By category, not one decision'),
], 'flow', cols=2,
    note='A well-calibrated person says seventy percent and is right roughly seven times in ten.')

both('ai-build-split.svg', [
    ('AI gets you to launch day impressively fast', 'WHAT AI DOES'),
    ('AI has no opinion about the next three years', 'WHAT AI SKIPS'),
    ('Certificates, forms, dependencies, embeds', 'WHAT BREAKS'),
    ('Who is responsible for the site in month seven', 'THE REAL QUESTION'),
], cols=2,
    note='A website is not a thing you make. A website is a thing you keep.')

both('designer-disappeared.svg', [
    ('The domain: the expensive thing to lose', 'HELD HOSTAGE 1'),
    ('The hosting account: recoverable with effort', 'HELD HOSTAGE 2'),
    ('The build itself: the cheap thing to replace', 'HELD HOSTAGE 3'),
], cols=3,
    note='Whose name is the domain registered in, and what does moving the domain cost? A vague answer is the answer.')

pair('builder-vs-managed.svg',
     'A website builder', [
         'You build, you update, you chase',
         'Lowest cash cost, highest time cost',
         'Done is when you stop',
         'When something breaks, you fix it',
     ],
     'A managed website', [
         'Built for you, approved by you',
         'One flat monthly figure',
         'Hosting, monitoring and monthly work included',
         'When something breaks, covered work',
     ],
     note='If you will genuinely tend a website yourself, build the site yourself and keep your money.')

both('site-four-questions.svg', [
    ('Do you do the thing I need?', 'QUESTION 1'),
    ('Do you work where I am?', 'QUESTION 2'),
    ('Can I see the work already done?', 'QUESTION 3'),
    ('How do I reach you, right now?', 'QUESTION 4'),
], cols=2,
    note='A site that answers the four questions above is already better than most competing small business websites.')

both('not-showing-up-checks.svg', [
    ('Search your business name exactly as the name appears on the sign', 'CHECK 1'),
    ('Search what a stranger would type instead', 'CHECK 2'),
    ('Type site:yourdomain.com to see whether the pages are indexed at all', 'CHECK 3'),
    ('Check robots.txt and the Search Console coverage report', 'CHECK 4'),
], cols=2,
    note='Indexed pages mean the problem is ranking. No pages at all means something is blocking the crawl.')

# ---- aquarium guides --------------------------------------------------------

both('compatibility-four-questions.svg', [
    ('Water chemistry', 'Hard and alkaline against soft and acidic'),
    ('Mouth and body size', 'A tankmate that fits in a mouth is food'),
    ('Temperament and territory', 'Two males and nowhere to escape'),
    ('Tank size and distance', 'Most compatibility is really about distance'),
], 'flow', cols=2,
    note='Run every candidate through four questions before the fish goes in the bag.')

both('disease-before-you-treat.svg', [
    ('Photograph the fish', 'A still image alone misleads'),
    ('Read the water', 'Ammonia, nitrite, nitrate, pH'),
    ('Name what changed last week', 'Disease rarely arrives in a stable closed system'),
    ('Then treat, and finish the course', 'One treatment, run to the end'),
], 'flow', cols=2,
    note='What separates the look-alikes is almost always context a photo does not carry.')

card('cloudy-water-types.svg',
     ('The cloud', 'The cause', 'Clears'), [
         ('White or milky', 'A bacterial bloom in a tank still cycling', '✓ Days to 2 weeks'),
         ('Green', 'An algae bloom living on light and nutrients', 'When light drops'),
         ('Brown or yellow', 'Tannins leaching out of new wood', '✓ Over weeks'),
     ],
     note='The fix for cloudy aquarium water depends on the color of the cloud. Treat the wrong one and the tank gets worse.')

both('ammonia-emergency.svg', [
    ('Stop feeding for 24–48 hours', 'Uneaten food and extra waste make a spike worse'),
    ('Boost aeration', 'Ammonia is more toxic when oxygen is low'),
    ('Water change with dechlorinated, matched water', 'Lower the ammonia itself'),
    ('Remove the source', 'Uneaten food, a dead fish, a rotting plant'),
], 'flow', cols=2,
    note='Any detectable ammonia is an emergency. Leave the pH where the fish are already acclimated.')

both('algae-by-type.svg', [
    ('Film and diatoms on a young tank', 'Settles as the biology matures'),
    ('Green hair algae', 'Nutrient control plus manual removal'),
    ('Bubble algae', 'Remove carefully by hand, emerald crabs help'),
    ('Bryopsis', 'Magnesium to around 1600 ppm for several weeks'),
], 'flow', cols=2,
    note='A clean-up crew grazes algae, and grazing does not cure the cause.')

both('alkalinity-stability.svg', [
    ('Test on a schedule', 'Two or three times a week on a stocked reef'),
    ('Read the trend, not one number', 'A single reading says almost nothing'),
    ('Change slowly', 'About 1 dKH per day, slower after a drift'),
    ('Expect demand to grow', 'Consumption scales with coral skeleton'),
], 'flow', cols=2,
    note='The instinct to correct a bad reading immediately causes more tissue loss than the original drift.')

both('bleaching-response.svg', [
    ('Find the swing', 'Temperature, light, alkalinity or salinity'),
    ('Remove the cause', 'A coral cannot survive the cause continuing'),
    ('Hold everything steady', 'No second stress during recovery'),
    ('Give it weeks to months', 'Intact tissue can repopulate the algae'),
], 'flow', cols=2,
    note='Bleaching is the loss of the symbiotic algae, not the death of the animal.')

both('cycle-end-state.svg', [
    ('Ammonia reads zero', 'END STATE 1'),
    ('Nitrite reads zero', 'END STATE 2'),
    ('Nitrate is present', 'END STATE 3'),
    ('On consecutive days, while the tank is still being fed', 'END STATE 4'),
], cols=2,
    note='The usual way a cycle goes wrong is testing once, seeing a clean result, and stocking the same afternoon.')

both('dino-recovery-order.svg', [
    ('Raise nutrients into a low but measurable range', 'ORDER 1'),
    ('Rebuild diversity', 'ORDER 2'),
    ('Only then reduce the population', 'ORDER 3'),
], cols=3,
    note='Reversing the order buys a clear week and then the same problem. Do not add livestock in the middle of an outbreak.')

both('nitrate-control.svg', [
    ('Feed less and feed cleaner', 'WAY 1'),
    ('Export with water changes', 'WAY 2'),
    ('Skim harder', 'WAY 3'),
    ('Grow macroalgae in a refugium', 'WAY 4'),
    ('Carbon dosing, carefully', 'WAY 5'),
    ('Clean detritus traps', 'WAY 6'),
], cols=3,
    note='Bring nitrate down slowly. Bottomed-out nitrate starves corals and can trigger a fresh set of problems.')

card('reef-parameters-quick.svg',
     ('Parameter', 'What the parameter does', 'Test'), [
         ('Salinity', 'Swings stress everything in the tank', 'Weekly'),
         ('Temperature', 'Held boringly consistent', 'Daily'),
         ('Alkalinity', 'Moves fastest of the big three', '2–3× a week'),
         ('Calcium and magnesium', 'Build coral skeleton alongside alkalinity', 'Weekly'),
         ('Nitrate and phosphate', 'Low but never zero: coral food', 'Weekly'),
     ],
     note='Watch the trend, not one reading. Test again before acting on a surprising number.')

both('turtle-essentials.svg', [
    ('Know the adult size first', 'Adult size sets the whole tank'),
    ('Big filtered water', 'Oversized filtration, far more than a fish tank'),
    ('A dry basking dock', 'Around 88–95°F, fully out of the water'),
    ('UVB lighting', 'Replaced every 6–12 months'),
], 'flow', cols=2,
    note='Aquatic turtles swim and feed in water but must haul out to stay healthy.')

both('axolotl-essentials.svg', [
    ('Cold water, 60–64°F', 'Never above about 72–74°F for long'),
    ('No aquarium heater', 'A clip-on fan or a chiller instead'),
    ('A fully cycled tank', 'Ammonia and nitrite matter enormously'),
    ('Fine sand or bare bottom', 'Gravel is an impaction risk'),
], 'flow', cols=2,
    note='Heat is the number one killer of pet axolotls. An axolotl is a salamander, not a fish.')

pair('dwarf-vs-clawed-frog.svg',
     'African Dwarf Frog', [
         'Stays small, around 1.5 inches',
         'Webbed front feet',
         'Calm, warm-water community fish are fine',
     ],
     'African Clawed Frog', [
         'Grows to 4–5 inches or more',
         'Clawed, unwebbed front toes',
         'A species-only animal, never a community tank',
     ],
     note='Before anything else, know which frog you have. Species changes everything about the tank.')

both('planted-triangle.svg', [
    ('Light', 'Too much without the other two feeds algae'),
    ('CO2', 'The lane that decides low-tech or high-tech'),
    ('Nutrients', 'Nitrate and phosphate are plant food, not waste'),
], 'cycle',
    note='Light, CO2 and nutrients are a triangle, and algae shows up when the triangle goes out of balance.')

both('fire-bellied-toad-setup.svg', [
    ('Shallow, clean, dechlorinated water', 'For swimming and soaking'),
    ('A dry land shelf with cover', 'For climbing out onto'),
    ('68–78°F, moderate humidity', 'Plus a secure lid'),
    ('Species-only', 'A mildly toxic skin rules out tankmates'),
], 'flow', cols=2,
    note='A fire-bellied toad is semi-aquatic: neither fully aquatic nor terrestrial.')

both('shrimp-patience.svg', [
    ('Cycle the tank fully', 'STEP 1'),
    ('Let the tank mature a few extra weeks', 'STEP 2'),
    ('Add a small starting colony', 'STEP 3'),
    ('Hold TDS and GH steady for molting', 'STEP 4'),
], cols=2,
    note='The one mistake killing dwarf shrimp is adding shrimp too soon. No copper anywhere near a shrimp tank.')

both('tortoise-essentials.svg', [
    ('Floor space, not a tank', 'A water setup can drown a tortoise'),
    ('A warm basking spot', 'Plus ambient heat across the enclosure'),
    ('UVB lighting', 'Non-negotiable for shell and bone'),
    ('Humidity matched to the species', 'Arid for a Russian, tropical for a red-footed'),
], 'flow', cols=2,
    note='A Sulcata hatchling becomes the third-largest tortoise on earth: 24–30+ inches, 70–150 lb, 70+ years.')

pair('climber-vs-burrower.svg',
     'Tree frogs (climbers)', [
         'A tall, planted vertical terrarium',
         'Branches and foliage to climb',
         'Same-species groups can sometimes work',
     ],
     'Pacman frog (burrower)', [
         'Ground-dwelling ambush predator',
         'Buries into moist substrate',
         'Exactly one per enclosure, always',
     ],
     note='Both are land animals, and both are look-don’t-handle animals.')

# ---- Rent-an-App knowledge base --------------------------------------------

both('chat-agent-questions.svg', [
    ('What are your hours?', 'ASKED CONSTANTLY'),
    ('Do you service my area?', 'ASKED CONSTANTLY'),
    ('How much is a typical job?', 'ASKED CONSTANTLY'),
    ('Can I book for next week?', 'ASKED CONSTANTLY'),
], cols=2,
    note='Most customer questions aren’t hard — just constant.')

pair('app-vs-website-jobs.svg',
     'A website', [
         'Wins strangers searching for you',
         'Found through Google',
         'The front door for new customers',
     ],
     'An app', [
         'Keeps the customers you already have',
         'Lives on a home screen',
         'Push notifications and a rewards balance',
     ],
     note='The website wins strangers; the app keeps customers. Most small businesses want both.')

both('rental-model-steps.svg', [
    ('We build the app', 'Under your business’s own name'),
    ('You approve it', 'Before anything reaches a store'),
    ('We publish and maintain', 'Store listings, OS updates, fixes'),
    ('One flat monthly rate', 'Hosting, updates and support included'),
], 'flow', cols=2,
    note='Businesses already rent almost every other tool on the books: payroll, booking, email, phones.')

card('app-cost-routes.svg',
     ('Route', 'What the route really costs', 'Upkeep'), [
         ('Custom agency build', 'A large upfront bill, then maintenance contracts', 'Billable'),
         ('Freelance developer', 'Cheaper upfront, quality varies widely', 'Yours'),
         ('DIY app builder', 'Low monthly cost, you do the work', 'Yours'),
         ('Rent-an-App', 'A flat monthly rate, build and running included', 'Included'),
     ],
     note='An agency build, a freelance developer and a DIY app builder all share the same catch: the app is only the beginning.')

both('own-payment-account.svg', [
    ('Your Stripe, Square or PayPal account', 'THE ACCOUNT'),
    ('Customers pay you directly', 'THE MONEY'),
    ('AInovations takes no percentage of sales', 'THE CUT'),
    ('Your provider’s standard processing rates', 'THE RATE'),
], cols=2,
    note='When the payment account is yours, the money is yours. The app is just the storefront.')

print('\nDone.')
