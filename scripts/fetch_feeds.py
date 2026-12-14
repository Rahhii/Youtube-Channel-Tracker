import json
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
}

def main():
    channels = json.loads(Path("channels.json").read_text(encoding="utf-8"))
    videos = []

    for ch in channels:
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={ch['channel_id']}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            root = ET.fromstring(resp.read())

        for entry in root.findall("atom:entry", NS):
            video_id = entry.findtext("yt:videoId", default="", namespaces=NS)
            title = entry.findtext("atom:title", default="", namespaces=NS)
            published = entry.findtext("atom:published", default="", namespaces=NS)
            link_el = entry.find("atom:link[@rel='alternate']", NS)
            watch_url = link_el.attrib.get("href", "") if link_el is not None else ""

            videos.append({
                "video_id": video_id,
                "title": title,
                "channel_name": ch["name"],
                "channel_id": ch["channel_id"],
                "published": published,
                "url": watch_url,
                "thumbnail": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
            })

    videos.sort(key=lambda v: v["published"], reverse=True)
    out_path = Path("docs/videos.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(videos, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
