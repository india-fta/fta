import urllib.request
import gzip
import xml.etree.ElementTree as ET
import os

# Yahan apne sabhi EPG links dalein (.xml ya .xml.gz)
EPG_URLS = [
    "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_SG1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_UK1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_US2.xml.gz",
]

def fetch_and_parse(url):
    print(f"Downloading: {url}")
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as response:
        content = response.read()
        # Agar file .gz compressed hai toh decompress karein
        if url.endswith('.gz') or response.info().get('Content-Encoding') == 'gzip':
            content = gzip.decompress(content)
        return ET.fromstring(content)

def main():
    # Naya root <tv> tag banayein
    merged_tv = ET.Element("tv", {"generator-info-name": "GitHub-EPG-Merger"})
    added_channels = set()

    for url in EPG_URLS:
        try:
            root = fetch_and_parse(url)
            
            # Channels add karein (duplicate IDs skip karein)
            for channel in root.findall('channel'):
                ch_id = channel.get('id')
                if ch_id and ch_id not in added_channels:
                    merged_tv.append(channel)
                    added_channels.add(ch_id)
            
            # Saare programmes add karein
            for programme in root.findall('programme'):
                merged_tv.append(programme)
                
        except Exception as e:
            print(f"Error processing {url}: {e}")

    # Final XML data tayyar karein
    tree = ET.ElementTree(merged_tv)
    
    # 1. Uncompressed epg.xml save karein
    tree.write("epg.xml", encoding="utf-8", xml_declaration=True)
    
    # 2. Compressed epg.xml.gz save karein
    with open("epg.xml", "rb") as f_in:
        with gzip.open("epg.xml.gz", "wb") as f_out:
            f_out.writelines(f_in)
            
    print("EPG successfully merged!")

if __name__ == "__main__":
    main()
