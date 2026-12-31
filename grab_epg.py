import gzip
import os
import urllib.request
import xml.etree.ElementTree as ET

CHANNELS = [
    ("IN1", "9XM.in", "9XM.in@SD", "9XM"),
    ("UK1", "Aastha.uk", "Aastha.uk@SD", "Aastha UK"),
    ("UK1", "ColorsCineplex.uk", "ColorsCineplex.uk@SD", "Colors Cineplex UK"),
    ("UK1", "ColorsRishtey.uk", "ColorsRishtey.uk@SD", "Colors Rishtey UK"),
    ("IN2", "Goldmines.Bollywood.Today.in", "GoldminesBollywood.in@SD", "Goldmines Bollywood"),
    ("IN1", "Sony.aath.in", "SonyAath.in@SD", "Sony Aath"),
    ("IN1", "Set.SD.in", "SET.in@SD", "SET"),
    ("IN1", "SET.HD.in", "SET.in@HD", "SET HD"),
    ("IN1", "Sony.BBC.Earth.SD.in", "SonyBBCEarth.in@SD", "Sony BBC Earth"),
    ("IN1", "Sony.BBC.Earth.HD.English.in", "SonyBBCEarth.in@HD", "Sony BBC Earth HD"),
    ("US2", "Sony.KAL.us2", "SonyKal.us@HD", "Sony Kal HD USA"),
    ("IN1", "Sony.Marathi.SD.in", "SonyMarathi.in@SD", "Sony Marathi"),
    ("IN1", "SONY.MAX.1.in", "SonyMax1.in@SD", "Sony Max 1"),
    ("IN1", "Sony.MAX2.in", "SonyMax2.in@SD", "Sony Max 2"),
    ("IN1", "MAX.HD.in", "SonyMax.in@HD", "Sony Max HD"),
    ("IN1", "Sony.Max.SD.in", "SonyMax.in@SD", "Sony Max"),
    ("SG1", "SONY.MAX.sg", "SonyMax.sg@SD", "Sony Max"),
    ("IN1", "Sony.Pal.in", "SonyPal.in@SD", "Sony Pal"),
    ("IN1", "Sony.Pix.HD.in", "SonyPix.in@HD", "Sony Pix HD"),
    ("IN1", "SONY.PIX.in", "SonyPix.in@SD", "Sony Pix"),
    ("IN4", "SAB.HD.in", "SonySAB.in@HD", "Sony SAB HD"),
    ("IN4", "SONY.SAB.in", "SonySAB.in@SD", "Sony SAB"),
    ("UK1", "Zee.TV.HD.uk", "ZeeTV.uk@HD", "Zee TV HD UK"),
    
]

PART1 = "https://epgshare01"
PART2 = ".online/epgshare01/"
PART3 = "epg_ripper_{}.xml.gz"
BASE_URL = PART1 + PART2 + PART3

tv_root = ET.Element("tv", {"generator-info-name": "Custom-IN-EPG"})

tags_needed = {}
for tag, src_id, out_id, name in CHANNELS:
    tags_needed.setdefault(tag, []).append((src_id, out_id, name))

for tag, ch_list in tags_needed.items():
    url = BASE_URL.format(tag)
    print("Downloading:", url)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        xml_data = gzip.decompress(resp.read())

    src_root = ET.fromstring(xml_data)
    id_map = {src_id: (out_id, name) for src_id, out_id, name in ch_list}

    for ch in src_root.findall("channel"):
        cid = ch.get("id")
        if cid in id_map:
            out_id, _ = id_map[cid]
            ch.set("id", out_id)
            tv_root.append(ch)

    for prog in src_root.findall("programme"):
        cid = prog.get("channel")
        if cid in id_map:
            out_id, _ = id_map[cid]
            prog.set("channel", out_id)
            tv_root.append(prog)

os.makedirs("epgshare01", exist_ok=True)
out_bytes = ET.tostring(tv_root, encoding="utf-8", xml_declaration=True)
with open("epgshare01/epg.xml", "wb") as f:
    f.write(out_bytes)

print("Done! epgshare01/epg.xml created successfully.")
