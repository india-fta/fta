import gzip
import urllib.request
import xml.etree.ElementTree as ET

urls = [
    "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_UK1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_US2.xml.gz",
]

# अपने चैनल्स की लिस्ट यहाँ अपडेट करें
target_channels = {
    "AAPKA.Colors.US.us2",
    "Sony.KAL.us2",
    "Zee.TV.us2",
    "All.Time.Movies.Tv.in2",
    "9XM.in",
    "MAX.HD",
    "Sony.Max.SD",
    "Zee.TV.HD.uk",
}

merged_root = ET.Element("tv")
merged_root.set("generator-info-name", "GitHub Custom EPG")

found_channels = set()

for url in urls:
    print(f"Fetching {url}...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as response:
        with gzip.GzipFile(fileobj=response) as uncompressed:
            root = ET.parse(uncompressed).getroot()

            for channel in root.findall("channel"):
                ch_id = channel.get("id")
                if ch_id in target_channels and ch_id not in found_channels:
                    merged_root.append(channel)
                    found_channels.add(ch_id)

            for programme in root.findall("programme"):
                if programme.get("channel") in target_channels:
                    merged_root.append(programme)

tree_out = ET.ElementTree(merged_root)
ET.indent(tree_out, space="  ")

# दोनों फॉर्मेट में सेव करें
tree_out.write("filtered_epg.xml", encoding="utf-8", xml_declaration=True)
with gzip.open("filtered_epg.xml.gz", "wb") as f_out:
    tree_out.write(f_out, encoding="utf-8", xml_declaration=True)

print(f"Done! Matched: {found_channels}")
missing = target_channels - found_channels
if missing:
    print(f"Warning - Missing IDs: {missing}")
