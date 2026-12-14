import json
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
}


def fetch_feed(feed_url: str, channel_name: str, channel_id: str, item_type: str) -> list[dict]:
    items = []
    req = urllib.request.Request(feed_url, headers={"User-Agent": "Mozilla/5.0"})

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            root = ET.fromstring(resp.read())
    except urllib.error.HTTPError as err:
        # Channels with no Shorts or no live streams may return 404 for UUSH/UULV
        if err.code == 404:
            return []
        raise

    for entry in root.findall("atom:entry", NS):
        video_id = entry.findtext("yt:videoId", default="", namespaces=NS)
        title = entry.findtext("atom:title", default="", namespaces=NS)
        published = entry.findtext("atom:published", default="", namespaces=NS)
        link_el = entry.find("atom:link[@rel='alternate']", NS)
        watch_url = link_el.attrib.get("href", "") if link_el is not None else ""

        resolved_type = "short" if "/shorts/" in watch_url else item_type

        items.append({
            "video_id": video_id,
            "type": resolved_type,
            "title": title,
            "channel_name": channel_name,
            "channel_id": channel_id,
            "published": published,
            "url": watch_url,
            "thumbnail": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
        })

    return items


def main():
    channels = json.loads(Path("channels.json").read_text(encoding="utf-8"))
    all_items = []
    seen_keys = set()

    for ch in channels:
        channel_id = ch["channel_id"]
        suffix = channel_id[2:] if channel_id.startswith("UC") else channel_id

        videos_url = f"https://www.youtube.com/feeds/videos.xml?playlist_id=UULF{suffix}"
        shorts_url = f"https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH{suffix}"

        entries = (
            fetch_feed(videos_url, ch["name"], channel_id, "video")
            + fetch_feed(shorts_url, ch["name"], channel_id, "short")
        )

        for item in entries:
            key = (item["type"], item["video_id"])
            if key not in seen_keys:
                seen_keys.add(key)
                all_items.append(item)

    all_items.sort(key=lambda v: v["published"], reverse=True)
    out_path = Path("docs/videos.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(all_items, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
