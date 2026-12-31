import gzip
import urllib.request
import xml.etree.ElementTree as ET

# 1. Apne pasandida channels aur unke source tags yahan rakhein
CHANNELS = [
    ("IN1", "9XM.in", "9XM.in", "9XM"),
    ("IN2", "Goldmines.Bollywood.Today.in", "GoldminesBollywood.in", "Goldmines Bollywood"),
    ("IN4", "SAB.HD.in", "SABHD.in", "SAB HD"),
    ("IN4", "SONY.SAB.in", "SonySAB.in", "SONY SAB"),
]

BASE_URL = "https://epgshare01.online_{}.xml.gz"

tv_root = ET.Element("tv", {"generator-info-name": "Custom-IN-EPG"})

# Tag ke hisab se channels group karein taaki har file sirf 1 baar download ho
tags_needed = {}
for tag, src_id, out_id, name in CHANNELS:
    tags_needed.setdefault(tag, []).append((src_id, out_id, name))

for tag, ch_list in tags_needed.items():
    url = BASE_URL.format(tag)
    print(f"Downloading {url}...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        xml_data = gzip.decompress(resp.read())

    src_root = ET.fromstring(xml_data)
    id_map = {src_id: (out_id, name) for src_id, out_id, name in ch_list}

    # Channel tags aur logos copy karein
    for ch in src_root.findall("channel"):
        cid = ch.get("id")
        if cid in id_map:
            out_id, _ = id_map[cid]
            ch.set("id", out_id)
            tv_root.append(ch)

    # Programs aur Program Pics (<icon>) copy karein
    for prog in src_root.findall("programme"):
        cid = prog.get("channel")
        if cid in id_map:
            out_id, _ = id_map[cid]
            prog.set("channel", out_id)
            tv_root.append(prog)

# Output ko epgshare01/epg_ripper_IN.xml.gz mein save karein
import os
os.makedirs("epgshare01", exist_ok=True)
out_bytes = ET.tostring(tv_root, encoding="utf-8", xml_declaration=True)
with gzip.open("epgshare01/epg_ripper_IN.xml.gz", "wb") as f:
    f.write(out_bytes)

print("Done! epgshare01/epg_ripper_IN.xml.gz created successfully.")
