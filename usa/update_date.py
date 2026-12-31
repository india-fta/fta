from copy import deepcopy
from datetime import datetime, timedelta, timezone
import xml.etree.ElementTree as ET

FILE = "usa/epg.xml"
DAYS = 5

tree = ET.parse(FILE)
root = tree.getroot()
progs = root.findall("programme")


def parse(s):
  return datetime.strptime(s.strip(), "%Y%m%d%H%M%S %z")


def fmt(dt):
  return dt.strftime("%Y%m%d%H%M%S %z")


if progs:
  starts = [parse(p.get("start")) for p in progs]
  old_date = min(starts).date()
  today = datetime.now(timezone.utc).date()

  # Sirf 1 din ke original shows alag nikalo
  base_progs = []
  seen = set()
  for p in progs:
    dt_start = parse(p.get("start"))
    if dt_start.date() == old_date:
      key = (p.get("channel"), p.get("start"), p.get("stop"))
      if key not in seen:
        seen.add(key)
        base_progs.append(deepcopy(p))

  # Purana data hatao
  for p in progs:
    root.remove(p)

  # Aaj se agle 5 din tak wahi shows same time par set karo
  shift = timedelta(days=(today - old_date).days)
  for d in range(DAYS):
    for p in base_progs:
      n = deepcopy(p)
      n.set("start", fmt(parse(n.get("start")) + shift + timedelta(days=d)))
      n.set("stop", fmt(parse(n.get("stop")) + shift + timedelta(days=d)))
      root.append(n)

  tree.write(FILE, encoding="utf-8", xml_declaration=True)
  print("Ho gaya! Sabhi shows agle 5 din ke liye same time par set ho gaye.")

