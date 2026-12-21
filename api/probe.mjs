// TEMPORARY probe: does a door answer from Vercel's egress, with the honest user agent?
//
// Why this exists. Two published claims disagree. From this machine, fortcollins.gov answers
// 200 to fort-collins-agent-index/2.0 on every page this index publishes. The endpoint's
// skippedSources says the City returns 403 to an automated request, written when the client was
// wearing a Chrome costume. And Visit Fort Collins proved those can genuinely differ: it answers
// 200 to this same string from an ordinary network and 403 from Vercel's cloud IP space. So
// "cloud IP" and "browser costume" are two different reasons and only one of them can be tested
// here. This route answers it with a measurement instead of an argument.
//
// It is deliberately boring and bounded: the hosts are hard-coded to doors this index already
// publishes, there is no way to point it anywhere else, it returns status and a page title and
// nothing of the body, and it is deleted once the two notes are corrected. No key, no secrets.

export const maxDuration = 30;

const UA =
  "fort-collins-agent-index/2.0 (+https://fort-collins.vercel.app/llms.txt; TheoryWorks.agency free demonstration)";

// Only doors this index publishes, plus our own origin as a control.
const ALLOW = {
  "city-event-calendar": "https://www.fortcollins.gov/Events/Event-Calendar",
  "city-outages": "https://www.fortcollins.gov/Services/Utilities/Outages",
  "city-council": "https://www.fortcollins.gov/Government/City-Council/Council-Meetings",
  "city-gardens": "https://gardens.fortcollins.gov/",
  "psd-schools": "https://www.psdschools.org/schools",
  "psd-athletics": "https://www.psdschools.org/programs-services/athletics/high-school-athletics",
  "visit-ft-collins-rss": "https://www.visitftcollins.com/event/rss/",
  "larimer": "https://www.larimer.gov/",
  "webtrac": "https://webtrac.fcgov.com/",
  "control-self": "https://fort-collins.vercel.app/og-image.png",
};

export default async function handler(req, res) {
  const url = new URL(req.url, "https://fort-collins.vercel.app");
  const only = (url.searchParams.get("only") || "").split(",").filter(Boolean);
  const keys = only.length ? only.filter((k) => ALLOW[k]) : Object.keys(ALLOW);

  const out = await Promise.all(
    keys.map(async (key) => {
      const started = Date.now();
      try {
        const hit = await fetch(ALLOW[key], {
          headers: { "User-Agent": UA, Accept: "text/html,application/rss+xml,application/json,*/*" },
          redirect: "follow",
        });
        const buf = await hit.arrayBuffer(); // bounded: read it, keep nothing
        const text = new TextDecoder("utf-8", { fatal: false }).decode(buf.slice(0, 200_000));
        const title = (text.match(/<title[^>]*>([^<]{1,120})/i) || [, ""])[1].trim();
        return {
          key,
          url: ALLOW[key],
          status: hit.status,
          bytes: buf.byteLength,
          ms: Date.now() - started,
          title,
          finalUrl: hit.url,
        };
      } catch (err) {
        return { key, url: ALLOW[key], error: String(err && err.message ? err.message : err), ms: Date.now() - started };
      }
    }),
  );

  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Robots-Tag", "noindex");
  res.status(200).json({
    what: "temporary: can each published door be reached from Vercel's egress with the honest user agent",
    userAgent: UA,
    requestedFromCloudEgress: true,
    ignored: only.filter((k) => !ALLOW[k]),
    results: out,
  });
}
