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

// This route is public, and an uncapped call means anyone can make us pull a
// 1.8 MB feed from the Poudre Libraries as fast as they can click. The index
// promises publishers one request per cache period, so the warmer holds itself
// to roughly that: a cron request always runs, and any other request has to
// wait out the window. Per instance, not global - this is a courtesy with teeth,
// not a rate limiter, and the honest limit is that a determined caller still
// gets one rebuild per warm instance per window.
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
      reason: `throttled: this index asks its publishers for one pass per cache period, and the last one was ${sinceLast}s ago`,
      retryAfterSeconds: MIN_SECONDS_BETWEEN_WARMS - sinceLast,
      target: PUBLIC_TARGET,
      requestedWith: UA,
    });
    return;
  }

  const started = Date.now();
  let status = 0;
  let error = null;
  try {
    const hit = await fetch(PUBLIC_TARGET, {
      headers: { "User-Agent": UA, Accept: "application/json" },
      cache: "no-store",
    });
    status = hit.status;
    // Read the body: a response nobody reads can be abandoned before the edge
    // finishes storing it, which is the opposite of warming.
    await hit.arrayBuffer();
  } catch (err) {
    error = String((err && err.message) || err);
  }

  if (!error) lastWarmAt = Date.now();
  const ms = Date.now() - started;

  res.status(error ? 502 : 200).json({
    warmed: !error && status >= 200 && status < 300,
    status,
    ms,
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
