"""Point outlets at the feeds they actually publish to.

N12's address was a sports feed abandoned in September; walla's was a page of the
day before yesterday; shakuf's had a trailing slash its server refuses. Measured
by worker/feed_discover.py, which reports how old a feed's newest item is.

N12 is now every mako news feed that is still moving, and then mako's news
sitemap, which is the only place politics is published at all (news-politics.xml
answers 404). The feeds come first so their version of an article, the one with
a standfirst, is the one kept; the sitemap fills in the rest, and scraping.py
keeps only its news- sections and knows an article by its id, whichever section
it was filed under.

Channel 13 is read by worker/site_scrapers.py - its news page, and then this
sitemap, which is rebuilt too rarely to be the only source - so the address here
is a record of where it lives rather than what the ingest reads.

Kikar HaShabbat moved its feed to a.kikar.co.il, whose robots.txt now refuses
every crawler (December 2026), so nothing came from it after the 2nd. Its own
site leaves its news sitemap open to every crawler, and that is what it reads now.

    ./run-job.sh haezrach-hakatan /app/migrate/fix_feeds.py            every outlet here
    ./run-job.sh haezrach-hakatan /app/migrate/fix_feeds.py "כיכר השבת"  only the ones named
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from store import db

MAKO = "https://rcs.mako.co.il/rss/"

FIX = {
    "N12": [MAKO + "news-israel.xml",
            MAKO + "news-military.xml",
            MAKO + "news-world.xml",
            MAKO + "news-law.xml",
            MAKO + "news-money.xml",
            "https://www.mako.co.il/SiteMap/mako_news/1.xml.gz"],
    "ערוץ 13": ["https://13tv.co.il/Services/sitemapGenerator/xmls/news_sitemap.xml"],
    "וואלה": ["https://rss.walla.co.il/feed/1?type=main"],
    "שקוף": ["https://shakuf.co.il/feed"],
    "כיכר השבת": ["https://www.kikar.co.il/news-sitemap.xml"],
}

# the outlets named on the command line, or every one above
only = set(sys.argv[1:]) or set(FIX)
FIX = {name: feeds for name, feeds in FIX.items() if name in only}
for name in only - set(FIX):
    print(f"! {name!r} is not in this script - nothing changed for it")

found = set()
for site in db.all_sites():
    feeds = FIX.get(site["name"])
    if not feeds:
        continue
    db.save_site(site["id"], {"feeds": feeds, "domain": feeds[0]})
    found.add(site["name"])
    print(f"{site['name']}: {len(feeds)} feed(s) -> {feeds[0]}")
for name in FIX.keys() - found:
    print(f"! no outlet named {name!r} - nothing changed for it")
