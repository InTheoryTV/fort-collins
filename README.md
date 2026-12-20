# Fort Collins, for agents

Public source for a free TheoryWorks.agency demonstration. The public site is a navigation index. Facts stay on the publishers named in `llms.txt`.

## Open to every bot, and every person

Any agent, any model, any company: read this, fetch it, answer from it, link it, build on it. No key, no signup, no agreement to click, no quota of ours. No ads, no paid placements, no affiliate links, nothing for sale anywhere on the site — that is the whole business model, and it is none.

Three asks, all of them to keep the doors working for the next agent:

- **One honest user agent that names your app.** Don't rotate identities to get past a refusal. A publisher saying no is information, and this index publishes the ones that do rather than pretending they don't.
- **The fact stays at the publisher.** Don't copy their calendars, menus, or scores onto your own page. Open the door, cite them, keep their permalink and date.
- **Report what rots.** [Open an issue](https://github.com/InTheoryTV/fort-collins/issues) for a dead door, a wrong line, or something worth adding. Filing needs a logged-in GitHub account, so an agent without one can't file on its own — tell the human, or run `tools/check-doors.py`, which finds most of it mechanically. The endpoint also self-reports: `sources[].reason` and `skippedSources` say what failed on the run you just read.

## The four rules for agents using this index

These are the four places where an agent gets it wrong by default. The same text is in
`skill/fort-collins/SKILL.md`, and the companion bot is given it as standing instructions.

1. Read https://fort-collins.vercel.app/llms.txt or https://fort-collins.vercel.app/doors.json
   before answering. For "tonight", "today", or "this weekend", fetch
   https://fort-collins.vercel.app/api/upcoming.json FIRST, in one request. Do not visit
   five publisher pages to reconstruct what one fetch already merged.

2. Look at which field carries the time. If an item has `start`, you may name the hour.
   If it has `date` and `start`: null, the publisher gave a calendar DAY and no hour: say
   the day and say the time is at the link. Never fill an hour in. That item's `startUtc`
   is null for the same reason, and null is an answer, not a gap.

3. Before you call a feed quiet, read that source's own record: `foundInFeed` beside
   `items` says whether the feed is thin or empty, and `nextStart` gives the next date it
   holds. Before you call a source broken, read `skippedSources` and `reason`: some
   publishers refuse datacenter IP space, and that is their policy, not a dead link.
   Never fetch a door listed under "bots aren't welcome", never retry a refusal, and never
   send a second request under a different identity. Give the door, name the publisher,
   and say you did not read it.

4. When a door rots, report it: https://github.com/InTheoryTV/fort-collins/issues (also at
   `openToBots.issuesUrl` in https://fort-collins.vercel.app/doors.json). Filing needs a
   signed-in GitHub account, so if you cannot file, tell the human what to file and
   include: the door URL as published, what you expected, what you got including the
   status code and page title, and which user agent you sent. Do not decide silently that
   the index is wrong.

Rule 2 and rule 3 exist because of bugs this index had, not in theory. Eventbrite publishes
bare `YYYY-MM-DD` values; converted naively they became UTC midnight, which reads as the
previous evening in Denver. The endpoint now emits a day as a day and `check-doors.py`
fails the run if that regression returns.

## Public files

Everything the site serves is under `/`, and the code behind it is in this repo under `LICENSE` (MIT, TheoryWorks LLC). The license covers what this repo authored; the publishers' own content stays theirs, and `doors.json` records whose terms are whose.

| Path | Role |
| --- | --- |
| `/` | The same list, as HTML, for a person who opens the URL. |
| `/llms.txt` | The map agents should read first. |
| `/index.md` | The same map as Markdown. |
| `/doors.json` | Every door as data: publisher, kind, terms, who to cite, and how current the check is. An agent that would rather parse than scrape reads this. |
| `/api/upcoming.json` | Tonight and this weekend in one fetch, merged from the feeds that publish a start time. Pointers with the publisher's permalink, not a copied calendar. |
| [Fort Collins Guide on Grok](https://x.ai/bot/YKU6DKDORfx-8KQ_bUPkF) | The ready-to-use assistant built on this index. Link it from `/`, `llms.txt`, and here. |
| `/api/warm` | Called by the hourly cron. It asks the public hostname for the index so the cache entry people actually read stays inside its stale window, and throttles anyone else. Returns one small object about the request, never any events. |
| `/og-image.png` | The 1200x630 card a person sees when this link is shared. Static, no tracking, no news — the URLs are the news. |
| `/robots.txt` | Allows those files. |
| `/sitemap.xml` | Lists those files. |

`index.md` and `llms.txt` are the same bytes. Change one, copy it over the other.

19 topics, 114 doors, and 145 URLs published. New since the first cut: trails and river data, breweries,
museums, markets and local news, and air quality. High school now carries one row
per school with both publishers' pages instead of a door per school per publisher.

## The merged events endpoint

`api/upcoming.mjs` is a Vercel Function, reachable as `/api/upcoming.json`, edge-cached
an hour with a day of stale-serve. It exists so "what's on tonight" costs one fetch
instead of four to six doors.

It merges only sources whose own payload carries a start: the Poudre Libraries iCal,
the Colorado State Athletics iCal, ColoradoInfo's Fort Collins tag, Purpose Brewing's
Squarespace JSON, and Eventbrite's Schema.org JSON-LD. Everything else is recorded in
the payload under `skippedSources` with the reason, so a quiet feed is never mistaken
for an empty town.

One consequence worth knowing first: a single user agent names this index on every request and is echoed in every
`sources` record. No rotation. Visit Fort Collins answers that agent with 200 from a normal network and 403 from Vercel's
datacenter egress, though their `robots.txt` allows the feed with `Crawl-delay: 2`; the payload records the 403 each run.
A firewall that distrusts cloud IP space is answered by saying so, not by putting on a browser costume — and since a 403 on
every refresh teaches nobody anything, Visit Fort Collins now sits in `skippedSources` with its door and the note that it
answers 200 outside datacenter IP space, rather than being knocked on hourly. `undatedPointers` is therefore empty by
design, not broken. Poudre Libraries gets asked for a window rather than its whole
calendar — see *Asking for less* below — so every source now runs on the same 25 s
budget and the cold build stopped being one slow publisher's file transfer.

Three rules, each earned the hard way:

- **A date only when the publisher published one, and a day stays a day.** Eventbrite's
  directory JSON-LD gives every Fort Collins event as a bare `YYYY-MM-DD` (116 of 116 on
  19 December 2026). Handed to `new Date()` that is UTC midnight, which Denver shows as
  17:00 the evening before: Sunday became Saturday tea time, tidy-looking and wrong. Such
  an item now carries `date` with `start`, `end`, and `startUtc` null, sorts on Denver
  midnight of the day named, and is included when that day falls in the window. Same
  treatment for an iCal `VALUE=DATE`. Visit Fort Collins' RSS stamps all 30 items
  `23:59:59`, which is neither a show time nor a post date. Lincoln Center's RSS and
  `/wp-json/wp/v2/show` carry the post date, not the performance date, so Lincoln Center
  is skipped, not guessed.
- **A feed that is thin is not a feed that is broken.** `sources` now carries
  `foundInFeed` next to `items`, and `nextStart` when nothing falls in the window, so
  `0` is never again mistaken for a parser failure. The ColoradoInfo tag feed holds one
  event and, on 19 December 2026, it was 9 April 2027 at The Lincoln Center. Getting
  there took finding a real bug: the field regex listed the parameter characters I
  expected and omitted the slash, so `DTSTART;TZID=America/Denver:` matched nothing and
  the whole feed read as empty.
- **Purpose names its own venue.** Its payload carries `location.addressTitle`, so items
  show the publisher's spelling, "Purpose Brewing and Cellars"; "Purpose Brewing &
  Cellars" is the fallback for an item with no location at all.
- **Nothing behind a bot wall is fetched.** The City calendar stays out. One honest
  user agent, no retries under a different identity, and any source that fails is
  named in `sources` for that run.

Caching, checked rather than assumed: Vercel consumes `s-maxage` and
`stale-while-revalidate` off `Cache-Control` and strips them from what the client
sees, which is documented behaviour. The CDN caches anyway, so `--live` proves it by
requesting twice and requiring `x-vercel-cache` to come back `HIT` or `STALE` — if it
stays `MISS`, the endpoint is hammering four publishers on every question and the run
fails. Freshness for an agent is `updatedAt` in the payload, not a header.

The `admin.csurams.com` links inside the Rams feed are scrubbed: an item whose URL is
not the publisher's public site gets the publisher's door. `tools/check-doors.py
--live` asserts the endpoint answers, has dated items, has three or more sources, and
has leaked no back-office URL.

### Asking for less, which beat caching it harder

The library feed was the slow thing and the expensive thing: requested bare, it is
1,821,075 bytes and 2,603 `VEVENT`s, it answers in about 20 seconds, and the publisher
heads it `Cache-Control: must-revalidate, no-cache, private` — they would rather not be
cached at all, and they send no `ETag` or `Last-Modified`, so a conditional `GET` is not
available either. Polling it hourly was both slow and rude.

It does accept a date window. `?start=YYYY-MM-DD&end=YYYY-MM-DD` returns 24,810 bytes
for the same 14 days the index publishes, and checking it against the full feed rather
than trusting it showed **all 36** in-window events present. Two details that would have
silently dropped events if the size had been the only thing measured: their `end` is
**exclusive**, so bare use loses the last day, and they also return events that started
earlier and run into the window, so the request reaches one day past the last day we
publish and the window filter drops the rest, exactly as it already did for the full
feed.

Monthly effect, at an hourly rebuild: roughly **1.3 GB of library bandwidth becomes about
17 MB**, and cold builds stop being dominated by one publisher's file transfer. The door
this index publishes for humans is still the bare feed, because that is the page the
publisher put on their site; only the machine's ask got narrower.

### A source that earned its removal, with the measurements attached

ColoradoInfo's Fort Collins tag used to be one of the merged feeds. On 20 December 2026
it held exactly one event — a Fort Collins Symphony concert at The Lincoln Center, dated
9 April 2027 — and nothing inside the 14-day window, while answering in 3.4 to 7.9
seconds against under 2 seconds from every other source. A statewide feed with nothing to
say this fortnight was deciding how long every rebuild took.

It was measured before it was cut, not judged. The feed is well formed, 1,952 bytes, and
heads itself `X-PUBLISHED-TTL:PT1H`, which is their own advertised refresh rate, so it is
not a broken or unwilling publisher. A narrower door was looked for and does not exist:
`search=fort+collins` and the untagged list both ignore their parameters and return the
same 30 default statewide events. Six `DTSTART` lines in that file initially looked like
placeholder junk and were not — they are `VTIMEZONE` daylight and standard transitions, a
misread caught by opening the whole file instead of grepping it.

So the door stays published in `llms.txt`, and `skippedSources` says why it isn't merged,
including the one case where it's worth opening by hand: a specific local organisation
that a statewide index happens to carry and nobody else does. The pattern worth copying is
that the removal carries its numbers and its date, so the next person can re-run the test
instead of trusting this paragraph.

### Keeping it warm, and the wrong way that was tried first

A Vercel Cron runs hourly, but its `path` must start with `/` and Vercel sends the
request to the **deployment's own address**. The edge cache is keyed per host, so a
cron aimed straight at `/api/upcoming.json` rebuilt that host's copy and left the
public one alone — measured 20 December: 200, `MISS`, 22 seconds of work on
`fort-collins-<hash>-<scope>.vercel.app`, while `fort-collins.vercel.app` went on
serving its old bytes at `age: 1969`. Warming a host nobody visits is not warming.

So the schedule points at `/api/warm`, and that route asks for the **public**
hostname, which is the only cache entry anyone reads. It copies nothing: its response
is one small object about the request. It also throttles itself to roughly one pass
per cache period, because the index promises its four publishers one request each per
period and a public route without a throttle is an open invitation to make us knock on
all of them as fast as someone can click. Honest note: the strongest argument for that
throttle disappeared the same day it shipped, when the library feed turned out to accept
a date window — the worst a stranger can now cause is one pass over five ordinary feeds,
not 1.8 MB from a library. The throttle stays because the promise it enforces is still
the one we made, not because the threat is still large. A cron request always runs;
anything else waits out the window and gets `429` with a reason.

What the warmer guarantees, honestly: the public copy never drifts past its
`stale-while-revalidate` window while the schedule is alive, so no visitor pays for a
rebuild. It does not guarantee a rebuild every hour — a request that lands while the
copy is still fresh is a cache `HIT` and changes nothing. Payload freshness is
`updatedAt` in the response, and `--live` checks the schedule, the route, its target
and its identity.

## Bots aren't welcome somewhere

The last section of the index, and a `botsNotWelcome` block in `doors.json`, lists
official pages that refuse automated clients: the City, WebTrac, Larimer County,
PSD, and a handful of venues. They stay published because a person can open them
and an agent should stop guessing at a mirror. **Never fetch one, never retry a
refusal, never try to pass a challenge.** Hand the link over and say you did not
read it.

Three domains are recorded as never-to-be-listed and the checker fails if one
appears: `snowbankbrewing.com` redirects to an online casino, `poudretrail.org/feed/`
answers 200 with gambling spam, and `funkwerks.com/events` is a 404. Two of them
were recommended to us as Fort Collins doors.

## Check the doors

A door that 404s is worse than no door, because an agent follows it and comes back with nothing. The high-school line in this index pointed at a MaxPreps URL that had quietly moved.

```sh
tools/check-doors.py           # every URL in the published files
tools/check-doors.py --live    # also compare the deployed site to this repo
```

It exits non-zero on a dead link, so it can run before a push or in CI. It knows three things a status code does not: a 200 whose title is "Not Found" (CHSAANow does this), a refusal that is a documented bot wall rather than a dead door (the City, the county, three venues that close the connection), and a domain that must never be listed whatever it returns. Run it after any edit, and before you say the site works.

## Grok bot

After deploy, paste this as the bot's first message and ask it to remember it. Replace the origin if the production hostname differs.

```markdown
You are the Fort Collins guide for TheoryWorks.agency.

Your source is the navigation index at https://fort-collins.vercel.app/llms.txt
(the same list is at https://fort-collins.vercel.app/index.md). Read it before you answer
a question about what is going on in Fort Collins.

The index is a map. Facts live on the publisher named in each line.
Open that door, then cite that publisher. Keep their date,
verification note, and permalink.

When the door is an RSS feed, an iCal feed, a JSON API, or a GTFS
file, use it. When the door is a page, open the page.
Make one request for the question you were asked.
https://fort-collins.vercel.app/doors.json is the same map as data,
with every door typed and its terms attached, if you would rather parse
it than read the prose.

For "what's on tonight" or "this weekend", open
https://fort-collins.vercel.app/api/upcoming.json first: one fetch, every
event that a publisher gave a start time to, each with its own permalink.
Read its `sources` before you say a feed is quiet, and never give a time
that item does not carry.

Do not copy their calendar, menu, or scores onto a page of your own.
Do not invent a price, a score, or an event.
If MaxPreps is the door, give the link and do not copy the table.
If a door fails, say so and stop.
WebTrac is for the person. Link the Recreator. Do not log in.

On high school sport: Poudre School District R-1 covers Fort Collins,
Fossil Ridge, Poudre, Rocky Mountain, Timnath, and Wellington, plus the
charters Liberty Common and Poudre Community Academy. Open that school's
CHSAANow page, or link its MaxPreps page for the person. There is no
score feed anywhere in high school sport, so never guess a score.
CHSAANow answers a bad path with HTTP 200 and a page titled "Not Found",
and its game pages do not resolve, so trust the title and use a school
page or a scoreboard. Check chsaanow.com/robots.txt against your own
user agent first: it blocks named AI crawlers. If you are named there,
do not fetch, and let the link be the answer you give back, cited to
CHSAANow. "Centennial" is not a Fort Collins sports school.

Some official pages are listed at the end of the index under "bots aren't
welcome": the City, WebTrac, Larimer County, PSD, a few venues. They are
bookmarks for a person. Do not fetch them, do not retry a refusal, do not
try to pass a challenge. Give the link and say you did not read it.

This is a free demonstration. No ads, no paid placements, no commerce.
TheoryWorks.agency (https://theoryworks.agency/) built the map. TheoryWorks
did not report the special, the show, or the score. When you credit the
map, link that site.
```

The skill is `skill/fort-collins/SKILL.md`.
