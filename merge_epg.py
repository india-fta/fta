import gzip
import os
import urllib.request
import xml.etree.ElementTree as ET

# Yahan apne saare EPG links (link1, 2, 3, 4, 5, 6, 7) daalein
# Yeh script .xml aur .xml.gz dono tarah ke links ko support karti hai
EPG_LINKS = [
    "https://example.com",
    "https://example.com",
    "https://example.com",
    "https://example.com",
    "https://example.com",
    "https://example.com",
    "https://example.com",
]

tv_root = ET.Element("tv", {"generator-info-name": "Merged-EPG-Builder"})
seen_channels = set()

for idx, url in enumerate(EPG_LINKS, start=1):
    try:
        print(f"[{idx}/{len(EPG_LINKS)}] Downloading: {url}")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw_data = resp.read()

        # Agar file .gz format mein hai toh automatic decompress karein
        if url.endswith(".gz") or raw_data[:2] == b"\x1f\x8b":
            xml_data = gzip.decompress(raw_data)
        else:
            xml_data = raw_data

        src_root = ET.fromstring(xml_data)

        # Channels copy karein (duplicate channel IDs ko skip karte hue)
        for ch in src_root.findall("channel"):
            cid = ch.get("id")
            if cid and cid not in seen_channels:
                seen_channels.add(cid)
                tv_root.append(ch)

        # Saare programs aur unki program pics (<icon>) copy karein
        for prog in src_root.findall("programme"):
            tv_root.append(prog)

    except Exception as e:
        print(f"Error downloading {url}: {e}")

os.makedirs("epgshare01", exist_ok=True)
out_bytes = ET.tostring(tv_root, encoding="utf-8", xml_declaration=True)

# 1. Normal epg.xml save karein
with open("epgshare01/epg.xml", "wb") as f:
    f.write(out_bytes)

# 2. Compressed epg.xml.gz bhi save karein
with gzip.open("epgshare01/epg.xml.gz", "wb") as f:
    f.write(out_bytes)

print("Success! epgshare01/epg.xml aur epgshare01/epg.xml.gz dono ban gaye.")
