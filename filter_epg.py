import gzip
import urllib.request
import xml.etree.ElementTree as ET

url = "https://epgshare01.online/epgshare01/epg_ripper_US2.xml.gz"
target_channels = {
    "AAPKA.Colors.US.us2",
    "Sony.KAL.us2",
    "Zee.TV.us2"
}

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as response:
    xml_data = gzip.decompress(response.read())

root = ET.fromstring(xml_data)
new_root = ET.Element("tv")

for elem in root:
    if elem.tag == "channel" and elem.attrib.get("id") in target_channels:
        new_root.append(elem)
    elif elem.tag == "programme" and elem.attrib.get("channel") in target_channels:
        new_root.append(elem)

tree = ET.ElementTree(new_root)
ET.indent(tree, space="  ", level=0)
tree.write("epg.xml", encoding="utf-8", xml_declaration=True)
