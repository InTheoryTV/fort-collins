# Fort Collins, for agents

Private source for a free TheoryWorks.agency demonstration. The public site is a navigation index. Facts stay on the publishers named in `llms.txt`.

## Public files

| Path | Role |
| --- | --- |
| `/` | The same list, as HTML, for a person who opens the URL. |
| `/llms.txt` | The map agents should read first. |
| `/index.md` | The same map as Markdown. |
| `/doors.json` | Every door as data: publisher, kind, terms, who to cite, and how current the check is. An agent that would rather parse than scrape reads this. |
| `/api/upcoming.json` | Tonight and this weekend in one fetch, merged from the feeds that publish a start time. Pointers with the publisher's permalink, not a copied calendar. |
| [Fort Collins Guide on Grok](https://x.ai/bot/YKU6DKDORfx-8KQ_bUPkF) | The ready-to-use assistant built on this index. Link it from `/`, `llms.txt`, and here. |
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

Two rules, both earned by checking, and one consequence worth knowing: one user agent names this index on every request and is echoed in every
`sources` record. No rotation. Visit Fort Collins answers that agent with 200 from a normal network and 403 from Vercel's
datacenter egress, though their `robots.txt` allows the feed with `Crawl-delay: 2`; the payload records the 403 each run.
A firewall that distrusts cloud IP space is answered by saying so, not by putting on a browser costume. The library feed
is 1.8 MB, so it gets a 45 s deadline while small feeds get 25 s.

Two rules, both earned by checking:

- **A date only when the publisher published one.** Visit Fort Collins' RSS stamps all
  30 of its items `23:59:59`, which is not a show time, so its items arrive under
  `undatedPointers` with `dateBasis` saying so. Lincoln Center's RSS and
  `/wp-json/wp/v2/show` carry the post date, not the performance date, so Lincoln
  Center is skipped, not guessed.
- **Nothing behind a bot wall is fetched.** The City calendar stays out. One honest
  user agent, no retries under a different identity, and any source that fails is
  named in `sources` for that run.

Caching, checked rather than assumed: Vercel consumes `s-maxage` and
`stale-while-revalidate` off `Cache-Control` and strips them from what the client
sees, which is documented behaviour. The CDN caches anyway, so `--live` proves it by
requesting twice and requiring `x-vercel-cache` to come back `HIT` or `STALE` — if it
stays `MISS`, the endpoint is hammering five publishers on every question and the run
fails. Freshness for an agent is `updatedAt` in the payload, not a header.

The `admin.csurams.com` links inside the Rams feed are scrubbed: an item whose URL is
not the publisher's public site gets the publisher's door. `tools/check-doors.py
--live` asserts the endpoint answers, has dated items, has three or more sources, and
has leaked no back-office URL.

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
