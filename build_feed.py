"""Construit le site du podcast (flux RSS + page d'accueil) dans un dossier de sortie.

Seuls les épisodes dont la date de publication est passée sont copiés et listés :
un épisode programmé n'apparaît ni dans le flux ni sur le site avant son heure.

Usage : python build_feed.py --out _site [--now 2027-01-04T08:00:00+01:00]
"""
import argparse
import html
import json
import os
import shutil
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))


def hms(seconds):
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def build(out, now, preview=False):
    """preview=True : flux de test feed-preview.xml avec tous les épisodes, bloqué pour les annuaires."""
    with open(os.path.join(ROOT, "podcast.json"), encoding="utf-8") as f:
        p = json.load(f)
    base = p["site_url"].rstrip("/")
    os.makedirs(os.path.join(out, "episodes"), exist_ok=True)
    shutil.copy(os.path.join(ROOT, p["cover"]), os.path.join(out, p["cover"]))

    published = []
    for ep in p["episodes"]:
        when = datetime.fromisoformat(ep["publish_at"])
        if when > now and not preview:
            continue
        src = os.path.join(ROOT, ep["file"])
        shutil.copy(src, os.path.join(out, ep["file"]))
        published.append({**ep, "when": when, "size": os.path.getsize(src)})
    published.sort(key=lambda e: e["when"], reverse=True)

    cover_url = f"{base}/{p['cover']}"
    items = []
    for ep in published:
        url = f"{base}/{ep['file']}"
        items.append(f"""    <item>
      <title>{escape(ep['title'])}</title>
      <description>{escape(ep['description'])}</description>
      <itunes:summary>{escape(ep['description'])}</itunes:summary>
      <enclosure url="{escape(url)}" length="{ep['size']}" type="audio/mpeg"/>
      <guid isPermaLink="false">{ep.get('guid') or f"kx-change-explique-ep{ep['number']:03d}"}</guid>
      <pubDate>{format_datetime(ep['when'].astimezone(timezone.utc))}</pubDate>
      <itunes:duration>{hms(ep['duration_seconds'])}</itunes:duration>
{f"      <itunes:episode>{ep['number']}</itunes:episode>{chr(10)}" if ep['number'] else ""}      <itunes:episodeType>{ep.get('type', 'full')}</itunes:episodeType>
      <itunes:explicit>{'true' if p['explicit'] else 'false'}</itunes:explicit>
      <itunes:image href="{escape(cover_url)}"/>
    </item>""")

    last = published[0]["when"] if published else now
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{escape(('[TEST] ' if preview else '') + p['title'])}</title>
    <link>{escape(base)}/</link>
    <atom:link href="{escape(base)}/{'feed-preview.xml' if preview else 'feed.xml'}" rel="self" type="application/rss+xml"/>
    <language>{p['language']}</language>
    <copyright>{escape(p['copyright'])}</copyright>
    <description>{escape(p['description'])}</description>
    <lastBuildDate>{format_datetime(last.astimezone(timezone.utc))}</lastBuildDate>
    <itunes:subtitle>{escape(p['subtitle'])}</itunes:subtitle>
    <itunes:summary>{escape(p['description'])}</itunes:summary>
    <itunes:author>{escape(p['author'])}</itunes:author>
    <itunes:owner>
      <itunes:name>{escape(p['owner_name'])}</itunes:name>
      <itunes:email>{escape(p['owner_email'])}</itunes:email>
    </itunes:owner>
    <itunes:image href="{escape(cover_url)}"/>
    <image><url>{escape(cover_url)}</url><title>{escape(p['title'])}</title><link>{escape(base)}/</link></image>
    <itunes:category text="{escape(p['category'])}">
      <itunes:category text="{escape(p['subcategory'])}"/>
    </itunes:category>
    <itunes:explicit>{'true' if p['explicit'] else 'false'}</itunes:explicit>
    <itunes:type>episodic</itunes:type>
{'    <itunes:block>Yes</itunes:block>' + chr(10) if preview else ''}{chr(10).join(items)}
  </channel>
</rss>
"""
    with open(os.path.join(out, "feed-preview.xml" if preview else "feed.xml"), "w", encoding="utf-8") as f:
        f.write(feed)
    if preview:
        return [e["title"] for e in published]

    rows = "\n".join(
        f"<article><h2>{html.escape(e['title'])}</h2>"
        f"<p class='d'>{e['when'].strftime('%d/%m/%Y')} · {hms(e['duration_seconds'])}</p>"
        f"<audio controls preload='none' src='{html.escape(e['file'])}'></audio>"
        f"<p>{html.escape(e['description']).replace(chr(10), '<br>')}</p></article>"
        for e in published
    ) or "<p>Premier épisode le lundi 4 janvier 2027.</p>"
    page = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(p['title'])}</title>
<link rel="alternate" type="application/rss+xml" title="{html.escape(p['title'])}" href="feed.xml">
<style>body{{font-family:system-ui,sans-serif;background:#0b1220;color:#e8ebf2;max-width:760px;margin:0 auto;padding:32px 20px}}
img{{width:220px;border-radius:12px}}h1{{color:#f2a900;margin:.4em 0 .1em}}a{{color:#f2a900}}
article{{border-top:1px solid #24304a;padding:18px 0}}audio{{width:100%}}.d{{color:#9aa4b8}}</style></head>
<body><img src="{p['cover']}" alt="Pochette"><h1>{html.escape(p['title'])}</h1>
<p>{html.escape(p['subtitle'])}</p><p><a href="feed.xml">Flux RSS</a></p>
{rows}
<p class="d">{html.escape(p['copyright'])} · Contenu pédagogique, pas un conseil financier.</p></body></html>
"""
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    return [e["title"] for e in published]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="_site")
    ap.add_argument("--now", help="date ISO pour tester une publication future")
    a = ap.parse_args()
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    titles = build(a.out, now)
    print(f"{len(titles)} épisode(s) publié(s) :", *titles, sep="\n- ")
    # Flux de test (tous les épisodes, bloqué pour les annuaires) : à ouvrir dans une appli de podcast.
    # L'index.html n'est pas réécrit : la page publique reste celle du flux officiel.
    build(a.out, now, preview=True)
