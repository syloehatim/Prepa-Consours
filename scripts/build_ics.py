#!/usr/bin/env python3
"""Génère calendar.ics à partir de data.json (section « calendrier »).

Usage : python3 scripts/build_ics.py   (depuis la racine du dépôt)
"""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))

VTIMEZONE = """BEGIN:VTIMEZONE
TZID:Europe/Paris
BEGIN:DAYLIGHT
TZOFFSETFROM:+0100
TZOFFSETTO:+0200
TZNAME:CEST
DTSTART:19700329T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:+0200
TZOFFSETTO:+0100
TZNAME:CET
DTSTART:19701025T030000
RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU
END:STANDARD
END:VTIMEZONE"""


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line: str) -> str:
    """Plie les lignes à 75 octets (RFC 5545)."""
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not out else 74):
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def parse(s):
    if "T" in s:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M")
    return datetime.strptime(s, "%Y-%m-%d").date()


def alarm(trigger: str, text: str):
    return ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc(text)}", f"TRIGGER:{trigger}", "END:VALARM"]


stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//concours-ecg-2027//FR",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    "X-WR-CALNAME:Concours ECG 2027",
    "X-WR-TIMEZONE:Europe/Paris",
    *VTIMEZONE.splitlines(),
]

for e in DATA["calendrier"]:
    start, end = parse(e["debut"]), parse(e["fin"]) if e.get("fin") else None
    title = e["titre"] + (" (prévisionnel)" if e.get("provisoire") else "")
    desc = e.get("detail", "")
    if end is not None:
        desc = (f"Du {e['debut'].replace('T', ' ')} au {e['fin'].replace('T', ' ')}. " + desc).strip()

    ev = ["BEGIN:VEVENT", f"UID:{e['id']}@concours-ecg-2027", f"DTSTAMP:{stamp}"]
    if end is None and isinstance(start, datetime):
        # échéance horodatée
        ev += [f"DTSTART;TZID=Europe/Paris:{start:%Y%m%dT%H%M%S}",
               f"DTEND;TZID=Europe/Paris:{start + timedelta(minutes=30):%Y%m%dT%H%M%S}"]
    else:
        d0 = start.date() if isinstance(start, datetime) else start
        d1 = (end.date() if isinstance(end, datetime) else end) if end else d0
        ev += [f"DTSTART;VALUE=DATE:{d0:%Y%m%d}", f"DTEND;VALUE=DATE:{d1 + timedelta(days=1):%Y%m%d}",
               "TRANSP:TRANSPARENT"]
    ev += [f"SUMMARY:{esc(title)}"]
    if desc:
        ev += [f"DESCRIPTION:{esc(desc)}"]
    if e.get("important"):
        if e.get("echeance"):
            ev += alarm("-P3D", "Dans 3 jours : " + e["titre"]) + alarm("-P1D", "Demain : " + e["titre"])
        else:
            ev += alarm("-P1D", "Demain : " + e["titre"])
    ev += ["END:VEVENT"]
    lines += ev

lines.append("END:VCALENDAR")
(ROOT / "calendar.ics").write_text("\r\n".join(fold(l) for l in lines) + "\r\n", encoding="utf-8")
print(f"calendar.ics : {len(DATA['calendrier'])} événements")
