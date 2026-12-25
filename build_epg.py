import gzip
import urllib.request
import xml.etree.ElementTree as ET

# 1. सोर्स URLs (आप इसमें और भी EPG लिंक्स जोड़ सकते हैं)
urls = [
    "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_UK1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_US2.xml.gz"
]

# 2. यदि सभी चैनल्स का EPG चाहिए तो FILTER_ENABLED = False रखें।
# यदि सिर्फ़ चुने हुए चैनल्स चाहिए तो True करें और नीचे लिस्ट में नाम डालें।
FILTER_ENABLED = False

target_channels = {
    "AAPKA.Colors.US.us2",
    "Sony.KAL.us2",
    "Zee.TV.us2",
    "9XM.in",
    "MAX.HD",
    "Sony.Max.SD"
}

merged_root = ET.Element("tv")
merged_root.set("generator-info-name", "FTA Custom EPG")

found_channels = set()

for url in urls:
    print(f"Downloading: {url}...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            with gzip.GzipFile(fileobj=response) as uncompressed:
                root = ET.parse(uncompressed).getroot()

                for channel in root.findall("channel"):
                    ch_id = channel.get("id")
                    if not FILTER_ENABLED or ch_id in target_channels:
                        if ch_id not in found_channels:
                            merged_root.append(channel)
                            found_channels.add(ch_id)

                for programme in root.findall("programme"):
                    ch_id = programme.get("channel")
                    if not FILTER_ENABLED or ch_id in target_channels:
                        merged_root.append(programme)
    except Exception as e:
        print(f"Error fetching {url}: {e}")

tree_out = ET.ElementTree(merged_root)
ET.indent(tree_out, space="  ")

# आपकी 'fta' रिपॉजिटरी में फ़ाइलें सेव करना
with gzip.open("epg.xml.gz", "wb") as f_out:
    tree_out.write(f_out, encoding="utf-8", xml_declaration=True)

print(f"Success! Total Channels Added: {len(found_channels)}")

