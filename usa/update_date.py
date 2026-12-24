import re
import datetime
import os

# epg.xml isi folder me hai
path = os.path.join(os.path.dirname(__file__), "epg.xml")

text = open(path, encoding="utf-8").read()

dates = re.findall(r'(?:start|stop)="(\d{8})', text)
if not dates:
    print("Date nahi mili")
    raise SystemExit

first = min(dates)
file_date = datetime.datetime.strptime(first, "%Y%m%d").date()

# India time aaj ki date
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).date()
diff = (today - file_date).days

print("File date:", file_date)
print("Aaj ki date:", today)
print("Diff:", diff)

if diff == 0:
    print("Date pehle se aaj ki hai")
    raise SystemExit

def shift(m):
    d = datetime.datetime.strptime(m.group(2), "%Y%m%d").date()
    d = d + datetime.timedelta(days=diff)
    return m.group(1) + d.strftime("%Y%m%d")

# Sirf date badlegi, time aur program wahi rahega
text = re.sub(r'((?:start|stop)=")(\d{8})', shift, text)

open(path, "w", encoding="utf-8").write(text)
print("Ho gaya, date auto update ho gayi")
