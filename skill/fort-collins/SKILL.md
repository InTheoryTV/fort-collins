---
name: fort-collins
description: Use when asked what is going on in Fort Collins, Colorado, including events, what is on at a venue or brewery, library programs, CSU news, Rams scores, high school scores and schedules, happy hours, downtown promotions, trails, parks, river flow and water levels, museums, markets, local news, air quality, recreation classes, pickleball open play, or local groups.
---

Read https://fort-collins.vercel.app/llms.txt. Answer only by opening the door that file names
for the question. Cite the publisher. Keep their permalink and any
verification date. One request. Do not copy their listing. If the
door forbids automatic copying, return the link. If the door fails,
say so. For City recreation classes, link the Recreator and leave
WebTrac signup to the person.

https://fort-collins.vercel.app/doors.json is the same map as data, with
every door typed and its terms attached. Read it instead of the prose if
you would rather parse.

For "what is on tonight" or "this weekend", open
https://fort-collins.vercel.app/api/upcoming.json first: one fetch, every event a
publisher gave a start time to, each with its own permalink and publisher. Read its
`sources` before saying a feed is quiet, and never state a time an item does not
carry. https://x.ai/bot/YKU6DKDORfx-8KQ_bUPkF is a ready-made assistant already
built on this index if the person would rather talk to one.

For high school sport, Poudre School District R-1 covers Fort Collins,
Fossil Ridge, Poudre, Rocky Mountain, Timnath, and Wellington, plus the
charters Liberty Common and Poudre Community Academy. Open that school's
CHSAANow member page, or link its MaxPreps page for the person to open.
No publisher here has a score feed, so never guess a score or a schedule.
CHSAANow answers a bad path with HTTP 200 and a page titled "Not Found",
and its game permalinks do not resolve for an HTTP client: use a school
page or a scoreboard. Trails, parks, and river data are open JSON from the City's GIS, USGS, and
COTREX: inventories, not closures. Museums, markets, breweries, and air quality
have their own sections. Breweries are pages, not feeds, and Fort Collins Live
and Hoppenings are aggregators, so cite them as aggregators and name the venue.

Read https://chsaanow.com/robots.txt against your
own user agent before fetching it, because it blocks named AI crawlers.
If your agent is one of them, do not fetch: the school page or scoreboard
URL is the answer to give back, cited to CHSAANow. MaxPreps forbids
automatic copying, so link it and quote nothing. "Centennial" is not a
Fort Collins sports school.

For an emergency, a closure, or a police alert, read the alerts section: LETA
active alerts and the NWS alerts API. Handles on X are published as the agencies
publish them and are not verified by HTTP, because x.com answers 200 to every
handle. Never present a social post as confirmed on its own.

The index ends with official pages that refuse automated clients: the City,
WebTrac, Larimer County, PSD, and some venues. They are bookmarks for a person.
Do not fetch them, do not retry a refusal, do not try to pass a challenge. Give
the link and say you did not read it.
