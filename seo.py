# -*- coding: utf-8 -*-
"""Генерує robots.txt і sitemap.xml із даних у data/index.js.

   Карта сайту містить головну, 27 розділів (?c=) і всі молитви (?m=) —
   застосунок розуміє обидва параметри й відкриває відповідний екран.
   BASE — адреса, за якою сайт опубліковано.
"""
import io, os, re, json, datetime

BASE = "https://skytiger777.github.io/jesus/"
ROOT = "https://skytiger777.github.io/jesus/"

os.chdir(os.path.dirname(os.path.abspath(__file__)))
today = datetime.date.today().isoformat()

src = io.open("data/index.js", encoding="utf-8").read()
data = {
    "cats":  json.loads(re.search(r"cats:(\[.*?\]),subs:", src, re.S).group(1)),
    "items": json.loads(re.search(r"items:(\[.*\])\};", src, re.S).group(1)),
}

io.open("robots.txt", "w", encoding="utf-8").write(
    "# robots.txt — Молитовник\n"
    "User-agent: *\n"
    "Allow: /\n"
    "Disallow: /*?q=\n"
    "Crawl-delay: 1\n\n"
    "Sitemap: " + ROOT + "sitemap.xml\n")

def url(loc, pri, freq):
    return ("  <url>\n"
            "    <loc>%s</loc>\n"
            "    <lastmod>%s</lastmod>\n"
            "    <changefreq>%s</changefreq>\n"
            "    <priority>%s</priority>\n"
            "  </url>" % (loc.replace("&", "&amp;"), today, freq, pri))

rows = ['<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        url(BASE, "1.0", "weekly")]
for c in data["cats"]:
    rows.append(url(BASE + "?c=" + c["id"], "0.8", "monthly"))
for it in data["items"]:
    rows.append(url(BASE + "?m=" + it[0], "0.6", "yearly"))
rows.append("</urlset>")

io.open("sitemap.xml", "w", encoding="utf-8").write("\n".join(rows) + "\n")

print("robots.txt — готово")
print("sitemap.xml — %d URL (1 головна + %d розділів + %d молитов)"
      % (len(data["cats"]) + len(data["items"]) + 1, len(data["cats"]), len(data["items"])))
print("розмір sitemap.xml: %.0f КБ" % (os.path.getsize("sitemap.xml") / 1024))
