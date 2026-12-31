import gzip
import urllib.request
import xml.etree.ElementTree as ET

CHANNELS = [
    ("IN1", "9XM.in", "9XM.in@SD", "9XM"),
    ("UK1", "Aastha.uk", "Aastha.uk@SD", "Aastha UK"),
    ("UK1", "Colors.Cineplex.uk", "ColorsCineplex.uk@SD", "Colors Cineplex UK"),
    ("UK1", "Colors.Rishtey.uk", "ColorsRishtey.uk@SD", "Colors Rishtey UK"),
    ("IN2", "Goldmines.Bollywood.Today.in", "GoldminesBollywood.in@SD", "Goldmines Bollywood"),
    ("IN1", "Sony.aath.in", "SonyAath.in@SD", "Sony Aath"),
    ("IN1", "Set.SD.in", "SET.in@SD", "SET"),
    ("IN1", "SET.HD.in", "SET.in@HD", "SET HD"),
    ("IN1", "Sony.BBC.Earth.SD.in", "SonyBBCEarth.in@SD", "Sony BBC Earth"),
    ("IN4", "SONY.BBC.EARTH.HD.in", "SonyBBCEarth.in@HD", "Sony BBC Earth HD"),
    ("US2", "Sony.KAL.us2", "SonyKal.us@SD", "Sony Kal USA"),
    ("IN1", "Sony.Marathi.SD.in", "SonyMarathi.in@SD", "Sony Marathi"),
    ("IN2", "Sony.Max.1.Tv.Channel.Today.in2", "SonyMax1.in@SD", "Sony Max 1"),
    ("IN1", "Sony.MAX2.in", "SonyMax2.in@SD", "Sony Max 2"),
    ("IN4", "MAX.HD.in", "SonyMax.in@HD", "Sony Max HD"),
    ("IN1", "Sony.Max.SD.in", "SonyMax.in@SD", "Sony Max"),
    ("SG1", "SONY.MAX.sg", "SonyMax.sg@SD", "Sony Max SG"),
    ("IN4", "SONY.PAL.in", "SonyPal.in@SD", "Sony Pal"),
    ("IN1", "Sony.Pix.HD.in", "SonyPix.in@HD", "Sony Pix HD"),
    ("IN4", "SONY.PIX.in", "SonyPix.in@SD", "Sony Pix"),
    ("IN4", "SAB.HD.in", "SonySAB.in@HD", "Sony SAB HD"),
    ("IN4", "SONY.SAB.in", "SonySAB.in@SD", "Sony SAB"),
    ("IN1", "Sony.Ten.1.HD.in", "SonySportsTen1.in@HD", "Sony Sports Ten 1 HD"),
    ("IN1", "Sony.Ten.1.in", "SonySportsTen1.in@SD", "Sony Sports Ten 1"),
    ("IN1", "Sony.Ten.2.HD.in", "SonySportsTen2.in@HD", "Sony Sports Ten 2 HD"),
    ("IN4", "SONY.SPORTS.TEN.2.in", "SonySportsTen2.in@SD", "Sony Sports Ten 2"),
    ("IN1", "Sony.Ten.3.HD.Hindi.in", "SonySportsTen3Hindi.in@HD", "Sony Sports Ten 3 Hindi HD"),
    ("IN1", "Sony.Ten.3.Hindi.in", "SonySportsTen3Hindi.in@SD", "Sony Sports Ten 3 Hindi"),
    ("IN1", "Sony.Ten.4.Tamil.in", "SonySportsTen4Tamil.in@SD", "Sony Sports Ten 4 Tamil"),
    ("IN1", "Sony.Ten.4.Telugu.in", "SonySportsTen4Telugu.in@SD", "Sony Sports Ten 4 Telugu"),
    ("IN1", "Sony.Ten.5.HD.in", "SonySportsTen5.in@HD", "Sony Sports Ten 5 HD"),
    ("IN1", "Sony.Ten.5.in", "SonySportsTen5.in@SD", "Sony Sports Ten 5"),
    ("IN1", "Sony.Vizha.in", "SonyVizha.in@SD", "Sony Vizha"),
    ("IN1", "Sony.Wah.in", "SonyWah.in@SD", "Sony Wah"),
    ("IN1", "Sony.Yay.Hindi.in", "SonyYayHindi.in@SD", "Sony Yay Hindi"),
    ("IN1", "Sony.Yay.Tamil.in", "SonyYayTamil.in@SD", "Sony Yay Tamil"),
    ("IN1", "Sony.Yay.Telugu.in", "SonyYayTelugu.in@SD", "Sony Yay Telugu"),
    ("UK1", "Utsav.Bharat.uk", "StarBharat.uk@SD", "Star Bharat UK"),
    ("UK1", "Utsav.Plus.HD.uk", "StarPlus.uk@SD", "Star Plus UK"),
    ("UK1", "Zee.TV.HD.uk", "ZeeTV.uk@HD", "Zee TV HD UK"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive"
}

def download_epg(tag):
    urls = [
        f"https://epgshare01.online/epgshare01/epg_ripper_{tag}.xml.gz",
        f"http://epgshare01.online/epgshare01/epg_ripper_{tag}.xml.gz"
    ]
    for url in urls:
        try:
            print("Trying:", url)
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return gzip.decompress(resp.read())
        except Exception as e:
            print(f"Failed ({url}): {e}")
    return None

tv_root = ET.Element("tv", {"generator-info-name": "Custom-IN-EPG"})

tags_needed = {}
for tag, src_id, out_id, name in CHANNELS:
    tags_needed.setdefault(tag, []).append((src_id, out_id, name))

total_progs = 0

for tag, ch_list in tags_needed.items():
    xml_data = download_epg(tag)
    if not xml_data:
        print(f"Skipping {tag} due to download failure.")
        continue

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
            total_progs += 1

print(f"Total programmes matched: {total_progs}")

if total_progs > 0:
    out_bytes = ET.tostring(tv_root, encoding="utf-8", xml_declaration=True)
    with open("epg.xml", "wb") as f:
        f.write(out_bytes)
    with gzip.open("epg.xml.gz", "wb") as f:
        f.write(out_bytes)
    print("Done! epg.xml and epg.xml.gz updated successfully.")
else:
    print("Warning: 0 programmes matched! Files were not overwritten.")
    
