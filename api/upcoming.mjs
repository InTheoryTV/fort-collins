// /api/upcoming.json — one fetch for "what's on tonight / this weekend".
//
// This is a POINTER index, not a calendar. Every item carries the publisher's
// own permalink, and the fact stays at that permalink: this file is a map of
// doors with a time attached, and the page it points at is the authority. It
// holds no prices, no descriptions, no images, no tickets.
//
// Rule that shaped it: an item is only dated when the publisher's own payload
// carries a start datetime. A feed that publishes no event date produces an
// undated pointer, never a guessed one. Visit Fort Collins' RSS, for example,
// stamps all 30 of its items 23:59:59, which is not a show time.
//
// One honest user agent, one request per source per cache period, nothing
// behind a bot wall, nothing that a publisher's robots.txt refuses.

// Node runtime, not Edge: the Edge wall clock is shorter than the library feed
// takes to arrive.
export const maxDuration = 60;

// A slow source, so 1.8 MB from the library feed fits, but it is slow
// from here (about 20 seconds). Sources that miss their own deadline are
// reported in `sources` instead of silently dropped.
const PER_SOURCE_TIMEOUT_MS = 25000;
// The library feed is 1.8 MB and took about 20 s from home, then tripped the
// 25 s budget from Vercel's egress. A source that is merely big gets a bigger
// deadline; a source that refuses gets recorded and left alone.
const LIBRARY_TIMEOUT_MS = 45000;
const WINDOW_DAYS_DEFAULT = 14;
const WINDOW_DAYS_MAX = 60;
const PER_SOURCE_CAP = 60;
const UNDATED_CAP = 30;

const UA =
  "fort-collins-agent-index/2.0 (+https://fort-collins.vercel.app/llms.txt; TheoryWorks.agency free demonstration)";

const SOURCES = [
  {
    id: "poudre-libraries",
    publisher: "Poudre Libraries",
    door: "https://poudrelibraries.librarycalendar.com/events/feed/ical",
    host: "librarycalendar.com",
    timeoutMs: LIBRARY_TIMEOUT_MS,
    kind: "ical",
    category: "library",
    note: "The publisher asks for the iCal over the RSS. It ignores date filters and sends its whole calendar, about 1.8 MB and 2,600 events, so it is the slow source here.",
  },
  {
    id: "csurams",
    publisher: "Colorado State Athletics",
    door: "https://csurams.com/calendar.ashx/calendar.ics",
    home: "https://csurams.com/",
    host: "csurams.com",
    kind: "ical",
    category: "sports",
    note: "Scores and schedules. The published feed also carries back-office admin.csurams.com links; this file never repeats one.",
  },
  {
    id: "coloradoinfo",
    publisher: "ColoradoInfo",
    door: "https://coloradoinfo.com/events/tag/fort-collins/?ical=1",
    host: "coloradoinfo.com",
    kind: "ical",
    category: "town",
    note: "The Fort Collins tag feed is thin. A small number here is normal, not a failure.",
  },
  {
    id: "purpose-brewing",
    publisher: "Purpose Brewing and Cellars",
    door: "https://purposebrewing.com/events-calendar",
    fetchUrl: "https://purposebrewing.com/events-calendar?format=json",
    host: "purposebrewing.com",
    kind: "squarespace-json",
    category: "brewery",
    note: "Squarespace JSON export of the venue's own events page.",
  },
  {
    id: "eventbrite",
    publisher: "Eventbrite",
    door: "https://www.eventbrite.com/d/co--fort-collins/events/",
    host: "eventbrite.com",
    kind: "jsonld",
    category: "third-party directory",
    note: "A directory, not a venue. Cite Eventbrite and the organiser named on the event page.",
  },
  {
    id: "visitftcollins",
    publisher: "Visit Fort Collins",
    door: "https://www.visitftcollins.com/event/rss/",
    host: "visitftcollins.com",
    kind: "rss-undated",
    category: "town",
    note: "Carries 30 listings and no event date, so these are undated pointers.",
  },
];

// Recorded so an assistant knows what is NOT here, and why.
const SKIPPED = [
  { id: "lincoln-center", publisher: "The Lincoln Center", reason: "Its RSS and /wp-json/wp/v2/show carry the post date, not the performance date, so a date here would be invented. Read the shows page." },
  { id: "fcmod", publisher: "Fort Collins Museum of Discovery", reason: "Its feed is news stories, not dated programs." },
  { id: "aggie-theatre", publisher: "Z2 Entertainment, Aggie Theatre", reason: "Dates are in server-rendered HTML prose, not a feed. Linking is the door; scraping a venue's page on a timer is not." },
  { id: "the-lyric", publisher: "The Lyric", reason: "Showtimes land in the page after JavaScript; only a little reaches an HTTP client." },
  { id: "comedy-fort", publisher: "The Comedy Fort", reason: "HTML page, no feed." },
  { id: "csu-uca", publisher: "CSU University Center for the Arts", reason: "Its events RSS is an empty channel and its iCal still carries 2023 dates. Both are wrong, so neither is merged." },
  { id: "fort-collins-live", publisher: "Fort Collins Live", reason: "Aggregator HTML." },
  { id: "hoppenings", publisher: "Hoppenings", reason: "Aggregator HTML, about 845 KB." },
  { id: "meetup", publisher: "Meetup", reason: "No bulk export." },
  { id: "city-of-fort-collins", publisher: "City of Fort Collins", reason: "fortcollins.gov answers an automated request with 403. It is published as a bookmark for a person, not a door for this function." },
  { id: "statewide-feeds", publisher: "Various", reason: "Out of scope: this file answers Fort Collins." },
];

const DENVER = "America/Denver";

function logInDenver(iso) {
  // Returns [offsetISO, utcISO] for an instant, or [null, null] if unparseable.
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return [null, null];
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: DENVER,
    year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit",
    hour12: false,
  }).formatToParts(d).reduce((a, p) => ({ ...a, [p.type]: p.value }), {});
  const wall = `${parts.year}-${parts.month}-${parts.day}T${parts.hour === "24" ? "00" : parts.hour}:${parts.minute}:${parts.second}`;
  const dayAfter = new Date(d.getTime() + 864e5);
  const later = new Intl.DateTimeFormat("en-CA", { timeZone: DENVER, year: "numeric", month: "2-digit", day: "2-digit" }).format(dayAfter);
  // Offset = UTC instant minus Denver wall time, in minutes.
  const asUTC = new Date(`${wall}Z`).getTime();
  const offsetMin = Math.round((asUTC - d.getTime()) / 60000);
  const sign = offsetMin >= 0 ? "+" : "-";
  const abs = Math.abs(offsetMin);
  const off = `${sign}${String(Math.floor(abs / 60)).padStart(2, "0")}:${String(abs % 60).padStart(2, "0")}`;
  return [`${wall}${off}`, d.toISOString()];
}

function decode52(txt) {
  // iCal folded lines and escaped text.
  return txt.replace(/\r\n[ \t]/g, "").replace(/\\,/g, ",").replace(/\\;/g, ";").replace(/\\n/gi, " ").trim();
}

function fromICal(body, source) {
  const out = [];
  for (const block of body.split("BEGIN:VEVENT").slice(1)) {
    const chunk = block.split("END:VEVENT")[0];
    const field = (name) => {
      const m = decode52(chunk).match(new RegExp(`^${name}[a-zA-Z;=:\\-]*:(.*)$`, "m"));
      return m ? m[1].trim() : null;
    };
    const raw = field("DTSTART");
    if (!raw) continue;
    const url = (decode52(chunk).match(/^URL[^:]*:(.*)$/m) || [])[1];
    const location = field("LOCATION");
    const item = mk(source, field("SUMMARY"), raw, field("DTEND"), location, url);
    if (item.start) out.push(item);
  }
  return out;
}

// iCal carries two shapes. A trailing Z is an instant. A time written with a
// TZID, or with nothing, is a wall clock reading in the publisher's zone, which
// here is Denver: 20260409T190000 means 7 pm in Fort Collins, not 7 pm in UTC.
// Guessing wrong is off by six or seven hours, which is how a 7 pm show becomes
// a noon show, so both shapes are handled and labelled.
function resolveICal(raw) {
  const m = String(raw).match(/^(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})?)?Z?$/);
  if (!m) return [null, null];
  const [, y, mo, d, h = "00", mi = "00", s = "00"] = m;
  if (String(raw).endsWith("Z")) {
    const iso = `${y}-${mo}-${d}T${h}:${mi}:${s}Z`;
    const wall = logInDenver(iso);
    return wall[0] ? [wall[0], iso] : [null, null];
  }
  const wallClock = `${y}-${mo}-${d}T${h}:${mi}:${s}`;
  const stamp = new Date(`${wallClock}Z`); // same digits, read as UTC, to borrow the offset
  if (Number.isNaN(stamp.getTime())) return [null, null];
  const offMs = denverOffsetMs(stamp);
  const abs = Math.abs(Math.round(offMs / 60000));
  const off = `${offMs >= 0 ? "+" : "-"}${String(Math.floor(abs / 60)).padStart(2, "0")}:${String(abs % 60).padStart(2, "0")}`;
  return [`${wallClock}${off}`, new Date(stamp.getTime() - offMs).toISOString()];
}

function mk(source, title, startRaw, endRaw, location, url) {
  const [startWall, startUtc] = resolveICal(startRaw);
  return {
    title: clean(title),
    start: startWall,
    startUtc,
    end: endRaw ? resolveICal(endRaw)[0] : null,
    venue: clean(location) || null,
    area: source.area || null,
    publisher: source.publisher,
    publisherUrl: source.home || null,
    url: safeUrl(url, source),
    sourceDoor: source.door,
    sourceId: source.id,
    category: source.category,
    dateBasis: "start time as published in the source payload",
  };
}

let denverOffsetCache = null;
function denverOffsetMs(at) {
  // Denver offset in ms at an instant, derived with Intl so no tz database ships.
  if (!denverOffsetCache) denverOffsetCache = new Map();
  const key = `${at.getUTCFullYear()}-${at.getUTCMonth()}`;
  if (denverOffsetCache.has(key)) return denverOffsetCache.get(key);
  const wall = new Intl.DateTimeFormat("en-CA", {
    timeZone: DENVER, year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false,
  }).formatToParts(at).reduce((a, p) => ({ ...a, [p.type]: p.value }), {});
  const asUTC = new Date(`${wall.year}-${wall.month}-${wall.day}T${wall.hour === "24" ? "00" : wall.hour}:${wall.minute}:${wall.second}Z`).getTime();
  const offset = Math.round((asUTC - at.getTime()) / 6e4) * 6e4;
  denverOffsetCache.set(key, offset);
  return offset;
}

// The Rams calendar publishes back-office screens as event links: hundreds of
// lines like //admin.csurams.com/calendar.aspx?game_id=... Those are the
// athletics department's own tools. An item whose link is not the publisher's
// public site gets the publisher's door instead, and never an admin path.
function safeUrl(raw, source) {
  if (!raw) return source.door;
  let u;
  try {
    u = new URL(raw, source.door);
  } catch {
    return source.door;
  }
  const host = u.hostname.toLowerCase();
  if (host.startsWith("admin.") || host.includes(".admin.") || host === "localhost") return source.door;
  if (source.host && !host.endsWith(source.host)) return source.door;
  return u.href;
}

function clean(s) {
  if (!s) return null;
  return String(s)
    .replace(/<[^>]*>/g, " ")
    .replace(/&amp;/g, "&").replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"')
    .replace(/&nbsp;/g, " ").replace(/&#\d+;/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 200) || null;
}

function fromRssUndated(body, source) {
  const out = [];
  for (const item of body.split("<item>").slice(1)) {
    const block = item.split("</item>")[0];
    const pick = (tag) => {
      const m = block.match(new RegExp(`<${tag}[^>]*>(?:<!\\[CDATA\\[)?(.*?)(?:\\]\\]>)?</${tag}>`, "s"));
      return m ? m[1] : null;
    };
    const title = clean(pick("title"));
    const url = clean(pick("link"));
    if (!title || !url) continue;
    out.push({
      title,
      start: null,
      end: null,
      venue: null,
      area: null,
      publisher: source.publisher,
      publisherUrl: source.home || null,
      url: safeUrl(url, source),
      sourceDoor: source.door,
      sourceId: source.id,
      category: source.category,
      dateBasis: "the feed publishes no event date; open the permalink",
    });
  }
  return out;
}

function fromSquarespace(json, source) {
  const out = [];
  for (const it of json.upcoming || []) {
    const start = Number(it.startDate);
    if (!Number.isFinite(start)) continue;
    const end = Number(it.endDate);
    const loc = it.location && (it.location.value || it.location.address);
    const [startWall, startUtc] = logInDenver(new Date(start).toISOString());
    out.push({
      title: clean(it.title),
      start: startWall,
      startUtc,
      end: Number.isFinite(end) ? logInDenver(new Date(end).toISOString())[0] : null,
      venue: clean(loc && (loc.value || loc.address || loc.nickname)) || clean(it.location && it.location.nickname) || null,
      area: null,
      publisher: source.publisher,
      publisherUrl: source.home || null,
      url: safeUrl(it.fullUrl ? `https://purposebrewing.com${it.fullUrl}` : null, source),
      sourceDoor: source.door,
      sourceId: source.id,
      category: source.category,
      dateBasis: "published in the source payload",
    });
  }
  return out;
}

function fromJsonLd(htmlBody, source) {
  const out = [];
  for (const block of htmlBody.matchAll(/<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) {
    let data;
    try { data = JSON.parse(block[1]); } catch { continue; }
    for (const node of Array.isArray(data) ? data : [data]) {
      const items = Array.isArray(node?.itemListElement)
        ? node.itemListElement.map((x) => x.item || x)
        : [node];
      for (const e of items) {
        if (!e || e["@type"] !== "Event" || !e.startDate || !e.name) continue;
        const loc = e.location || {};
        const [startWall, startUtc] = logInDenver(e.startDate);
        if (!startWall) continue;
        out.push({
          title: clean(e.name),
          start: startWall,
          startUtc,
          end: e.endDate ? logInDenver(e.endDate)[0] : null,
          venue: clean(loc.name) || null,
          area: clean(loc.address && (loc.address.addressLocality || loc.address.addressSubRegion)) || null,
          publisher: source.publisher,
          publisherUrl: source.home || null,
          url: safeUrl(e.url || e.sameAs, source),
          sourceDoor: source.door,
          sourceId: source.id,
          category: source.category,
          dateBasis: "published in the source payload",
        });
      }
    }
  }
  return out;
}

async function grab(url, timeout) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeout);
  try {
    const res = await fetch(url, {
      headers: { "User-Agent": UA, Accept: "text/calendar,application/json,text/html,application/rss+xml,*/*" },
      redirect: "follow",
      signal: ctrl.signal,
    });
    const body = await res.text();
    return { status: res.status, body };
  } finally {
    clearTimeout(timer);
  }
}

async function collect(source) {
  const record = {
    id: source.id, publisher: source.publisher, door: source.door,
    kind: source.kind, included: false, items: 0, httpStatus: null, ms: 0, reason: null,
    requestedWith: UA,
  };
  const t0 = Date.now();
  try {
    const { status, body } = await grab(source.fetchUrl || source.door, source.timeoutMs || PER_SOURCE_TIMEOUT_MS);
    record.httpStatus = status;
    record.ms = Date.now() - t0;
    if (status !== 200) {
      record.reason = `source answered ${status}; skipped for this run`;
      return { record, events: [] };
    }
    let events = [];
    if (source.kind === "ical") events = fromICal(body, source);
    else if (source.kind === "rss-undated") events = fromRssUndated(body, source);
    else if (source.kind === "squarespace-json") events = fromSquarespace(JSON.parse(body), source);
    else if (source.kind === "jsonld") events = fromJsonLd(body, source);
    record.included = true;
    record.items = events.length;
    return { record, events };
  } catch (err) {
    record.ms = Date.now() - t0;
    record.reason = `${err && err.name ? err.name : "error"}: ${err && err.message ? err.message : "unknown"}. Skipped for this run; nothing was retried with a different identity.`;
    return { record, events: [] };
  }
}

// A Vercel Node function gets (req, res) where req.url is only a path, and it
// answers through res. Edge gets a Request and returns a Response. This is the
// Node shape; the base only exists so a path and an absolute URL both parse.
const BASE = "https://fort-collins.vercel.app";
// Vercel consumes s-maxage and stale-while-revalidate off this header and strips
// them before the client sees the response, which is documented behaviour, not a
// miss: the CDN caches anyway. Proof is the x-vercel-cache header going MISS then
// HIT, which tools/check-doors.py --live checks. An agent reading this payload
// should judge freshness by updatedAt, not by a header it cannot see.
// If a second CDN ever sits in front, add CDN-Cache-Control with the same values.
const HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400",
  "X-Robots-Tag": "noindex",
  "Access-Control-Allow-Origin": "*",
};

export default async function handler(req, res) {
  const now = new Date();
  let results = [];
  let days = WINDOW_DAYS_DEFAULT;
  try {
    const url = new URL(req && req.url ? req.url : "/api/upcoming", BASE);
    days = Math.min(Math.max(parseInt(url.searchParams.get("days") || WINDOW_DAYS_DEFAULT, 10) || WINDOW_DAYS_DEFAULT, 1), WINDOW_DAYS_MAX);
    const until = new Date(now.getTime() + days * 864e5);
    results = await Promise.all(SOURCES.map(collect));

    const dated = [];
    const undated = [];
    for (const { record, events } of results) {
      if (!record.included) continue;
      if (SOURCES.find((s) => s.id === record.id).kind === "rss-undated") {
        undated.push(...events.slice(0, UNDATED_CAP));
        continue;
      }
      const kept = events
        .filter((e) => e.startUtc && new Date(e.startUtc) >= now && new Date(e.startUtc) <= until)
        .sort((a, b) => a.startUtc.localeCompare(b.startUtc))
        .slice(0, PER_SOURCE_CAP);
      record.items = kept.length;
      dated.push(...kept);
    }
    dated.sort((a, b) => a.startUtc.localeCompare(b.startUtc));
    return send(res, 200, build(now, days, until, dated, undated, results));
  } catch (err) {
    // A broken run still has to say what it saw, in JSON, with a status that
    // means something. An opaque 500 teaches an assistant nothing.
    return send(res, 500, {
      error: `${err && err.name ? err.name : "error"}: ${err && err.message ? err.message : "unknown"}`,
      updatedAt: now.toISOString(),
      timezone: DENVER,
      hint: "This run failed. Use the publishers' own doors in https://fort-collins.vercel.app/doors.json.",
      sources: results.map((r) => r.record),
      events: [],
      undatedPointers: [],
      skippedSources: SKIPPED,
    });
  }
}

function build(now, days, until, dated, undated, results) {
  return {
    what: "Pointers to Fort Collins events, with the time the publisher published. The fact stays at the publisher.",
    notACalendar: "Every item links to the publisher's own page. Nothing here is copied forward: no price, no description, no ticket link, no image. Confirm at the link before you tell anyone to drive anywhere.",
    updatedAt: now.toISOString(),
    timezone: DENVER,
    window: { from: now.toISOString(), until: until.toISOString(), days },
    counts: { dated: dated.length, undated: undated.length },
    userAgent: UA,
    sources: results.map((r) => r.record),
    skippedSources: SKIPPED,
    events: dated,
    undatedPointers: undated,
    howToUse: [
      "Answer from an item, then cite its publisher and keep the url.",
      "An item with start null has no published time: say so and give the link.",
      "A source listed with included false was refused, slow, or broken on this run. Say which, and use the publisher's own door.",
      "This is a free demonstration by TheoryWorks.agency. No ads, no paid placements, no commerce.",
    ],
    builtFrom: "https://fort-collins.vercel.app/doors.json",
    companionBot: "https://x.ai/bot/YKU6DKDORfx-8KQ_bUPkF",
  };
}

function send(res, status, payload) {
  const body = JSON.stringify(payload, null, 2);
  if (res && typeof res.status === "function" && typeof res.json === "function") {
    // Vercel's Node function helpers.
    for (const [k, v] of Object.entries(HEADERS)) res.setHeader(k, v);
    return res.status(status).json(payload);
  }
  if (res && typeof res.writeHead === "function") {
    res.writeHead(status, HEADERS);
    return res.end(body);
  }
  return new Response(body, { status, headers: HEADERS });
}

// Exposed so the pure parts can be checked without a deploy.
export const __test = { resolveICal, logInDenver, denverOffsetMs, clean };
