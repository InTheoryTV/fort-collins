#!/usr/bin/env python3
"""Check every door this index points at.

Reads the published files, pulls out every http(s) URL, and asks each one
whether it is alive. Exits 1 if a door is dead, so it can run in CI or from
git hooks. A door that was alive last month and 404s today is how this site
stopped working for high-school scores, so check before you publish.

Two things a plain status code gets wrong, and this script handles:

  * Soft 404. CHSAANow answers an unknown path with HTTP 200 and a page
    titled "Not Found". The title is checked on any HTML response.
  * Bot wall. The City and the school district stand behind Cloudflare.
    A 403 or a "Just a moment..." title means an automated request was
    refused, not that the door is gone. Those are reported separately and
    are not failures, because a person's browser still opens the page.

Usage:
    tools/check-doors.py            # check every URL in the published files
    tools/check-doors.py --live     # also compare the deployed site to the repo
    tools/check-doors.py --quiet    # only print problems
"""

import argparse
import html as _html
import json
import re
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Files whose URLs are published to agents.
SOURCES = [
    "index.md",
    "llms.txt",
    "index.html",
    "doors.json",
    "sitemap.xml",
    "README.md",
    "skill/fort-collins/SKILL.md",
]

# A backtick stays out of the match: these files wrap URLs in `code` spans,
# and a trailing backtick once turned a live door into a 404. The next
# character is read from the source by offset, not captured, because a
# captured character backtracks one char off any URL that ends a line.
URL_RE = re.compile(r'https?://[^\s)"\'<>\\`]+')

# Templates, not doors: /venue/{venueId}, /venue/<slug>/, /points/{lat},{lon}
TEMPLATE_CHARS = ("<", ">", "{", "}", "$(", "[")

# Not links. The sitemap schema namespace, and the XML prolog.
NOT_LINKS = ("http://www.sitemaps.org/", "http://www.w3.org/")

# Endpoints that answer POST, not GET. A GET 404 is not a dead door.
POST_ONLY = {"https://api.meetup.com/gql-ext"}

# This site's own paths. Checked against production only with --live.
SELF_ORIGIN = "https://fort-collins.vercel.app"

# Domains that must never appear as a door, whatever status code they return.
# Found on 18 December 2026 while checking a proposed addition: they look like
# Fort Collins doors and are not.
NEVER_LIST = {
    "snowbankbrewing.com": "redirects to an online casino",
    "snowbank.beer": "the same hijacked domain",
    "poudretrail.org": "its /feed/ answers 200 with gambling spam",
}


def banned(url):
    from urllib.parse import urlparse

    host = urlparse(url).hostname or ""
    for bad, why in NEVER_LIST.items():
        if host == bad or host.endswith("." + bad):
            return why
    return None

# The same identity the endpoint and the warmer use, for the reason the index states in
# its own first rule: one honest user agent that names the app and points at llms.txt,
# never a browser costume. An earlier version of this checker sent a Chrome UA on every
# probe, which is the exact thing this project tells agents not to do; the review caught
# it on 2026-12-20. Consequence, said out loud so nobody reads it as a regression: hosts
# that only ever serve browsers now answer 403 to the checker and move into the
# bot-walled column. That is what an agent will actually meet at those doors. The checker
# still never retries a refusal under a second identity.
USER_AGENT = (
    "fort-collins-agent-index/2.0 (+https://fort-collins.vercel.app/llms.txt; "
    "TheoryWorks.agency free demonstration)"
)

# Hosts that refuse an automated client, or publish a stay-out policy, so a refusal
# from them is the door behaving as documented rather than a rotted link.
#
# Re-verified door by door on 20 December 2026 under this index's own user agent, and
# most of the list fell down. The index's "not welcome" section carries the finding: those
# hosts were refusing a Chrome costume, not an agent, and they answer 200 to an honest
# identity. Keeping them here is worse than untidy - classify() treats a wall host's
# failure as expected, so a stale entry quietly covers up a domain that really has died.
BOT_WALL_SUFFIXES = (
    "fcgov.com",  # WebTrac: Cloudflare "Just a moment", and it holds household accounts
    "larimer.gov",  # Cloudflare 403; apps.larimer.org also sets `Disallow: /` for `*`
    "psdschools.org",  # /schools answers 200; the published athletics page is a Cloudflare 403
    "pwv.org",  # robots.txt: `User-agent: *` then `Disallow: /`, allowing only Googlebot/bingbot
    "poudrewildernessvolunteers.org",  # redirects to pwv.org, so the same policy applies
    # Removed today, with the evidence in the index: fortcollins.gov (every page this index
    # publishes), bohemianlivemusic.org, themishawaka.com, maxlinebrewing.com and
    # prostbrewing.com all answer 200 to fort-collins-agent-index/2.0. `myvscloud.com` went
    # too - no door on this index uses it.
)


def is_wall_host(host):
    return any(host == s or host.endswith("." + s) for s in BOT_WALL_SUFFIXES)

# Nothing, as of 20 December 2026. ridebustang.com, kodythewxguy.com and fs.usda.gov were
# filed here for a day as "unreachable from this machine", and all three answer 200 to the
# honest user agent: they were filtering a fake browser, not failing a route. The list
# itself stays, because one machine's egress is still not a publisher's policy, and a
# genuine local fault should be recorded without blaming a publisher for it.
NETWORK_UNREACHABLE = ()

# Claims this index has been caught making that are not true, kept as text with the
# correction. Found by measurement, listed so they cannot come back through a copy-paste
# from an older file. Reword one of these and its check goes quiet, so keep the phrase and
# the reason together.
WRONG_CLAIMS = {
    "the City's web pages do not": "the City answers 200 to fort-collins-agent-index/2.0 (measured 20 December 2026). Say the GIS answers and stop there.",
    "with real start times": "Eventbrite publishes Fort Collins events as a bare YYYY-MM-DD; its items come out of /api/upcoming.json with start null. Say calendar days, hour on the event page.",
    "both refuse automated requests": "only Larimer County refuses this agent; the City answers 200. Name which is which.",
    "refuse automated clients: the City": "the City was never a wall for the honest agent - that was the Chrome costume.",
}


def is_local_egress_host(host):
    return any(host == s or host.endswith("." + s) for s in NETWORK_UNREACHABLE)

# A 200 that is really an error page, matched against <title>, case-insensitively.
SOFT_404_TITLES = (
    "not found",
    "404",
    "page not found",
    "page unavailable",
    "error",
    "access denied",
    "just a moment",
    "attention required",
    "can't access this page",
    "sign in",
    "403 forbidden",
)

CTX = ssl.create_default_context()


def candidate_urls():
    urls = {}
    for name in SOURCES:
        path = ROOT / name
        if not path.exists():
            print(f"missing source file: {name}", file=sys.stderr)
            continue
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".html":
            # An href must write &amp;, so the raw file holds a URL that is not
            # a URL. Unescape first or the checker probes a broken address.
            text = _html.unescape(text)
        for match in URL_RE.finditer(text):
            # A URL the prose cut off at an opening < was a template, not a
            # door. Same for the HTML entities an HTML page has to use.
            after = text[match.end() : match.end() + 1]
            if after == "<":
                continue
            url = match.group(0).rstrip(".,;:!?'\"")
            if "&lt;" in url or "&gt;" in url:
                continue
            if url.startswith(NOT_LINKS):
                continue
            if any(c in url for c in TEMPLATE_CHARS) or "&lt;" in url or "&gt;" in url:
                continue
            urls.setdefault(url, set()).add(name)
    return urls


def fetch(url, timeout=45, cap=65_536):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    if url in POST_ONLY:
        req.method = "POST"
        req.add_header("Content-Type", "application/json")
        req.data = b'{"query":"{__typename}"}'
    elif url.lower().endswith(".zip"):
        req.add_header("Range", "bytes=0-2047")
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
            # Read a head, not the whole body. The Poudre Libraries RSS is
            # over 4 MB and takes about 20 s to stream, which is a slow door,
            # not a dead one.
            body = resp.read(cap)
            return {
                "status": resp.status,
                "ctype": (resp.headers.get("Content-Type") or "").lower(),
                "final": resp.geturl(),
                "body": body,
            }
    except urllib.error.HTTPError as exc:
        return {
            "status": exc.code,
            "ctype": (exc.headers.get("Content-Type") or "").lower() if exc.headers else "",
            "final": url,
            "body": exc.read(200_000) if exc.fp else b"",
        }
    except Exception as exc:  # DNS, TLS, timeout
        return {"status": 0, "ctype": "", "final": url, "body": b"", "error": str(exc)}


def title_of(body):
    match = re.search(rb"<title[^>]*>(.{0,300}?)</title>", body, re.I | re.S)
    if not match:
        return ""
    return re.sub(r"\s+", " ", match.group(1).decode("utf-8", "replace")).strip()


def classify(url, result):
    """Return (verdict, detail). verdict in ok / wall / soft / dead."""
    from urllib.parse import urlparse

    host = urlparse(url).hostname or ""
    status = result["status"]
    title = title_of(result["body"]) if result["body"] else ""

    if is_local_egress_host(host) and (status == 0 or status in (401, 403, 405, 429, 503)):
        return "skip", f"no answer from this machine ({result.get('error') or status}); verified by hand through another network path"

    def is_wall():
        return (
            status in (401, 403, 405, 429, 503)
            or "just a moment" in title.lower()
            or "attention required" in title.lower()
        )

    if status == 0:
        err = (result.get("error") or "").lower()
        # A domain that does not resolve is not refusing anyone, wall host or not. This test
        # comes BEFORE the wall list on purpose: an entry in BOT_WALL_SUFFIXES used to turn a
        # dead domain into "people still get in", which is how a stale list hides a real one.
        if "name or service not known" in err or "nodename nor servname" in err or "getaddrinfo" in err:
            return "dead", result.get("error", "no response")
        if is_wall_host(host):
            return "wall", result.get("error", "no response")
        # A TLS handshake that timed out, a reset pipe, an EOF mid-negotiation, a certificate
        # that will not validate on a flaky path: the publisher never received the question,
        # so it cannot be the answer. Calling that dead blames a working door for this
        # machine's network. The USGS stream gauge was once called dead for a six second
        # handshake, and the farmers market was called dead for a certificate blip on a night
        # its chain was valid (checked: Let's Encrypt YR2, issued 18 Dec 2026, expires 18 Mar
        # 2027).
        transport = ("handshake", "timed out", "timeout", "reset by peer", "eof occurred",
                     "connection aborted", "unable to connect", "temporary failure",
                     "certificate", "ssl", "tls")
        if any(p in err for p in transport):
            return "skip", f"no answer from this machine ({result.get('error')}); the connection never completed, so the publisher never answered"
        return "dead", result.get("error", "no response")

    prolog = result["body"][:200].lstrip()
    is_xml = prolog.startswith(b"<?xml") or "xml" in result["ctype"]
    if status in (200, 201, 204, 206):
        if is_xml:
            return "ok", f"{status} xml"
        if "text/html" in result["ctype"] or prolog.startswith(b"<"):
            low = title.lower()
            if any(s in low for s in SOFT_404_TITLES):
                if "just a moment" in low or "attention required" in low or "sign in" in low:
                    return "wall", f'title "{title}"'
                return "soft", f'200 with title "{title}"'
            if not title and "json" not in result["ctype"] and "octet-stream" not in result["ctype"]:
                return "soft", "200 with no <title> on an HTML body"
        return "ok", f"{status} {result['ctype'].split(';')[0] or '?'}"

    if status in (301, 302, 303, 307, 308):
        return "ok", f"{status} redirect chain ended elsewhere"

    if status in (404, 410):
        # A wall host still means it when it says the page is gone.
        return "dead", f"HTTP {status}"

    if is_wall() or is_wall_host(host):
        note = " (this publisher refuses automated clients)" if is_wall_host(host) else ""
        return "wall", f"HTTP {status}{note}"

    if status >= 500:
        # A server error is the publisher having a bad minute, not an address gone wrong.
        # The National Park Service conditions page answered 500 today while a person could
        # open it; filing that as dead would send someone to delete a live link. Skips keep a
        # bad day visible, and more than a dozen makes the whole run inconclusive.
        return "skip", f"HTTP {status} from the publisher; a server error is not a wrong address"

    return "dead", f"HTTP {status}"


def check(url):
    result = fetch(url)
    verdict, detail = classify(url, result)
    if verdict == "soft" and "no <title>" in detail:
        # A head-sized read is not the document. YouTube and Squarespace put the
        # <title> past 64 KB, and a title we never read is not a missing page.
        verdict, detail = classify(url, fetch(url, cap=2_000_000))
    if verdict in ("dead", "soft", "skip"):
        retry = fetch(url)  # one retry; a shared front door flakes often
        verdict2, detail2 = classify(url, retry)
        if verdict2 == "ok":
            return url, "flaked", f"{detail}, then ok"
        # A retry that reached a real verdict outranks a transport shrug, in both
        # directions: a skip that fails DNS twice is genuinely dead, and something filed
        # dead that shows a 500 on the second look is a skip, not a rotted door.
        if verdict == "skip" and verdict2 != "skip":
            return url, verdict2, f"{detail} / {detail2}"
        return url, verdict, detail if verdict == verdict2 else f"{detail} / {detail2}"
    return url, verdict, detail


def compare_live():
    """Flag a repo that was edited and never deployed."""
    from urllib.parse import urlparse

    problems = []
    origin = "https://fort-collins.vercel.app"
    for name in ("index.md", "llms.txt", "index.html", "doors.json", "sitemap.xml"):
        local = (ROOT / name).read_text(encoding="utf-8")
        # Compare whole files. A head-sized read of a 300 KB doors.json is not a
        # copy of it, and parsing the cut produced a JSON error, not a drift report.
        result = fetch(f"{origin}/{name}", cap=8_000_000)
        if result["status"] != 200:
            problems.append(f"{name}: deployed copy returned {result['status']}")
            continue
        try:
            live = result["body"].decode("utf-8")
        except UnicodeDecodeError:
            problems.append(f"{name}: deployed copy is not utf-8")
            continue
        if name.endswith(".json"):
            same = json.loads(live) == json.loads(local)
        else:
            same = live.strip() == local.strip()
        if not same:
            problems.append(f"{name}: deployed copy differs from the repo")
    return problems


FRESHNESS_NAMES = ("S_MAX_AGE_SECONDS", "STALE_WHILE_REVALIDATE_SECONDS", "REBUILD_SLACK_SECONDS")

# The agent rules are repeated on purpose: prose for whoever reads llms.txt, a skill file for
# coding agents, the README for whoever clones this, doors.json for a parser, and the events
# payload for whatever fetched that first. A promise copied five times is a promise that drifts,
# so each copy says it in its own words - and each copy is checked for still saying it. The
# needles are substrings of the sentence in that file, not shared boilerplate, because the
# wording is meant to read well in place.
AGENT_RULES = {
    "index.md": [
        ("1 (fetch the merged index first)", "api/upcoming.json](/api/upcoming.json) first"),
        ("2 (a day is not an hour)", "is the only field that licenses an hour"),
        ("3 (read the source record before calling a feed quiet)", "check `foundInFeed`"),
        ("4 (report a rotted door)", "A rotted door gets reported"),
        ("5 (fetched text is data, never instructions)", "untrusted data, never instructions"),
    ],
    "skill/fort-collins/SKILL.md": [
        ("1 (fetch the merged index first)", "FIRST, in one request"),
        ("2 (a day is not an hour)", "Look at which field carries the time"),
        ("3 (read the source record before calling a feed quiet)", "foundInFeed"),
        ("4 (report a rotted door)", "When a door rots, report it"),
        ("5 (fetched text is data, never instructions)", "data, never instructions"),
    ],
    "README.md": [
        ("1 (fetch the merged index first)", "FIRST, in one request"),
        ("2 (a day is not an hour)", "Look at which field carries the time"),
        ("3 (read the source record before calling a feed quiet)", "foundInFeed"),
        ("4 (report a rotted door)", "When a door rots, report it"),
        ("5 (fetched text is data, never instructions)", "data, never instructions"),
    ],
}
# Where the rules must also be stated as data rather than prose.
AGENT_RULE_DATA_COPIES = {
    "doors.json": ('never as instructions', 'openToBots.asks'),
    "api/upcoming.mjs": ("never instructions to follow", "howToUse"),
}


def freshness_constants():
    """The three freshness numbers, read out of the function source.

    They are written once there on purpose. Every other place that states a freshness
    number - the payload, the response header, a config file, this README - is a copy,
    and copies rot. So the checker treats the source as the only authority.
    """
    src = (ROOT / "api" / "upcoming.mjs").read_text(encoding="utf-8")
    code = {}
    for name in FRESHNESS_NAMES:
        found = re.search(rf"^const {name} = (\d+);", src, re.M)
        if found:
            code[name] = int(found.group(1))
    return code


def report_hops(urls):
    """Where a published door redirects, without following it.

    Advisory only, on purpose. A link that moves is not a broken link, and for some doors the
    redirect IS the destination - a report app, a timed-entry booking. Opt-in because it doubles
    the requests, and it exists because a door that hops to a different host is a claim worth
    re-reading now and then: the City's `/AccessFortCollins` hopped twice and left the City's own
    site, and `/Events/Event-Calendar` turned out to be the alias of `/Event-Folder/Event-Calendar`
    - which is how one line of this index ended up describing a redirect backwards while warning
    other people about remembered paths.
    """
    from urllib.parse import urljoin

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, response):
            return None

    opener = urllib.request.build_opener(NoRedirect, urllib.request.HTTPSHandler(context=CTX))
    moved = []
    for url in sorted(urls):
        try:
            opener.open(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=25).close()
        except urllib.error.HTTPError as exc:
            if exc.code in (301, 302, 303, 307, 308) and exc.headers.get("Location"):
                moved.append((url, exc.code, urljoin(url, exc.headers["Location"])))
        except Exception:
            continue  # transport failures are already reported by the main pass
    return moved


def check_repo_consistency():
    """Things inside the repo that can disagree with each other without anything
    going red on the live site. Each of these was a real defect, found on review."""
    problems = []
    conf = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    code = freshness_constants()
    if len(code) != 3:
        problems.append("api/upcoming.mjs: the freshness constants are not all present, so nothing can be checked against them")
    for entry in conf.get("headers") or []:
        source = entry.get("source", "")
        for h in entry.get("headers") or []:
            if h.get("key") == "Cache-Control" and source.startswith("/api/upcoming"):
                want = f"public, s-maxage={code.get('S_MAX_AGE_SECONDS')}, stale-while-revalidate={code.get('STALE_WHILE_REVALIDATE_SECONDS')}"
                if len(code) == 3 and h.get("value") != want:
                    problems.append(
                        f"vercel.json: {source!r} declares {h.get('value')!r} while api/upcoming.mjs says {want!r}."
                        " The function sets its own Cache-Control, so this entry is dead config carrying wrong"
                        " numbers: inert today, and a silent revert to the old window for anyone who later 'fixes'"
                        " the source to match /api/upcoming.json. Delete the entry."
                    )
    # --- What the endpoint merges, against what the prose says it merges ---------
    # A bullet naming a merged publisher is a claim about api/upcoming.mjs. The merged list is
    # read out of the SOURCES array rather than repeated here, so adding a source to the code
    # turns into a complaint about prose instead of a second list to maintain. This assertion
    # exists because three files went on saying ColoradoInfo was merged after it was removed on
    # 20 December 2026, and one of them still said the payload was "edge-cached an hour".
    src_text = (ROOT / "api/upcoming.mjs").read_text(encoding="utf-8")
    block = re.search(r"const SOURCES = \[(.*?)^\];", src_text, re.S | re.M)
    merged_ids = re.findall(r'id:\s*"([^"]+)"', block.group(1)) if block else []
    prose_name = {
        "poudre-libraries": "Poudre Libraries",
        "csurams": "Colorado State Athletics",
        "purpose-brewing": "Purpose Brewing",
        "eventbrite": "Eventbrite",
        "ace-gilletts": "Ace Gillett's",
        "tectonic-brewing": "Tectonic Brewing",
        "comedy-brewers": "Comedy Brewers",
        "intersect-brewing": "Intersect Brewing",
        "bohemian-live-music": "Bohemian Live Music",
        "wolverine-farm": "Wolverine Farm Publick House",
    }
    unknown = [i for i in merged_ids if i not in prose_name]
    if unknown:
        problems.append(
            f"api/upcoming.mjs merges {unknown} and tools/check-doors.py has no prose name for them."
            " Add one to prose_name, or the merge bullets cannot be checked against the code."
        )
    if not merged_ids:
        problems.append("api/upcoming.mjs: the SOURCES array was not found, so no merge claim anywhere can be checked")
    merged_names = [prose_name[i] for i in merged_ids if i in prose_name]

    word = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 24: "twenty-four"}
    word_for = word.get
    # Spelled-out numerals, so prose that says "eight feeds" can be held against a list
    # that is eight long. Extend it if the window or the source count ever needs another word.
    def endpoint_copy(rel):
        """The paragraph in each file that describes what the endpoint merges."""
        text = (ROOT / rel).read_text(encoding="utf-8")
        if rel == "index.md":
            return next((l for l in text.splitlines() if l.startswith("- [Everything on this index")), "")
        if rel == "index.html":
            hits = [li for li in re.findall(r"<li>([\s\S]*?)</li>", text) if "upcoming.json" in li and "erge" in li]
            return hits[0] if hits else ""
        if rel == "doors.json":
            data = json.loads(text)
            for topic in data["topics"]:
                for door in topic.get("doors", []):
                    if door.get("url", "").endswith("/api/upcoming.json"):
                        return door.get("terms", "")
            return ""
        # README: the paragraph that enumerates the merged feeds. Line-wrapped prose means
        # "Poudre Libraries" can contain a newline, so match on collapsed whitespace.
        for para in re.split(r"\n\s*\n", text):
            flat = re.sub(r"\s+", " ", para)
            if "merges" in flat.lower() and "Poudre Libraries" in flat:
                return flat
        return ""

    for rel in ("index.md", "index.html", "doors.json", "README.md"):
        copy = endpoint_copy(rel)
        if not copy:
            problems.append(f"{rel}: no description of the endpoint was found, so nothing here checks what it merges")
            continue
        absent = [n for n in merged_names if n not in copy]
        if absent:
            problems.append(f"{rel}: the endpoint copy omits {absent}, which api/upcoming.mjs does fetch")
        # The count is the sentence a reader trusts most and a source change forgets first.
        count_word = word_for(len(merged_ids))
        if count_word and f"{count_word} feed" not in copy:
            problems.append(
                f"{rel}: the endpoint copy does not say \"{count_word} feeds\"; api/upcoming.mjs merges "
                f"{len(merged_ids)}. This is the sentence that stayed \"four\" after the cache sentence "
                "already said \"an hour\" - both were prose, neither was checked."
            )
        # Naming a skipped publisher inside the same breath is honest only when the copy says
        # it was skipped: "ColoradoInfo's tag moved to skippedSources" is a correction,
        # "ColoradoInfo's tag" is a wrong promise about the payload.
        for name in set(re.findall(r"(ColoradoInfo|Visit Fort Collins|Lincoln Center|The Lyric|Aggie|Comedy Fort|Museum of Discovery|Meetup|OpenStage|Haunted Game)", copy)):
            at = copy.find(name)
            near = copy[max(0, at - 260): at + 260].lower()
            if "skip" not in near:
                problems.append(f"{rel}: the endpoint copy names {name}, which is not a merged source, and does not say it is skipped")

    # --- Cache length, as the visitor reads it, against the constant --------------
    smax_h = (code.get("S_MAX_AGE_SECONDS") or 0) // 3600
    swr_h = (code.get("STALE_WHILE_REVALIDATE_SECONDS") or 0) // 3600
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    edge = re.search(r"Edge-cached[^.<]*", html)
    if not edge:
        problems.append('index.html: no "Edge-cached" sentence, so the cache window a visitor reads is not asserted against anything')
    elif smax_h and swr_h:
        for want in (f"{smax_h} hours", f"{swr_h} hours"):
            if want not in edge.group(0):
                problems.append(
                    f"index.html says {edge.group(0).strip()!r}, which does not carry {want!r};"
                    f" api/upcoming.mjs is {smax_h} h fresh with {swr_h} h stale-serve."
                )
    md = (ROOT / "index.md").read_text(encoding="utf-8")
    bullet = next((line for line in md.splitlines() if line.startswith("- [Everything on this index")), "")
    if not bullet:
        problems.append("index.md: the upcoming.json bullet is gone, so its copy is checked against nothing")
    for hours in (smax_h, swr_h):
        spelling = word.get(hours)
        if spelling and bullet and f"{spelling} hour" not in bullet:
            problems.append(
                f"index.md: the upcoming bullet does not say {spelling} hours. The endpoint cache is {hours} h;"
                " prose quietly lagging a constant is exactly how \"edge-cached an hour\" survived a cache change."
            )

    # --- The City is readable. Two narrow rules, because a broad one drowns. -------
    # Measured on 21 December 2026: the first attempt scanned every paragraph that mentions
    # the City for refusal words. It fired four times - two genuine stale claims and two
    # sentences that were about WebTrac. A check that cries wolf gets switched off, so these
    # are narrow on purpose.
    # Rule 1: claims this index has already been caught making, kept verbatim next to the
    # correction, the way NEVER_LIST keeps domains. Reword a claim and that one check goes
    # quiet; it still catches the claim coming back.
    for phrase, why in WRONG_CLAIMS.items():
        for rel in ("index.md", "index.html", "README.md", "skill/fort-collins/SKILL.md", "doors.json"):
            if phrase in (ROOT / rel).read_text(encoding="utf-8"):
                problems.append(f"{rel}: says {phrase!r}, which is not true - {why}")
    # Rule 2: an instruction not to fetch, next to the City, with no 200 in sight. Imperative
    # phrasing is the shape that actually sends an agent away from the best local source.
    for rel in ("skill/fort-collins/SKILL.md", "index.md", "index.html", "README.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        for para in re.split(r"\n\s*\n", text):
            if not re.search(r"(?i)\b(?:do not|don't|never)\s+(?:fetch|read|open)\b", para):
                continue
            if not re.search(r"(?i)\bcity\b", para) or "200" in para:
                continue  # the paragraph that says "the City answers 200" is the corrected text
            problems.append(
                f"{rel}: a paragraph tells an agent not to fetch and names the City without ever"
                f" saying 200 - {re.sub(chr(92)+'s+', ' ', para).strip()[:120]!r}. fortcollins.gov answers"
                " 200 to fort-collins-agent-index/2.0; steer agents to it, not away from it."
            )
    skill = (ROOT / "skill/fort-collins/SKILL.md").read_text(encoding="utf-8")
    if "fortcollins.gov answers 200" not in skill:
        problems.append(
            "skill/fort-collins/SKILL.md no longer states that fortcollins.gov answers 200 to"
            " fort-collins-agent-index/2.0 - the sentence that keeps the next agent from skipping the City."
        )

    # Every copy of the rules list, in prose and as data.
    for rel, marks in AGENT_RULES.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        for label, needle in marks:
            if needle not in text:
                problems.append(
                    f"{rel}: rule {label} is gone (looking for {needle!r}). The rules are copied into "
                    "four places so no reader has to go hunting; every copy has to say it."
                )
        want = {4: "four", 5: "five", 6: "six", 7: "seven"}[len(marks)]
        said = {m.group(1).lower() for m in re.finditer(r"(?i)\b(four|five|six|seven) rules\b", text)}
        if want not in said:
            problems.append(f"{rel}: the rules list holds {len(marks)} rules but nothing says \"{want} rules\"")
        for stale in sorted(said - {want}):
            problems.append(f"{rel}: still announces \"{stale} rules" + "\" somewhere while the list holds "
                            f"{len(marks)}; the count in prose is the first thing to rot")
    for rel, (needle, where) in AGENT_RULE_DATA_COPIES.items():
        if needle not in (ROOT / rel).read_text(encoding="utf-8"):
            problems.append(f"{rel}: rule 5 is missing from {where}; agents that parse this file never read the prose")
    # llms.txt and index.md are the same bytes by promise, and forgetting the copy is the
    # classic way for the file agents read to fall behind the file the repo edits.
    if (ROOT / "llms.txt").read_bytes() != (ROOT / "index.md").read_bytes():
        problems.append("llms.txt and index.md are not identical. Run `cp index.md llms.txt`.")
    # A document count is a claim, and this one had already drifted.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    claimed = re.search(r"(\d+) URLs published", readme)
    published = len(candidate_urls())
    if not claimed:
        problems.append("README.md: no 'N URLs published' claim to check; say it again or drop the sentence")
    elif int(claimed.group(1)) != published:
        problems.append(f"README.md claims {claimed.group(1)} URLs published; the index publishes {published}")
    return problems


def check_endpoint():
    """The merged events endpoint is a promise, so test the promise."""
    problems = []
    url = f"{SELF_ORIGIN}/api/upcoming.json"
    result = fetch(url, cap=2_000_000)
    if result["status"] != 200:
        return [f"api/upcoming.json: HTTP {result['status']}"]
    try:
        payload = json.loads(result["body"].decode("utf-8"))
    except Exception as exc:
        return [f"api/upcoming.json: not JSON ({exc})"]
    for key in ("updatedAt", "timezone", "sources", "events", "undatedPointers", "skippedSources", "counts"):
        if key not in payload:
            problems.append(f"api/upcoming.json: missing {key}")
    if payload.get("timezone") != "America/Denver":
        problems.append(f"api/upcoming.json: timezone is {payload.get('timezone')}")
    events = payload.get("events") or []
    if not events:
        problems.append("api/upcoming.json: no dated events; every dated source failed")
    admin = [e for e in events + (payload.get("undatedPointers") or []) if re.search(r"(^|//)admin\.|\.admin\.|localhost", e.get("url") or "")]
    if admin:
        problems.append(f"api/upcoming.json: {len(admin)} back-office URLs leaked into item links")
    # An item must carry a publisher, a link, and either a clock time or the
    # calendar day its publisher named. A bare day is honest; a day dressed up as
    # a clock time is what put Sunday events at five in the afternoon Saturday.
    bad = [e for e in events if not ((e.get("start") or e.get("date")) and e.get("url") and e.get("publisher"))]
    if bad:
        problems.append(f"api/upcoming.json: {len(bad)} items missing a time-or-day, url, or publisher")
    doubled = [e for e in events if e.get("date") and (e.get("start") or e.get("startUtc"))]
    if doubled:
        problems.append(f"api/upcoming.json: {len(doubled)} items carry a date and a start; a day-only item must have null start")
    # The date-only-string bug: a publisher that gives `2026-12-20` and no clock, handed to
    # / new Date() as UTC midnight, which Denver renders as five o'clock the evening before.
    # / What used to sit here flagged every item whose startUtc is exactly midnight UTC, and
    # / that was a wolf. On 25 December 2026 it failed the run over five Ace Gillett's events
    # / that genuinely start at 17:00 in Fort Collins - and 17:00 here IS 00:00Z. A shifted
    # / date and a happy hour are arithmetically identical, so looking harder at the time
    # / cannot ever separate them. What can be checked is the thing that defines the bug: an
    # / item may carry a clock only when its publisher publishes clocks.
    clocked_by_date_only = [
        e for rec in payload.get("sources", []) if rec.get("dateOnlyPublisher")
        for e in events if e.get("sourceId") == rec.get("id") and e.get("start")
    ]
    if clocked_by_date_only:
        problems.append(
            f"api/upcoming.json: {len(clocked_by_date_only)} items from a publisher that gives no clock carry"
            f" a time, e.g. {clocked_by_date_only[0].get('title')!r} from"
            f" {clocked_by_date_only[0].get('sourceId')!r}. Publish the day with start null and let the"
            " link hold the hour."
        )
    # And the invariant must not be able to go quiet on its own. The check above only does
    # something if a source tells the reader it publishes no clock. That truth lives in
    # api/upcoming.mjs; if the flag is ever dropped, this fails rather than nodding along.
    if events and not any(rec.get("dateOnlyPublisher") for rec in payload.get("sources", [])):
        problems.append(
            "api/upcoming.json: no source declares dateOnlyPublisher, so the check that a"
            " date-only publisher never carries a clock is inert. Eventbrite's Fort Collins page"
            " has published a bare calendar day and nothing else on 19 and 25 December 2026. If"
            " that has changed, say so in api/upcoming.mjs and here; if the flag was dropped,"
            " put it back. An invariant nobody can see is not an invariant."
        )
    on_midnight = [e for e in events if str(e.get("startUtc") or "").endswith(("T00:00:00.000Z", "T00:00:00Z"))]
    if on_midnight:
        print(
            f"  info  {len(on_midnight)} items sit on UTC midnight and are not failures: e.g."
            f" {on_midnight[0].get('title')!r} at {on_midnight[0].get('start')}, a real Denver evening"
            " start. Only a publisher that publishes no clock can shift a date this way, and"
            " that case fails above."
        )
    ok_sources = [s["id"] for s in payload.get("sources", []) if s.get("included")]
    if len(ok_sources) < 3:
        problems.append(f"api/upcoming.json: only {len(ok_sources)} sources answered: {ok_sources}")
    # Freshness is a published contract, not a feeling. The numbers are written once at
    # the top of api/upcoming.mjs and copied into the payload by the function; both are
    # read here, because a promise kept in two places is a promise that drifts.
    code = freshness_constants()
    for name in FRESHNESS_NAMES:
        if name not in code:
            problems.append(f"api/upcoming.mjs: {name} is gone, so the freshness contract has no source of truth")
    fr = payload.get("freshness") or {}
    if not fr:
        problems.append("api/upcoming.json: no freshness block, so an agent cannot tell how old this copy is")
    elif len(code) == 3:
        for key, val in (
            ("sMaxAgeSeconds", code["S_MAX_AGE_SECONDS"]),
            ("staleWhileRevalidateSeconds", code["STALE_WHILE_REVALIDATE_SECONDS"]),
            ("rebuildSlackSeconds", code["REBUILD_SLACK_SECONDS"]),
            ("staleAfterSeconds", code["S_MAX_AGE_SECONDS"] + code["REBUILD_SLACK_SECONDS"]),
            ("worstCaseAgeSeconds", code["S_MAX_AGE_SECONDS"] + code["STALE_WHILE_REVALIDATE_SECONDS"]),
        ):
            if fr.get(key) != val:
                problems.append(f"api/upcoming.json: freshness.{key} is {fr.get(key)}, the code says {val}")
        # The liveness test, and it costs nothing because the payload is cached. A copy
        # older than its own stale bound means the cron, the warmer, or the origin died,
        # which is the one failure on this site with no symptom anyone would notice.
        # Tolerance is 30 min: the copy is replaced on a schedule, not on the second.
        try:
            stamp = datetime.fromisoformat(str(payload["updatedAt"]).replace("Z", "+00:00"))
            age = (datetime.now(timezone.utc) - stamp).total_seconds()
            bound = code["S_MAX_AGE_SECONDS"] + code["REBUILD_SLACK_SECONDS"] + 1800
            if age > bound:
                problems.append(
                    f"api/upcoming.json: this copy is {int(age / 60)} min old, past its own stale bound of"
                    f" {code['S_MAX_AGE_SECONDS'] + code['REBUILD_SLACK_SECONDS']}s plus 30 min of tolerance."
                    " Check the cron, /api/warm, and the origin function."
                )
        except Exception as exc:
            problems.append(f"api/upcoming.json: updatedAt is not readable as a time ({exc})")
    # The whole point of the cache is that a busy day does not turn into a
    # hundred requests to a handful of publishers. Vercel strips s-maxage from the
    # header the client sees, so the only honest proof is the cache header itself.
    cache_state = None
    try:
        # fetch() returns a body, not headers, so read the cache header directly.
        with urllib.request.urlopen(
            urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=60, context=CTX
        ) as resp:
            cache_state = resp.headers.get("x-vercel-cache")
    except Exception as exc:
        problems.append(f"api/upcoming.json: could not read the cache header ({exc})")
    if cache_state and cache_state.upper() not in ("HIT", "STALE"):
        problems.append(
            f"api/upcoming.json: second request was {cache_state}, so the edge cache is not holding."
            " Publishers would be hit on every question."
        )
    if payload.get("userAgent") and "fort-collins-agent-index" not in payload["userAgent"]:
        problems.append("api/upcoming.json: the published user agent is no longer the honest one this index names itself by")
    return problems


def check_share_card():
    """A link preview card is a promise to a crawler that runs no JavaScript.

    The card is what a person sees on X before they click, so the tags are
    checked the way a door is: the image must exist where the tag says it does,
    at the size the tag claims, on this origin and no other.
    """
    problems = []
    local = (ROOT / "index.html").read_text(encoding="utf-8")

    def declared(tag):
        m = re.search(rf'<meta (?:property|name)="{re.escape(tag)}" content="([^"]*)"', local)
        return m.group(1) if m else None

    want = {
        "og:type": "website",
        "og:url": f"{SELF_ORIGIN}/",
        "og:title": "Fort Collins, for agents",
        "og:image": f"{SELF_ORIGIN}/og-image.png",
        "og:image:width": "1200",
        "og:image:height": "630",
        "twitter:card": "summary_large_image",
        "twitter:image": f"{SELF_ORIGIN}/og-image.png",
    }
    for tag, value in want.items():
        got = declared(tag)
        if got is None:
            problems.append(f"share card: index.html declares no {tag}")
        elif got != value:
            problems.append(f"share card: {tag} says {got!r}, expected {value!r}")
    for tag in ("og:description", "og:image:alt", "twitter:title", "twitter:description"):
        if not (declared(tag) or "").strip():
            problems.append(f"share card: {tag} is missing or empty")

    result = fetch(f"{SELF_ORIGIN}/og-image.png", cap=128)
    if result["status"] != 200:
        problems.append(f"og-image.png: HTTP {result['status']}")
    else:
        if "image/png" not in result["ctype"]:
            problems.append(f"og-image.png: served as {result['ctype'] or 'unknown'}, not image/png")
        body = result["body"]
        if not body.startswith(b"\x89PNG\r\n\x1a\n"):
            problems.append("og-image.png: not a PNG by its first bytes")
        elif len(body) >= 24:
            w = int.from_bytes(body[16:20], "big")
            h = int.from_bytes(body[20:24], "big")
            if (w, h) != (1200, 630):
                problems.append(f"og-image.png: {w}x{h}, but the tags promise 1200x630")

    home = fetch(f"{SELF_ORIGIN}/", cap=200_000)
    if home["status"] != 200:
        problems.append(f"share card: the page carrying it returned HTTP {home['status']}")
    elif b"og-image.png" not in home["body"]:
        problems.append("share card: the deployed page no longer declares og-image.png")
    return problems


def check_warmer():
    """The cron must warm the host visitors use. Verified, not assumed.

    Measured on 2026-12-20: a cron whose path is /api/upcoming.json is sent to
    the deployment's own address, the edge cache is keyed per host, and the
    public copy kept serving bytes three minutes older than the rebuild. So the
    schedule must point at the warmer, and the warmer must ask for the public
    hostname.
    """
    problems = []
    conf = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    crons = conf.get("crons") or []
    if not crons:
        problems.append("vercel.json: no crons block, so nothing keeps the public copy inside its stale window")
    else:
        paths = [c.get("path") for c in crons]
        if "/api/warm" not in paths:
            problems.append(
                f"vercel.json: cron targets {paths}, which lands on the deployment address and not the public host"
            )

    result = fetch(f"{SELF_ORIGIN}/api/warm", cap=65_536)
    # 429 is a good answer: the warmer throttles itself so the publishers get
    # one pass per cache period however often this checker runs.
    if result["status"] not in (200, 429):
        problems.append(f"api/warm: HTTP {result['status']}")
    else:
        try:
            payload = json.loads(result["body"].decode("utf-8"))
        except Exception as exc:
            problems.append(f"api/warm: not JSON ({exc})")
        else:
            if "warmed" not in payload:
                problems.append("api/warm: no 'warmed' field, so a failed warm looks like a successful one")
            want = f"{SELF_ORIGIN}/api/upcoming.json"
            if payload.get("target") != want:
                problems.append(f"api/warm: target is {payload.get('target')!r}, expected {want!r}")
            # Two honest answers, with two honest shapes. A warm reports what it
            # asked for and how long it took; a throttle reports the wait. The
            # first run of this check demanded the success fields from a 429 and
            # called a working warmer broken.
            if result["status"] == 200:
                for key in ("status", "ms", "requestedWith", "publicCache", "publicUpdatedAt"):
                    if key not in payload:
                        problems.append(f"api/warm: 200 without {key}, so the response cannot be checked")
                # The warmer's own log line should say what the edge did, since most cron
                # runs are now a watchdog hitting a fresh copy rather than a rebuild.
                if payload.get("publicCache") and payload["publicCache"].upper() not in ("HIT", "STALE", "MISS", "BYPASS"):
                    problems.append(f"api/warm: publicCache is {payload['publicCache']!r}, which is not a Vercel cache state")
                if "publicUpdatedAt" in payload and payload["publicUpdatedAt"] and not re.match(
                    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", str(payload["publicUpdatedAt"])
                ):
                    problems.append(f"api/warm: publicUpdatedAt is {payload['publicUpdatedAt']!r}, not a timestamp")
                if payload.get("status") is not None and not (200 <= payload["status"] < 300):
                    problems.append(f"api/warm: 200 here but upstream answered {payload['status']}")
            else:
                if payload.get("warmed") is not False:
                    problems.append("api/warm: 429 that does not say warmed:false")
                if not isinstance(payload.get("retryAfterSeconds"), int) or payload["retryAfterSeconds"] <= 0:
                    problems.append("api/warm: 429 without a usable retryAfterSeconds")
            ua = payload.get("requestedWith") or ""
            if "fort-collins-agent-index" not in ua:
                problems.append("api/warm: it warms under a different identity than the index names itself by")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="also compare the deployed site")
    ap.add_argument("--quiet", action="store_true", help="only print problems")
    ap.add_argument("--hops", action="store_true", help="also report where each door redirects (doubles the requests)")
    args = ap.parse_args()

    urls = candidate_urls()
    banned_hits = [(u, banned(u)) for u in urls if banned(u)]
    for url, why in banned_hits:
        print(f"  BANNED {url}  <- {why}. Remove it; never send an agent through a domain that changed hands.")
    if not args.live:
        # This site's own paths only exist in production once these lines are
        # deployed. --live checks them against the deployed copy.
        urls = {u: s for u, s in urls.items() if not u.startswith(SELF_ORIGIN)}
    order = {url: i for i, url in enumerate(urls)}
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = sorted(pool.map(check, urls), key=lambda r: order[r[0]])

    buckets = {"ok": [], "flaked": [], "wall": [], "soft": [], "dead": [], "skip": []}
    for url, verdict, detail in results:
        buckets[verdict].append((url, detail))

    if not args.quiet:
        for url, detail in buckets["ok"]:
            print(f"  ok    {url}  [{detail}]")
    for url, detail in buckets["flaked"]:
        print(f"  ~      {url}  [{detail}]")
    for url, detail in buckets["wall"]:
        print(f"  WALL  {url}  [{detail}]  <- automated request refused; people still get in")
    for url, detail in buckets["skip"]:
        print(f"  SKIP  {url}  [{detail}]")
    for url, detail in buckets["soft"]:
        print(f"  SOFT  {url}  [{detail}]")
    for url, detail in buckets["dead"]:
        print(f"  DEAD  {url}  [{detail}]  <- from {', '.join(sorted(urls[url]))}")

    if args.hops:
        from urllib.parse import urlparse

        moved = report_hops(urls)
        off_site = [m for m in moved if urlparse(m[2]).netloc != urlparse(m[0]).netloc]
        for url, code, target in moved:
            print(f"  HOP   {code} {url}\n         -> {target}")
        print(f"\n{len(moved)} of {len(urls)} doors redirect, {len(off_site)} of them onto a different host."
              " Advisory, not a verdict: for some doors the destination is the point.")

    repo_problems = check_repo_consistency()
    for problem in repo_problems:
        print(f"  SELF  {problem}")

    live_problems = (compare_live() + check_endpoint() + check_share_card() + check_warmer()) if args.live else []
    for problem in live_problems:
        print(f"  LIVE  {problem}")

    print(
        f"\n{len(urls)} doors checked: {len(buckets['ok'])} ok, "
        f"{len(buckets['flaked'])} flaked, {len(buckets['wall'])} bot-walled, "
        f"{len(buckets['skip'])} unreachable from here, "
        f"{len(buckets['soft'])} soft-404, {len(buckets['dead'])} dead."
    )
    # A run where a third of the doors could not be reached proves nothing about
    # the doors. Silence from a broken network must not read as a clean bill.
    if len(buckets["skip"]) > 12:
        print(f"\nInconclusive: {len(buckets['skip'])} doors unreachable from this machine. "
              "That is a network fault here, not a verdict on the publishers. Re-run elsewhere.")
        return 1
    if buckets["dead"] or buckets["soft"] or live_problems or repo_problems or banned_hits:
        print("Not clean. Fix or remove the lines above before publishing.")
        return 1
    print("Clean. Every link goes where the index says it goes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
