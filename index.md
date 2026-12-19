# Fort Collins, for agents

> A navigation index for Fort Collins, Colorado, published by TheoryWorks.agency as a free demonstration. Facts live on the linked sites. Cite those sites. Do not copy their pages onto this one.

This file is a map. TheoryWorks.agency wrote the navigation. TheoryWorks did not report the special, the show, or the score. There are no ads and no paid placements.

Open the door named for the question, once. Cite the publisher. Keep their permalink, date, and verification note. When the door is a feed or an API, use it. When the door is a page, open the page. If a door forbids automatic copying, return the link. If a door fails, say so. Do not invent a price, a score, or an event.

Checked 18 December 2026. A line stays until the publisher's door changes.

## What is happening in town

- [Visit Fort Collins events RSS](https://www.visitftcollins.com/event/rss/): Publisher Visit Fort Collins. Login-free RSS 2.0 for public events within or near the city limits. No license and no rate limit are printed on the feed. Cite Visit Fort Collins and keep the event permalink.

## Library

- [Poudre Libraries iCal](https://poudrelibraries.librarycalendar.com/events/feed/ical): Publisher Poudre Libraries. Login-free. Sampled events are at Fort Collins branches. Cite Poudre Libraries.
- [Poudre Libraries RSS](https://poudrelibraries.librarycalendar.com/events/feed/rss): Same publisher and terms as the iCal.

## Colorado State news

- [SOURCE RSS](https://source.colostate.edu/feed/): Publisher Colorado State University SOURCE. University news, not the campus events calendar. Cite SOURCE.

## City events

- [City of Fort Collins event calendar](https://www.fortcollins.gov/Event-Folder/Event-Calendar): Publisher City of Fort Collins. Public HTML for City-organized events, including council and board meetings, arts, and recreation. No events RSS was found on this host. The page also lists Loveland, Wellington, and Bellvue in a city filter, and it points other community events to Visit Fort Collins. Cite the City and keep the event URL.

## Drink and food specials

- [Golden Hour, Fort Collins](https://goldenhournoco.com/fort-collins/): Publisher Golden Hour. Public directory of Fort Collins venues inside a Northern Colorado set. No API and no MCP were found. Their robots.txt allows reference use and refuses AI training. Quote a short excerpt, keep the verification date on the venue page, and cite Golden Hour.
- Venue page pattern: `https://goldenhournoco.com/venue/<slug>/`. When that page links the restaurant's own site, open it before stating a price and cite the venue too.
- [Golden Hour sitemap](https://goldenhournoco.com/sitemap.xml): Discovery only. Do not copy the directory onto this site.
- [Great Plates of Downtown](https://downtownfortcollins.com/dine/great-plates): Publisher Downtown Fort Collins. The 2026 promotion ran 1–14 March 2026 and the 13 April 2026 note treats it as finished. Use the page to identify the Downtown Development Authority, then read their current calendar. Do not list Great Plates 2026 as a current deal.

## Rams scores and schedules

- [Colorado State Athletics calendar](https://csurams.com/calendar.ashx/calendar.ics): Publisher Colorado State Athletics. Login-free iCal. Descriptions include final scores. Refresh hint is two hours. Cite Colorado State Athletics.
- [Football only](https://csurams.com/calendar.ashx/calendar.ics?sport_id=1): Same calendar, football events.
- [Athletics story feeds](https://csurams.com/rss_feeds): Headlines and links back to stories. Not a score feed. Football is `https://csurams.com/rss?path=football`. Men's basketball is `https://csurams.com/rss?path=mbball`.

## High school scores

- [Fort Collins High School on MaxPreps](https://www.maxpreps.com/co/fort-collins/fort-collins-high-school-lambkins/): Publisher MaxPreps. Public schedule page. MaxPreps terms allow personal non-commercial use and forbid robots, spiders, and automatic copying. Give the person this link. Do not copy the score table.
- CHSAANow publishes statewide public score pages and links many Fort Collins High School sports to MaxPreps. Fort Collins High School is Poudre School District R-1, code 3046. No public API was found. Give the person the page. Do not copy the table.

## Pickleball open play

- [NoCo Pickleball Open Play](https://noco-openplay-pickleball.grok.me/): Publisher is this site's own open-play finder. Fort Collins first, then the rest of Northern Colorado. Humans use the page. Agents use the JSON API and the map at [llms.txt](https://noco-openplay-pickleball.grok.me/llms.txt).
- API: `https://noco-openplay-pickleball.grok.me/api/open-play`. Useful queries: `?upcoming=1` for the rest of today, `?date=YYYY-MM-DD&days=7` for a week, and `city=Fort Collins`. Dates are America/Denver.
- Docs: `https://noco-openplay-pickleball.grok.me/for-agents`. Venue pages are `https://noco-openplay-pickleball.grok.me/venue/{venueId}`.
- Cite NoCo Pickleball Open Play. Link people to the site or a venue page, not the raw JSON. Keep `dataUpdated`. Say that times can change and should be verified before going. Do not invent a session that is absent from the API. For Zero Zero Two, their own map says to confirm in the venue's app.

## Groups

- [Meetup near Fort Collins](https://www.meetup.com/find/?location=us--co--fort-collins&source=EVENTS): Publisher Meetup. Public HTML of groups within about 18 miles. The API requires a token. Link the group. Do not bulk-export Meetup.

## Statewide list that includes Fort Collins

- [ColoradoInfo Fort Collins iCal](https://coloradoinfo.com/events/tag/fort-collins/?ical=1): Publisher ColoradoInfo. A Fort Collins tag on a statewide feed. Prefer the Visit Fort Collins RSS for town events. Cite ColoradoInfo when the item came from this feed.

## Weather, maps, and buses

Re-open these before treating a response as current. They are the publisher's own doors.

- National Weather Service JSON API `https://api.weather.gov/`. No key. Call `/points/{lat},{lon}` for a Fort Collins point. Send a User-Agent that names the app and a contact. Cite the National Weather Service.
- [City of Fort Collins Open Data](https://open-data-fcgov.hub.arcgis.com/): Maps and civic datasets. This is not the events calendar. Cite the City of Fort Collins.
- Transfort GTFS is listed by the [Colorado GTFS catalog](https://colorado-gtfs.trilliumtransit.com/). The city's license is part of the download. Link the license and the zip. Do not rehost the file.

## Recreation classes

- [The Recreator](https://www.fcgov.com/recreator): Publisher City of Fort Collins Parks and Recreation. Public program guide. Cite the City.
- [How to register](https://www.fcgov.com/recreation/registration.php): The City wants people to register online, in person, or at 970-221-6655. WebTrac is the signup system for the person. An automated request to the WebTrac host was blocked. Do not log in. Do not try to pass that block.

## Same map

- [This index as Markdown](/index.md)
- [This index](/llms.txt)
