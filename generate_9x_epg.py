import datetime
import gzip
import xml.etree.ElementTree as ET
from xml.dom import minidom

# दोनों चैनलों का ओरिजिनल 24-घंटे का डेटा
CHANNELS_DATA = [
    {
        "id": "9xm.in",
        "name": "9XM",
        "name_hi": "9एक्सएम",
        "logo": "https://wikimedia.org",
        "default_poster": "https://9xm.in",
        "slots": [
            ("00:00", "05:00", "9xm Raat Bhar", "A compilation of some of the most popular Hindi songs by famous recording artists, played in succession."),
            ("05:00", "06:00", "9XM Music Idhar Hai", "Hit songs composed by renowned artists and musicians played back-to-back along with popular animated jokes."),
            ("06:00", "07:00", "9XM Bazillion Views", "Most popular and best-loved Bollywood songs played back-to-back to entertain the audience."),
            ("07:00", "10:00", "9xm Fit - Hits", "Start your morning with high-energy Bollywood dance numbers and chartbusters featuring Bade-Chote."),
            ("10:00", "11:00", "9XM Bazillion Views", "Most popular and best-loved Bollywood songs played back-to-back."),
            ("11:00", "13:00", "9XM Super Swag", "A curated collection of timeless and iconic Bollywood hits played in rapid succession."),
            ("13:00", "16:00", "9XM Bazillion Views", "Most popular and best-loved Bollywood songs played back-to-back."),
            ("16:00", "17:00", "9XM Super Swag", "A curated collection of latest Bollywood chartbusters."),
            ("17:00", "19:00", "9XM Bazillion Views", "Most popular Bollywood music videos with massive online views."),
            ("19:00", "20:00", "9XM Super Swag", "Evening party tracks and trending Hindi hits."),
            ("20:00", "21:00", "9xm Shayarism", "Soothing and melodious romantic songs intertwined with soulful shayari."),
            ("21:00", "23:59", "9XM Music Idhar Hai", "Back-to-back Bollywood hit songs with Bade-Chote and Bheegi Billi comedy gags.")
        ]
    },
    {
        "id": "9xjalwa.in",
        "name": "9X Jalwa",
        "name_hi": "9एक्स जलवा",
        "logo": "https://wikimedia.org",
        "default_poster": "https://9xjalwa.in",
        "slots": [
            ("00:00", "06:00", "Raat Bhar", "Enjoy non-stop evergreen retro Hindi songs and golden melodies all night long."),
            ("06:00", "09:00", "Jalwa Classics", "A nostalgic collection of timeless 70s, 80s, and 90s Bollywood superhit songs."),
            ("09:00", "12:00", "Jalwa Housefull", "Back-to-back evergreen Hindi film hits featuring legendary stars and singers."),
            ("12:00", "15:00", "Love Forever", "Soulful romantic melodies from the golden era of Indian cinema."),
            ("15:00", "18:30", "Jalwa Classics", "Iconic Bollywood evergreen tracks and memorable musical hits."),
            ("18:30", "23:59", "Raat Bhar", "Non-stop evergreen Bollywood hits played in succession for retro music lovers.")
        ]
    }
]

def split_into_30_min_slots(start_str, stop_str):
    fmt = "%H:%M"
    t1 = datetime.datetime.strptime(start_str, fmt)
    t2 = datetime.datetime.strptime(stop_str, fmt)
    slots = []
    while t1 < t2:
        next_t = t1 + datetime.timedelta(minutes=30)
        if next_t > t2:
            next_t = t2
        slots.append((t1.strftime("%H%M%S"), next_t.strftime("%H%M%S")))
        t1 = next_t
    return slots

def generate_combined_epg(days=7):
    tv = ET.Element("tv", {
        "generator-info-name": "9X-Network-EPG",
        "source-info-name": "9XM & 9X Jalwa TV Guide"
    })

    for ch in CHANNELS_DATA:
        channel = ET.SubElement(tv, "channel", {"id": ch["id"]})
        ET.SubElement(channel, "display-name", {"lang": "en"}).text = ch["name"]
        ET.SubElement(channel, "display-name", {"lang": "hi"}).text = ch["name_hi"]
        ET.SubElement(channel, "icon", {"src": ch["logo"]})

    # भारतीय समय (IST +05:30) के अनुसार आज की तारीख़ लें
    ist_now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    start_date = ist_now.date()

    for day_offset in range(days):
        current_date = start_date + datetime.timedelta(days=day_offset)
        date_prefix = current_date.strftime("%Y%m%d")

        for ch in CHANNELS_DATA:
            for start_hm, stop_hm, title, desc in ch["slots"]:
                for block_start, block_stop in split_into_30_min_slots(start_hm, stop_hm):
                    prog = ET.SubElement(tv, "programme", {
                        "start": f"{date_prefix}{block_start} +0530",
                        "stop": f"{date_prefix}{block_stop} +0530",
                        "channel": ch["id"]
                    })
                    ET.SubElement(prog, "title", {"lang": "en"}).text = title
                    ET.SubElement(prog, "desc", {"lang": "en"}).text = desc
                    ET.SubElement(prog, "category", {"lang": "en"}).text = "Music"
                    ET.SubElement(prog, "category", {"lang": "en"}).text = "Bollywood"
                    ET.SubElement(prog, "icon", {"src": ch["default_poster"]})
                    rating = ET.SubElement(prog, "rating", {"system": "IN"})
                    ET.SubElement(rating, "value").text = "U"

    xml_bytes = minidom.parseString(ET.tostring(tv)).toprettyxml(indent="  ", encoding="utf-8")

    with open("epg.xml", "wb") as f:
        f.write(xml_bytes)

    with gzip.open("epg.xml.gz", "wb") as f_gz:
        f_gz.write(xml_bytes)

if __name__ == "__main__":
    generate_combined_epg(days=7)
    
