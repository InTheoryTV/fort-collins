# Fort Collins, for agents

> A navigation index for Fort Collins, Colorado, published by TheoryWorks.agency as a free demonstration. Facts live on the linked sites. Cite those sites. Do not copy their pages onto this one.

This file is a map. [TheoryWorks.agency](https://theoryworks.agency/) wrote the navigation. TheoryWorks did not report the special, the show, or the score. There are no ads and no paid placements.

Open the door named for the question, once. Cite the publisher. Keep their permalink, date, and verification note. When the door is a feed or an API, use it. When the door is a page, open the page. If a door forbids automatic copying, return the link. If a door fails, say so. Do not invent a price, a score, or an event.

Checked 18 December 2026. A line stays until the publisher's door changes.

The same map as one machine-readable file, with every door typed and its terms attached: [doors.json](/doors.json).

## What is happening in town

- [Visit Fort Collins events RSS](https://www.visitftcollins.com/event/rss/): Publisher Visit Fort Collins. Login-free RSS 2.0 for public events within or near the city limits. No license and no rate limit are printed on the feed. Cite Visit Fort Collins and keep the event permalink.
- Two limits on that feed. It carries the 30 newest listings, verified 18 December 2026, so an event further out is not absent from town, it is off the end of the feed. And a Visit Fort Collins event page shows the *next* showing: on a Friday evening a weekend show displays Friday's time. Confirm Saturday and Sunday times on the organiser's own page.
- A venue's own calendar is the better door for tonight. They are pages, not feeds, and all of them are server-rendered:
  - [The Lincoln Center shows and tickets](https://www.lctix.com/shows-tickets/): Publisher The Lincoln Center. The current season with dates. Its RSS at `/shows-tickets/feed/` and its JSON at `/wp-json/wp/v2/show` both return only the 10 most recent posts, and in both the date is when the post was written, not when the show is. Read the page. Cite The Lincoln Center.
  - [Aggie Theatre schedule](https://www.z2ent.com/venues-we-book/aggie-theatre): Publisher Z2 Entertainment. Aggie-only dates, times, and sold-out or low-ticket flags. `z2ent.com/events` mixes in the company's other rooms, Fox Theatre among them, so ask for this page. Cite Z2 Entertainment, Aggie Theatre.
  - [The Lyric now playing](https://www.lyriccinema.com/now-playing/) and [community events](https://www.lyriccinema.com/community-events/): Publisher The Lyric. Dated showtimes and events. The Lyric homepage is a JavaScript shell of about 9 KB and carries nothing, so use these paths, not the root. Cite The Lyric.
  - [The Comedy Fort events](https://www.comedyfortcollins.com/events/): Publisher The Comedy Fort. Dated schedule, 21 and over. Cite The Comedy Fort.
  - [Downtown Fort Collins 2026 Holiday Hub](https://downtownfortcollins.com/play/2026-holiday-hub): Publisher Downtown Fort Collins. Seasonal hub, dated, in the HTML. Their `/play/calendar` and `/do` are JavaScript shells: an HTTP client gets the page chrome and no events, so never report an empty calendar as no events. Cite Downtown Fort Collins.

## Library

- [Poudre Libraries iCal](https://poudrelibraries.librarycalendar.com/events/feed/ical): Publisher Poudre Libraries. Login-free. Sampled events are at Fort Collins branches. Cite Poudre Libraries.
- [Poudre Libraries RSS](https://poudrelibraries.librarycalendar.com/events/feed/rss): Same publisher and terms as the iCal. Both are big and slow: on 18 December 2026 the RSS streamed about 4.3 MB and roughly 2,600 items in 20 seconds, the iCal about 1.8 MB. Prefer the iCal, and read only what you need rather than treating a slow response as a failed one.

## Colorado State news

- [SOURCE RSS](https://source.colostate.edu/feed/): Publisher Colorado State University SOURCE. University news, not the campus events calendar. Cite SOURCE.

## City events

- [City of Fort Collins event calendar](https://www.fortcollins.gov/Events/Event-Calendar): Publisher City of Fort Collins. City-organized events only: Council and boards and commissions, arts and culture, recreation, natural areas. The page sends other community events to Visit Fort Collins and volunteer work to the Engage calendar. No events RSS was found on this host. Cite the City and keep the event URL.
- The City moved its whole site. The path this index carried until 18 December 2026, `/Event-Folder/Event-Calendar`, is the pre-move path, and `fcgov.com` addresses now 301 to `fortcollins.gov`. Re-resolve a City page from [fortcollins.gov](https://www.fortcollins.gov/) or [the activities index](https://www.fortcollins.gov/Activities/Sign-Up-for-Classes-and-Events) rather than from a remembered path.
- Every `fortcollins.gov` page refuses an automated request with Akamai 403 Access Denied, including the calendar above, so a person's browser is the client here. The pages named in this index were confirmed alive on 18 December 2026 from the publisher's own indexed copies. Do not try to pass that block.

## Drink and food specials

- [Golden Hour, Fort Collins](https://goldenhournoco.com/fort-collins/): Publisher Golden Hour. Public directory of Fort Collins venues inside a Northern Colorado set. No API and no MCP were found. Their robots.txt prints `Content-Signal: search=yes,ai-train=no,use=reference` and disallows 32 named crawlers, among them GPTBot, ClaudeBot, CCBot, Google-Extended, anthropic-ai, and Claude-Web. For `User-agent: *` only `/thanks.html` is disallowed and there is no crawl-delay. Reference use is invited and training is refused, so quote short. Keep the verification date on the venue page, and cite Golden Hour. Each listing carries Golden Hour's own verification date, so for a Fort Collins happy hour they are the publisher of record: answer from the listing and keep its date. Open the venue's own site only when you are about to call a price current, or when the listing has no date.
- Venue page pattern: `https://goldenhournoco.com/venue/<slug>/`. When that page links the restaurant's own site, open it before stating a price and cite the venue too.
- [Golden Hour sitemap](https://goldenhournoco.com/sitemap.xml): Discovery only. Do not copy the directory onto this site.
- [Great Plates of Downtown](https://downtownfortcollins.com/dine/great-plates): Publisher Downtown Fort Collins. The 2026 promotion ran 1–14 March 2026 and the 13 April 2026 note treats it as finished. Use the page to identify the Downtown Development Authority, then read their current calendar. Do not list Great Plates 2026 as a current deal. It is a seasonal March promotion, not a standing door.

## Rams scores and schedules

- [Colorado State Athletics calendar](https://csurams.com/calendar.ashx/calendar.ics): Publisher Colorado State Athletics. Login-free iCal. Descriptions include final scores. Refresh hint is two hours. Cite Colorado State Athletics. **The published feed is full of back-office URLs**: 378 lines pointed at `admin.csurams.com/calendar.aspx?game_id=...` on 18 December 2026. Those are the athletics department's own screens. Never return one to a person and never cite one. Point at `csurams.com`, and for tickets [csurams.evenue.net](https://csurams.evenue.net/).
- [Football only](https://csurams.com/calendar.ashx/calendar.ics?sport_id=1): Same calendar, football events.
- [Athletics story feeds](https://csurams.com/rss_feeds): Headlines and links back to stories. Not a score feed. Football is `https://csurams.com/rss?path=football`. Men's basketball is `https://csurams.com/rss?path=mbball`.

## High school sports

Fort Collins high schools are in Poudre School District (R-1) and compete under CHSAA. PSD's own page names six comprehensive high schools: Fort Collins, Fossil Ridge, Poudre, and Rocky Mountain inside the city, plus Timnath and Wellington in the neighbouring towns the district serves. Two charters also field teams, Liberty Common and Poudre Community Academy. None of these publishers offers a feed an agent may read. No RSS, iCal, or JSON API was found on CHSAANow, MaxPreps, or the district. Give the person the page. Do not copy a score table.

- CHSAANow member school page, one per school. Publisher CHSAANow, the state association's site. Public HTML, no login. Each page lists the school's sports and links each sport to a MaxPreps schedule. All six were read on 18 December 2026 and print the city as Fort Collins, Colorado: [Fort Collins](https://chsaanow.com/schools/fort-collins), [Poudre](https://chsaanow.com/schools/poudre), [Fossil Ridge](https://chsaanow.com/schools/fossil-ridge), [Rocky Mountain](https://chsaanow.com/schools/rocky-mountain), [Poudre Community Academy](https://chsaanow.com/schools/poudre-community-academy), [Liberty Common](https://chsaanow.com/schools/liberty-common). The statewide directory is [CHSAA Member Schools](https://chsaanow.com/schools). Cite CHSAANow.
- CHSAANow terms. `robots.txt` allows `User-agent: *` and disallows `/preview/`, `/programs/`, `/history/champions/individual/totals/repeat/`, and any dated scoreboard (`/*scoreboard?*day=`). It sets `Disallow: /` for 34 named crawlers, among them GPTBot, ChatGPT-User, OAI-SearchBot, ClaudeBot, anthropic-ai, Claude-Web, Google-Extended, Applebot-Extended, Bytespider, CCBot, Amazonbot, PerplexityBot, and AhrefsBot. Check your own user agent against `https://chsaanow.com/robots.txt` before you fetch; the exact list is on `robotsPolicies` in [doors.json](/doors.json). If your agent is named there, do not fetch. The link is still the full answer: name the school page or the scoreboard, cite CHSAANow, and whoever asked knows where to look.
- CHSAANow scoreboard. Publisher CHSAANow. Scores for the season in progress: [football](https://chsaanow.com/sports/football/scoreboard), [boys basketball](https://chsaanow.com/sports/boys-basketball/scoreboard), [girls basketball](https://chsaanow.com/sports/girls-basketball/scoreboard). The same sport slug works for a sport page, `/sports/<sport>`, listed at [CHSAANow sports](https://chsaanow.com/sports); basketball is split into `boys-basketball` and `girls-basketball`. Use the undated scoreboard, not `?day=`, which the file disallows. Cite CHSAANow.
- Game permalinks do not hold. CHSAANow answers an unknown path with HTTP 200 and a page titled "Not Found", and on 18 December 2026 its game pages did that even when the URL came from CHSAANow's own sitemap and its own sport pages. Do not send anyone to a game URL you did not open this minute. Prefer the school page or the scoreboard, which do render, and read the title rather than the status code.
- MaxPreps school pages. Publisher MaxPreps. Public schedule, roster, and stat pages. Terms allow personal non-commercial use and forbid robots, spiders, scrapers, and any automatic copying, with no numeric rate limit printed. Give the person the link. Do not copy the table. [Fort Collins Lambkins](https://www.maxpreps.com/co/fort-collins/fort-collins-lambkins/), [Poudre Impalas](https://www.maxpreps.com/co/fort-collins/poudre-impalas/), [Rocky Mountain Lobos](https://www.maxpreps.com/co/fort-collins/rocky-mountain-lobos/), [Fossil Ridge SaberCats](https://www.maxpreps.com/co/fort-collins/fossil-ridge-sabercats/), [Liberty Common Eagles](https://www.maxpreps.com/co/fort-collins/liberty-common-eagles/), [Timnath Cubs](https://www.maxpreps.com/co/timnath/timnath-cubs/), [Wellington Eagles](https://www.maxpreps.com/co/wellington/wellington-eagles/).
- A MaxPreps sport page is `.../<school>/<sport>/` and its schedule `.../<school>/<sport>/schedule/`, for example [Fort Collins basketball schedule](https://www.maxpreps.com/co/fort-collins/fort-collins-lambkins/basketball/schedule/).
- MaxPreps slugs change without notice. The path this index used until 18 December 2026, `/co/fort-collins/fort-collins-high-school-lambkins/`, now returns 404, and the slug for Poudre is `poudre-impalas`, not the Powderpuffs nickname the school's spirit events use. Re-resolve a slug from the publisher's Colorado directory instead of a remembered string: [Colorado football school pages](https://www.maxpreps.com/co/football/schools/) and [Colorado basketball school pages](https://www.maxpreps.com/co/basketball/schools/) list every school page in that sport with its city under each name. Cite MaxPreps.
- Poudre School District athletics. Publisher Poudre School District. [High School Athletics](https://www.psdschools.org/programs-services/athletics/high-school-athletics) gives the sports, the fees, and the athletic director and phone number for each school. Registration is through the school. An automated request to `psdschools.org` returns a Cloudflare "Just a moment..." challenge while a person's browser opens the page, so link it for the person. Do not try to pass that challenge. Do not link `psdathletics.org`: PSD is retiring that site and it does not complete a TLS handshake. Cite Poudre School District.
- Two traps. `schools.chsaa.org` is a sign-in wall, not a public door. MaxPreps paths containing `/local/`, including the `local/team/schedule.aspx?schoolid=` links CHSAANow prints on its school pages, are disallowed to every crawler by MaxPreps `robots.txt`, so use the school page instead. And "Centennial" is not a Fort Collins sports school: MaxPreps and CHSAANow carry Centennial pages for San Luis, for Pueblo, and for schools in the city of Centennial south of Denver, while PSD's Centennial High School in Fort Collins is an alternative campus with no CHSAA member page and no MaxPreps page.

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

- National Weather Service JSON API `https://api.weather.gov/`. No key. Send a User-Agent that names the app and a contact. Start at a Fort Collins point, [points/40.5853,-105.0844](https://api.weather.gov/points/40.5853,-105.0844), which returns the grid and the forecast URL for that point, on 18 December 2026 grid `BOU` 63,100 at `https://api.weather.gov/gridpoints/BOU/63,100/forecast`. Station observations for Fort Collins-Loveland Municipal Airport: [stations/KFNL/observations/latest](https://api.weather.gov/stations/KFNL/observations/latest). Take the grid from the `/points` response rather than hard-coding it, and do not proxy a high volume of forecasts through this demo. Cite the National Weather Service.
- [City of Fort Collins Open Data](https://open-data-fcgov.hub.arcgis.com/): Maps and civic datasets. This is not the events calendar. Cite the City of Fort Collins.
- [Active alerts for Fort Collins](https://api.weather.gov/alerts/active?point=40.5853,-105.0844): Publisher National Weather Service. No key. An empty feature collection means nothing is active, which is the normal answer; say that rather than hunting for a reason.
- Transfort GTFS is listed by the [Colorado GTFS catalog](https://colorado-gtfs.trilliumtransit.com/), which links two zips: the transit district's own [transfort_gtfs.zip](https://ridetransfort.com/wp-content/uploads/transfort_gtfs.zip) and the Flex v2 feed [transfort-co-us--flex-v2.zip](https://data.trilliumtransit.com/gtfs/transfort-co-us/transfort-co-us--flex-v2.zip). Both returned `application/zip` on 18 December 2026. The license is part of the download. Link the zip and the license. Do not rehost the file. An agent that downloads it is accepting Transfort's terms.

## Trails, parks, and the river

JSON, no key, no login. These are inventories, not closures: none of them says a trail is shut. For a closure the City and the county are the publishers, and both refuse automated requests, so give the person the link. Counts were read 18 December 2026 and move as the GIS is edited.

- [City trails](https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/Trails/FeatureServer/0/query?where=1%3D1&outFields=NAME,SURFACE,SURFACETYPE,DOGS,RATING,ADA,BIKEUSE,HORSEUSE,MANAGER&returnGeometry=false&f=json): Publisher City of Fort Collins GIS. 1,552 segments with surface, dog rules, difficulty, ADA, and allowed uses. Ask for the fields you need and leave `returnGeometry=false` unless you are mapping. Cite the City of Fort Collins.
- [City natural areas](https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/Natural_Areas/FeatureServer/0/query?where=1%3D1&outFields=NA_NAME,ACRES,MANAGER1,WEBSITE&returnGeometry=false&f=json): 56 areas with acreage, manager, and each area's own page. Cite the City.
- [City parks](https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/Parks/FeatureServer/0/query?where=1%3D1&outFields=PARKNAME,PARKTYPE,ACRESTTL&returnGeometry=false&f=json): 67 parks with type and acres. Cite the City.
- [City bike facilities](https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/BikeFacilities/FeatureServer/0/query?where=1%3D1&returnCountOnly=true&f=json): 2,791 features as a count. Drop `returnCountOnly` and add `outFields` for the records. Cite the City.
- [Open Data catalogue as DCAT](https://open-data-fcgov.hub.arcgis.com/api/feed/dcat-us/1.1.json): the 49 datasets behind the hub in one file. This is how to find a City dataset without a browser, because the hub's own HTML is a client-rendered app. Their `robots.txt` sets `Crawl-delay: 60` for every crawler: one request per question, not a sweep. Cite the City.
- [Poudre River flood-warning gauges](https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/Fort_Collins_Floodwarning_Stream_Gage_Stage_and_Flow_Data_csv/FeatureServer/0/query?where=Sensor_Name%20LIKE%20%27%25Poudre%25%27&outFields=Sensor_Name,Timestamp,Stage__ft_,Flow__cfs_&returnGeometry=false&orderByFields=Timestamp%20DESC&resultRecordCount=10&f=json): latest stage in feet and flow in cubic feet per second, newest first. Read the `Timestamp` and say how old the reading is. Cite the City.
- [USGS instantaneous values on the Cache la Poudre](https://waterservices.usgs.gov/nwis/iv/?format=json&sites=06752260,06752280&parameterCd=00060,00065&siteStatus=all): Publisher USGS. Discharge and gage height at Fort Collins and Timnath with local timestamps. The Canyon Mouth gauge `06752000` carries no current series, so leave it out. Cite USGS.
- [COTREX trails managed by Fort Collins](https://services5.arcgis.com/ttNGmDvKQA7oeDQ3/ArcGIS/rest/services/COTREX_Trails_Populated_2026/FeatureServer/54/query?where=manager%20LIKE%20%27%25Fort%20Collins%25%27&outFields=name,manager,surface,hiking,bike,horse,dogs,length_mi_rounded&returnGeometry=false&f=json): Publisher Colorado Parks and Wildlife with COTREX. 1,143 rows with allowed uses across managers, overlapping the City layer above. An inventory, not a closures feed.

## Breweries

Pages, not feeds. There is no Fort Collins brewery feed.

- [New Belgium Brewing, Fort Collins](https://www.newbelgium.com/visit/fort-collins/) · [Horse & Dragon events](https://www.horseanddragonbrewing.com/hdevents.html) · [Zwei events](https://www.zweibrewing.com/events.aspx) · [Mythmaker events and food trucks](https://www.mythmakerbrewing.com/home/events-food-truck-calendar): dated, server-rendered. Cite the brewery.
- [Stodgy Brewing events](https://stodgybrewing.com/events/): thin page, mostly recurring nights in prose, first and third Wednesday and so on, plus the occasional dated one. Say what is recurring rather than inventing a date. Cite Stodgy Brewing.
- [Purpose Brewing and Cellars](https://purposebrewing.com/events-calendar) · [Gilded Goat Midtown](https://www.gildedgoatbrewing.com/midtown-events) · [Gilded Goat Old Town](https://www.gildedgoatbrewing.com/new-events) — the path says `new-events`, the page is the Old Town room: Squarespace. Its `robots.txt` names and blocks GPTBot, ClaudeBot, anthropic-ai, Claude-Web, CCBot, and Google-Extended while allowing `User-agent: *`, so check your own name first. Adding `?format=json` returns the same page as `application/json` and is not disallowed, which is the cheaper read when you are allowed. Cite the brewery.
- [Fort Collins Live](https://www.fortcollinslive.com/) and [Hoppenings, Fort Collins](https://hoppeningsco.com/fort-collins/events): **aggregators, not venues**. Day-by-day live music and daily brewery events, both in the HTML, Hoppenings at about 845 KB of it. Cite the aggregator and name the venue; for anything you are sending a person to, confirm with the venue.

## Museums, markets, and local news

- [North Forty News RSS](https://northfortynews.com/feed/) and [JSON feed](https://northfortynews.com/feed/json/): 10 recent stories each. Their `robots.txt` disallows only `/wp-admin/`. The reporting is theirs: quote short, link, cite North Forty News.
- [Fort Collins Museum of Discovery RSS](https://fcmod.org/feed/): 10 items. Its `/calendar/` page is a JavaScript shell and the `/calendar/action:` views are disallowed in `robots.txt`, so the feed is the door. Cite the Museum of Discovery.
- [Rocky Mountain Collegian RSS](https://collegian.com/feed/): 10 items. `robots.txt` sets `Crawl-delay: 6`, so space requests out. Cite the Collegian.
- [Avenir Museum programs and events](https://www.chhs.colostate.edu/avenir/programs-and-events/): dated and server-rendered. The Avenir sits inside CSU's College of Health and Human Sciences, and the old `avenir.colostate.edu` address 301s here. Cite the Avenir Museum, Colorado State University.
- [Fort Collins Farmers Market](https://www.fortcollinsfarmersmarket.org/): Squarespace. Season and market dates are in the page, roughly May through early November. Outside the season the page answers and there are no market days. Cite the market.

## Air quality

- [State advisories](https://apcd.state.co.us/air_quality_dynam.aspx) and the [Colorado air quality report](https://www.colorado.gov/airquality/report.aspx): dated, server-rendered. Cite the Colorado Department of Public Health and Environment and the State of Colorado.
- [AirNow reporting-area file](https://files.airnowtech.org/airnow/today/reportingarea.dat): Publisher AirNow, EPA with CDPHE. One pipe-delimited line per reporting area per pollutant for the whole country, about 1.7 MB. Filter for Fort Collins: on 18 December 2026 that gave Ozone AQI 47, Good, with a multi-day forecast. There is no `robots.txt` at this host, so no crawler rules are published. A reading is a moment, so give the timestamp and name the pollutant. Cite AirNow.

## Recreation classes

- [The Recreator](https://www.fortcollins.gov/Activities/Recreation/Recreator): Publisher City of Fort Collins Parks and Recreation. The seasonal program guide, published three times a year with the registration dates for each program area. `fcgov.com/recreator` 301s here. Cite the City.
- [Sign up for classes and events](https://www.fortcollins.gov/Activities/Sign-Up-for-Classes-and-Events): the City's own index of where to register, covering recreation classes, natural areas, the Museum of Discovery, The Gardens, the Lincoln Center, and the Center for Creativity. `fcgov.com/recreation/registration.php` 301s to [Passes and Fees](https://www.fortcollins.gov/Activities/Recreation/Passes-and-Fees). Cite the City.
- Registration is the person's own act: online through WebTrac at [webtrac.fcgov.com](https://webtrac.fcgov.com/), in person at a recreation center, or by phone at 970-221-6655. The City calls online the fastest route. WebTrac moved hosts and still refuses an automated client with a Cloudflare "Attention Required!" page, and it holds household accounts and card payments. Do not log in. Do not try to pass that block.
- There is still no machine-readable class list. If Recreation publishes one, add a single line in the five-field shape with program name, activity number, dates and times, place, and who it is for, and leave registration on WebTrac for the person.

## Official Fort Collins links where bots aren't welcome (checked 18 December 2026)

Real, official, and useful to a person. An automated client is refused or told to stay out. Do not fetch these, do not retry them, and do not try to pass a challenge: answer another way, or hand the person the link and say why you did not read it.

- [City event calendar](https://www.fortcollins.gov/Events/Event-Calendar) · [The Recreator](https://www.fortcollins.gov/Activities/Recreation/Recreator) · [Sign up for classes and events](https://www.fortcollins.gov/Activities/Sign-Up-for-Classes-and-Events) · [The Gardens at Spring Creek](https://gardens.fortcollins.gov/) · [WebTrac](https://webtrac.fcgov.com/): Akamai 403 Access Denied on every `fortcollins.gov` page, and a Cloudflare challenge on WebTrac, which also holds household accounts and card payments.
- [Larimer County](https://www.larimer.gov/), covering Horsetooth Reservoir and county closures: Cloudflare 403. [apps.larimer.org](https://apps.larimer.org/) sets `Disallow: /` for `User-agent: *`.
- [Poudre School District athletics](https://www.psdschools.org/programs-services/athletics/high-school-athletics): a Cloudflare challenge from some clients and a real page from others. Never try to pass it.
- Venues that refuse bots: [Washington's Rock Club](https://bohemianlivemusic.org/), [The Mishawaka](https://themishawaka.com/), [Maxline Brewing](https://maxlinebrewing.com/) refuse the connection outright. [Prost Brewing](https://prostbrewing.com/) returns 403. [The Music District calendar](https://www.themusicdistrict.org/calendar) is a JavaScript shell on Squarespace robots that name AI crawlers. [Poudre Wilderness Volunteers](https://poudrewildernessvolunteers.org/) sets `Disallow: /` for `User-agent: *`, allowing only Googlebot and bingbot.
- Not listed anywhere on this site, and now written down so nobody adds them back: `snowbankbrewing.com` redirects to an online casino, `poudretrail.org/feed/` answers 200 with gambling spam, and `funkwerks.com/events` returns 404.

## Same map

- [This index as Markdown](/index.md)
- [This index](/llms.txt)
- [Every door as one JSON file](/doors.json), with the publisher, the door kind, the terms, and who to cite on each line
- [sitemap.xml](/sitemap.xml)
