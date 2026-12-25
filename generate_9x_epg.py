import datetime
import gzip
import xml.etree.ElementTree as ET
from xml.dom import minidom

CHANNELS_DATA = [
    {
        "id": "9XM.in",
        "name": "9XM",
        "name_local": "9एक्सएम",
        "lang_code": "hi",
        "category_2": "Bollywood Music",
        "logo": "https://wikimedia.org",
        "default_poster": "https://9xm.in",
        "slots": [
            ("00:00", "05:00", "9xm Raat Bhar", "A compilation of some of the most popular Hindi songs by famous recording artists, played in succession."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/43fd2db4f49312b1450d1539a8374d6d.jpg"),
            ("05:00", "06:00", "9XM Music Idhar Hai", "Hit songs composed by renowned artists and musicians played back-to-back along with popular animated jokes."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/144c7cdf54e9ccc095b77f97e005982a.jpg"),
            ("06:00", "07:00", "9XM Bazillion Views", "Most popular and best-loved Bollywood songs played back-to-back to entertain the audience."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/71a7203d97dae30fe85d3642863646e1.jpg"),
            ("07:00", "10:00", "9xm Fit - Hits", "Start your morning with high-energy Bollywood dance numbers and chartbusters featuring Bade-Chote.", "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/334d138dd20e42aa5f314915ec8c7899.jpg"),
            ("10:00", "11:00", "9XM Bazillion Views", "Most popular and best-loved Bollywood songs played back-to-back."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/71a7203d97dae30fe85d3642863646e1.jpg"),
            ("11:00", "13:00", "9XM Super Swag", "A curated collection of timeless and iconic Bollywood hits played in rapid succession."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/5c8b0d9b6e8ab1e5abfb84d05c92d130.jpg"),
            ("13:00", "16:00", "9XM Bazillion Views", "Most popular and best-loved Bollywood songs played back-to-back."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/71a7203d97dae30fe85d3642863646e1.jpg"),
            ("16:00", "17:00", "9XM Super Swag", "A curated collection of latest Bollywood chartbusters."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/5c8b0d9b6e8ab1e5abfb84d05c92d130.jpg"),
            ("17:00", "19:00", "9XM Bazillion Views", "Most popular Bollywood music videos with massive online views."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/71a7203d97dae30fe85d3642863646e1.jpg"),
            ("19:00", "20:00", "9XM Super Swag", "Evening party tracks and trending Hindi hits."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/5c8b0d9b6e8ab1e5abfb84d05c92d130.jpg"),
            ("20:00", "21:00", "9xm Shayarism", "Soothing and melodious romantic songs intertwined with soulful shayari."), "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/f3d918c541b2c643675a798f3a3c8c4b.jpg"),
            ("21:00", "24:00", "9XM Music Idhar Hai", "Back-to-back Bollywood hit songs with Bade-Chote and Bheegi Billi comedy gags.") "https://jiotvimages.cdn.jio.com/dare_images/shows/epgdata/71a7203d97dae30fe85d3642863646e1.jpg"),
        ]
    },
    {
        "id": "9XJalwa.in",
        "name": "9X Jalwa",
        "name_local": "9एक्स जलवा",
        "lang_code": "hi",
        "category_2": "Retro Bollywood",
        "logo": "https://wikimedia.org",
        "default_poster": "https://9xjalwa.in",
        "slots": [
            ("00:00", "06:00", "Raat Bhar", "Enjoy non-stop evergreen retro Hindi songs and golden melodies all night long."),
            ("06:00", "09:00", "Jalwa Classics", "A nostalgic collection of timeless 70s, 80s, and 90s Bollywood superhit songs."),
            ("09:00", "12:00", "Jalwa Housefull", "Back-to-back evergreen Hindi film hits featuring legendary stars and singers."),
            ("12:00", "15:00", "Love Forever", "Soulful romantic melodies from the golden era of Indian cinema."),
            ("15:00", "18:30", "Jalwa Classics", "Iconic Bollywood evergreen tracks and memorable musical hits."),
            ("18:30", "24:00", "Raat Bhar", "Non-stop evergreen Bollywood hits played in succession for retro music lovers.")
        ]
    },
    {
        "id": "9XJhakaas.in",
        "name": "9X Jhakaas",
        "name_local": "9एक्स झकास",
        "lang_code": "mr",
        "category_2": "Marathi Music",
        "logo": "https://9xjhakaas.in",
        "default_poster": "https://9xjhakaas.in",
        "slots": [
            ("00:00", "05:00", "SOLID HITS", "Non-stop compilation of the greatest Marathi superhit songs played back-to-back."),
            ("05:00", "07:00", "Bhaktinaad", "Melodious Marathi devotional tracks, Abhangs, and spiritual songs to start your morning."),
            ("07:00", "08:00", "Jhakaas Fit Hits", "High-energy Marathi dance numbers and peppy workout tracks featuring Chote-Bade."),
            ("08:00", "10:00", "Breakless Breakfast", "Fresh start with foot-tapping Marathi hit songs played back-to-back without breaks."),
            ("10:00", "11:00", "SOLID HITS", "Popular Marathi movie chartbusters and evergreen tracks."),
            ("11:00", "12:00", "Rapchik Swag", "Trendy and energetic Marathi songs composed and performed by renowned artists."),
            ("12:00", "13:00", "SOLID HITS", "Afternoon dose of top-rated Marathi cinema music."),
            ("13:00", "14:00", "Rapchik Swag", "Back-to-back peppy Marathi tracks with Chochya and Surmai comedy gags."),
            ("14:00", "15:00", "SOLID HITS", "Best-loved Marathi melodies and blockbuster songs."),
            ("15:00", "16:00", "Rapchik Swag", "Upbeat Marathi songs and youth favorites."),
            ("16:00", "17:00", "SOLID HITS", "Iconic Marathi musical hits played in succession."),
            ("17:00", "19:00", "Breakless - Jhakaas Hits", "Evening non-stop Marathi hit songs and humorous animated segments."),
            ("19:00", "20:00", "SOLID HITS", "Prime-time compilation of chart-topping Marathi songs."),
            ("20:00", "21:00", "Rapchik Swag", "Superhit Marathi party and dance tracks."),
            ("21:00", "22:00", "Party De", "High-voltage Marathi DJ and party numbers to groove all night."),
            ("22:00", "24:00", "Rapchik Swag", "Late-night Marathi hits and entertaining animated jokes.")
        ]
    },
    {
        "id": "9XTashan.in",
        "name": "9X Tashan",
        "name_local": "9एक्स टशन",
        "lang_code": "pa",
        "category_2": "Punjabi Music",
        "logo": "https://9xtashan.in",
        "default_poster": "https://9xtashan.in",
        "slots": [
            ("00:00", "05:00", "Saari Raat", "Non-stop compilation of popular Punjabi hit songs played back-to-back all night."),
            ("05:00", "06:00", "9x Tashan Shukrana", "Soulful Punjabi devotional tracks, Shabads, and spiritual melodies."),
            ("06:00", "07:00", "Promotional", "Special music promos and upcoming Punjabi track previews."),
            ("07:00", "08:00", "Fithit Show", "Energetic Punjabi bhangra and workout beats to kick off your morning."),
            ("08:00", "09:00", "Ghaint Morning", "Fresh and lively Punjabi morning hits to set the mood for the day."),
            ("09:00", "10:00", "9x Tashan Reelstar", "Trending Punjabi songs and viral social media reel chartbusters."),
            ("10:00", "11:00", "Tashan Da Double Punch", "Double dose of back-to-back Punjabi blockbuster tracks."),
            ("11:00", "12:00", "9x Tashan Super Swag", "Stylish and swaggy Punjabi hits featuring top artists."),
            ("12:00", "12:30", "Bade-Chote's Playlist", "Handpicked Punjabi chartbusters with hilarious Bade-Chote comedy gags."),
            ("12:30", "13:00", "Tashan Da Punch", "Power-packed Punjabi songs played in rapid succession."),
            ("13:00", "14:00", "Ullu Da Patha's Playlist", "Crazy and fun Punjabi tracks curated by Ullu Da Patha."),
            ("14:00", "14:30", "Tashan Da Punch", "Non-stop Punjabi hits for your afternoon entertainment."),
            ("14:30", "15:00", "Ullu Da Patha's Playlist", "Entertaining Punjabi music videos and funny animated shorts."),
            ("15:00", "16:00", "9X Tashan Super Dhakkad", "High-energy, bass-boosted Punjabi tracks and youth anthems."),
            ("16:00", "17:00", "9x Tashan Ai Wala Show", "Next-gen curated Punjabi music hits and entertainment."),
            ("17:00", "17:30", "Bade-Chote's Playlist", "Evening superhit Punjabi songs with classic animated humor."),
            ("17:30", "19:00", "Yaaran Di Gedi", "Ultimate Punjabi driving and cruising tracks for your evening gedi."),
            ("19:00", "20:00", "9x Tashan Cypher", "Best of Punjabi hip-hop, rap, and urban beats."),
            ("20:00", "21:00", "9x Tashan Shayarism", "Soulful romantic Punjabi songs intertwined with heart-touching shayari."),
            ("21:00", "22:00", "Bade-Chote's Playlist", "Prime-time Punjabi hits with non-stop laughs."),
            ("22:00", "22:30", "Tashan Da Punch", "Top trending Punjabi tracks of the day."),
            ("22:30", "23:00", "Bade-Chote's Playlist", "Popular Punjabi melodies and animated comedy."),
            ("23:00", "24:00", "9x Tashan Shayarism", "Late-night romantic Punjabi ballads and soothing shayari.")
        ]
    }
]

def generate_combined_epg(days=7):
    tv = ET.Element("tv", {
        "generator-info-name": "9X-Network-EPG",
        "source-info-name": "9XM, 9X Jalwa, 9X Jhakaas & 9X Tashan TV Guide"
    })

    for ch in CHANNELS_DATA:
        channel = ET.SubElement(tv, "channel", {"id": ch["id"]})
        ET.SubElement(channel, "display-name", {"lang": "en"}).text = ch["name"]
        ET.SubElement(channel, "display-name", {"lang": ch["lang_code"]}).text = ch["name_local"]
        ET.SubElement(channel, "icon", {"src": ch["logo"]})

    ist_now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
    start_date = ist_now.date()

    for day_offset in range(days):
        current_date = start_date + datetime.timedelta(days=day_offset)
        date_prefix = current_date.strftime("%Y%m%d")
        next_date = current_date + datetime.timedelta(days=1)
        next_date_prefix = next_date.strftime("%Y%m%d")

        for ch in CHANNELS_DATA:
            for slot in ch["slots"]:
                start_hm, stop_hm, title, desc = slot[:4]
                poster_url = slot[4] if len(slot) > 4 and slot[4] else ch["default_poster"]

                start_ts = f"{date_prefix}{start_hm.replace(':', '')}00 +0530"
                if stop_hm == "24:00":
                    stop_ts = f"{next_date_prefix}000000 +0530"
                else:
                    stop_ts = f"{date_prefix}{stop_hm.replace(':', '')}00 +0530"

                prog = ET.SubElement(tv, "programme", {
                    "start": start_ts,
                    "stop": stop_ts,
                    "channel": ch["id"]
                })
                ET.SubElement(prog, "title", {"lang": "en"}).text = title
                ET.SubElement(prog, "desc", {"lang": "en"}).text = desc
                ET.SubElement(prog, "category", {"lang": "en"}).text = "Music"
                ET.SubElement(prog, "category", {"lang": "en"}).text = ch["category_2"]
                ET.SubElement(prog, "icon", {"src": poster_url})
                rating = ET.SubElement(prog, "rating", {"system": "IN"})
                ET.SubElement(rating, "value").text = "U"

    xml_bytes = minidom.parseString(ET.tostring(tv)).toprettyxml(indent="  ", encoding="utf-8")

    with open("epg.xml", "wb") as f:
        f.write(xml_bytes)

    with gzip.open("epg.xml.gz", "wb") as f_gz:
        f_gz.write(xml_bytes)

    print("Success: epg.xml and epg.xml.gz generated!")

if __name__ == "__main__":
    generate_combined_epg(days=7)
