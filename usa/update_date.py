import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from copy import deepcopy

FILE = "usa/epg.xml"
DAYS = 5

tree = ET.parse(FILE)
root = tree.getroot()
progs = root.findall("programme")

def parse(s):
    return datetime.strptime(s.strip(), "%Y%m%d%H%M%S %z")

def fmt(dt):
    return dt.strftime("%Y%m%d%H%M%S %z")

# Sabse purani date pakdo, usko aaj pe le aao
starts = [parse(p.get("start")) for p in progs]
old_date = min(starts).date()
today = datetime.now(timezone.utc).date()
shift = timedelta(days=(today - old_date).days)

for p in progs:
    p.set("start", fmt(parse(p.get("start")) + shift))
    p.set("stop", fmt(parse(p.get("stop")) + shift))

# Ab wahi program 5 din tak copy karo
base = [deepcopy(p) for p in progs]
for p in progs:
    root.remove(p)

for d in range(DAYS):
    for p in base:
        n = deepcopy(p)
        n.set("start", fmt(parse(n.get("start")) + timedelta(days=d)))
        n.set("stop", fmt(parse(n.get("stop")) + timedelta(days=d)))
        root.append(n)

tree.write(FILE, encoding="utf-8", xml_declaration=True)
print("Ho gaya, 5 din ka EPG ban gaya")
