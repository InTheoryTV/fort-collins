// /api/warm — make the PUBLIC copy of the events index fresh.
//
// Why this file exists, measured rather than reasoned:
//
// A Vercel Cron's `path` must start with "/", and Vercel sends the request to
// the deployment's own address (fort-collins-<hash>-<scope>.vercel.app). The
// edge cache is keyed per host, so that run rebuilt the deployment address's
// copy and left the public fort-collins.vercel.app entry sitting on its old
// bytes: 200, cache MISS, 22 seconds of work, and the public domain still
// serving the previous copy at age 1969. Warming the deployment address is
// warm that nobody sees.
//
// So the scheduled job calls THIS route, and this route asks for the public
// hostname. The request then arrives at the edge under the name visitors use,
// which is the only name whose cache matters.
//
// It copies nothing. The response is one small object about the request itself;
// events, permalinks and publishers stay in /api/upcoming.json.

export const maxDuration = 60;

const PUBLIC_TARGET = "https://fort-collins.vercel.app/api/upcoming.json";
// Same identity as the index it warms. One identity, no rotation.
const UA =
  "fort-collins-agent-index/2.0 (+https://fort-collins.vercel.app/llms.txt; TheoryWorks.agency free demonstration)";

// This route is public, and an uncapped call means anyone can make us rebuild the
// index as fast as they can click. A rebuild costs 147 KB on the wire across the four
// sources that answer (measured 20 December 2026: Poudre Libraries 24,810 uncompressed,
// Eventbrite 98,130, Purpose 20,148 and csurams 7,200 gzipped), so this is about not
// being the reason a small publisher's traffic spikes. A cron request always runs, and
// any other request has to wait out the window. Per instance, not global - this is a
// courtesy with teeth, not a rate limiter, and the honest limit is that a determined
// caller still gets one rebuild per warm instance per window.
//
// Fifty minutes is deliberately shorter than the index's own three-hour fresh window so
// that a rebuild which FAILS can be tried again by the next hourly cron instead of
// waiting out the cache. The cron does not need the gap; it bypasses this.
const MIN_SECONDS_BETWEEN_WARMS = 3000; // 50 minutes
let lastWarmAt = 0;

export default async function handler(req, res) {
  const isCron = String(req.headers["user-agent"] || "").includes("vercel-cron");
  const sinceLast = Math.round((Date.now() - lastWarmAt) / 1000);

  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Robots-Tag", "noindex");

  if (!isCron && lastWarmAt && sinceLast < MIN_SECONDS_BETWEEN_WARMS) {
    res.status(429).json({
      warmed: false,
      throttled: true,
      reason: `throttled: this index lets a caller ask for one rebuild every ${Math.round(MIN_SECONDS_BETWEEN_WARMS / 60)} minutes, and the last one was ${sinceLast}s ago. The scheduled job runs hourly and needs nothing from you.`,
      retryAfterSeconds: MIN_SECONDS_BETWEEN_WARMS - sinceLast,
      target: PUBLIC_TARGET,
      requestedWith: UA,
    });
    return;
  }

  const started = Date.now();
  let status = 0;
  let cacheState = null;
  let ageSeconds = null;
  let payloadUpdatedAt = null;
  let error = null;
  try {
    const hit = await fetch(PUBLIC_TARGET, {
      headers: { "User-Agent": UA, Accept: "application/json" },
      cache: "no-store",
    });
    status = hit.status;
    // Read the body: a response nobody reads can be abandoned before the edge
    // finishes storing it, which is the opposite of warming. Reading it also lets
    // this route report WHICH copy is now in the edge cache, so a scheduled run's own
    // log says whether the public payload was rebuilt or was already fresh.
    cacheState = hit.headers.get("x-vercel-cache");
    ageSeconds = hit.headers.get("age");
    const text = await hit.text();
    try {
      payloadUpdatedAt = JSON.parse(text).updatedAt || null;
    } catch {
      payloadUpdatedAt = null; // a non-JSON body is still a warmed byte stream
    }
  } catch (err) {
    error = String((err && err.message) || err);
  }

  if (!error) lastWarmAt = Date.now();
  const ms = Date.now() - started;

  res.status(error ? 502 : 200).json({
    warmed: !error && status >= 200 && status < 300,
    status,
    ms,
    // What the edge did with the ask, and the timestamp now sitting in the public copy.
    // "HIT" and an old updatedAt together mean the fresh window had not passed.
    publicCache: cacheState,
    publicAgeSeconds: ageSeconds,
    publicUpdatedAt: payloadUpdatedAt,
    secondsSinceLastWarm: lastWarmAt ? Math.round((Date.now() - lastWarmAt) / 1000) : null,
    // A HIT here means the public copy was still fresh, so nothing rebuilt and
    // its age did not reset. Only a stale copy gets replaced, served stale
    // while it happens, which is why nobody waits for this route to finish.
    note:
      status === 200
        ? "asked the public hostname for the index; check x-vercel-cache and age on that URL to see whether it rebuilt"
        : "the public index did not answer 2xx",
    target: PUBLIC_TARGET,
    requestedWith: UA,
  });
}
