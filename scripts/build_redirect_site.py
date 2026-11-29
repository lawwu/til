"""Build the redirect-only site that replaces lawwu.github.io/til/.

The notes moved to https://lawrencewu.net/til/ (same paths under /til/), so
GitHub Pages now serves only pointers there. GitHub Pages cannot send real
301s, so each old page is a stub with a canonical link, an instant meta
refresh, a script that keeps the #fragment, and a plain link for anyone with
both turned off. 404.html does the same for any other path (images, typos),
and index.xml tells feed readers where the feed went.

Usage: python3 scripts/build_redirect_site.py OUT_DIR
"""

import html
import sys
from datetime import datetime, timezone
from pathlib import Path

NEW = "https://lawrencewu.net/til/"
OLD_PREFIX = "/til/"  # lawwu.github.io/til/... is a project site under /til/

STUB = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved to lawrencewu.net/til</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({js_url} + location.hash);</script>
</head>
<body>
<p>Today I Learned has moved to <a href="{url}">{url}</a>.</p>
</body>
</html>
"""

# Any path GitHub Pages does not know lands here: map /til/<rest> to the same
# <rest> on the new site.
NOT_FOUND = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved to lawrencewu.net/til</title>
<meta name="robots" content="noindex">
<script>
  var p = location.pathname, pre = "{old_prefix}";
  var rest = p.indexOf(pre) === 0 ? p.slice(pre.length) : "";
  location.replace("{new}" + rest + location.search + location.hash);
</script>
</head>
<body>
<p>Today I Learned has moved to <a href="{new}">{new}</a>.</p>
</body>
</html>
"""

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
<title>til</title>
<link>{new}</link>
<description>Lawrence Wu's Today I Learned has moved to lawrencewu.net/til.</description>
<item>
<title>TIL has moved to lawrencewu.net/til</title>
<link>{new}</link>
<guid isPermaLink="false">til-moved-2026-11</guid>
<pubDate>{date}</pubDate>
<description>The notes now live at {new}. The new feed is {new}index.xml.</description>
</item>
</channel>
</rss>
"""


def stub(url: str) -> str:
    js = '"' + url.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return STUB.format(url=html.escape(url, quote=True), js_url=js)


def write(out: Path, rel: str, text: str) -> None:
    path = out / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    out = Path(sys.argv[1])
    repo = Path(__file__).resolve().parent.parent
    write(out, ".nojekyll", "")
    write(out, "index.html", stub(NEW))
    slugs = sorted(p.parent.name for p in (repo / "posts").glob("*/index.qmd"))
    for slug in slugs:
        write(out, f"posts/{slug}/index.html", stub(f"{NEW}posts/{slug}/"))
    write(out, "404.html", NOT_FOUND.format(old_prefix=OLD_PREFIX, new=NEW))
    date = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    write(out, "index.xml", FEED.format(new=NEW, date=date))
    print(f"wrote {len(slugs)} note stubs plus index, 404 and feed to {out}")


if __name__ == "__main__":
    main()
