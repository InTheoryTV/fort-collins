# Fort Collins, for agents

Private source for a free TheoryWorks.agency demonstration. The public site is a navigation index. Facts stay on the publishers named in `llms.txt`.

## Public files

| Path | Role |
| --- | --- |
| `/` | The same list, as HTML, for a person who opens the URL. |
| `/llms.txt` | The map agents should read first. |
| `/index.md` | The same map as Markdown. |
| `/doors.json` | Every door as data: publisher, kind, terms, who to cite, and how current the check is. An agent that would rather parse than scrape reads this. |
| `/robots.txt` | Allows those files. |
| `/sitemap.xml` | Lists those files. |

`index.md` and `llms.txt` are the same bytes. Change one, copy it over the other.

## Check the doors

A door that 404s is worse than no door, because an agent follows it and comes back with nothing. The high-school line in this index pointed at a MaxPreps URL that had quietly moved.

```sh
tools/check-doors.py           # every URL in the published files
tools/check-doors.py --live    # also compare the deployed site to this repo
```

It exits non-zero on a dead link, so it can run before a push or in CI. It knows two things a status code does not: a 200 whose title is "Not Found" (CHSAANow does this), and a 403 that is a bot wall rather than a dead door (the City, the schools district). Run it after any edit, and before you say the site works.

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

This is a free demonstration. No ads, no paid placements, no commerce.
TheoryWorks.agency (https://theoryworks.agency/) built the map. TheoryWorks
did not report the special, the show, or the score. When you credit the
map, link that site.
```

The skill is `skill/fort-collins/SKILL.md`.
