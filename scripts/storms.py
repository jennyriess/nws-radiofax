#!/usr/bin/env python3
"""<940 mb: chart sets for North Pacific storms that deepened below 940 mb, built like the Eddie sets.

Add an event to STORMS and run Actions -> Update charts -> Run workflow with
"eddie" ticked (it builds both sets). Output: storms/<id>/... and data/storms.json.

Event fields: id, title, label (button text), date (YYYY-MM-DD), dates (text),
start/end (first and last cycle, "YYYY-MM-DDTHH:MMZ"), peak, peak_time, note,
era ("pyba" for 2005-now), and optionally pairs {valid: [west, east]} giving the
exact NCEI files when a day's file names carry the wrong time.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import requests

import eddie

BERING_2020 = {
        "id": "2020-12-bering",
        "title": "921 mb low · Bering Sea (New Year's Eve storm)",
        "label": "Dec 31, 2020 · 921 mb",
        "date": "2020-12-31",
        "dates": "Dec 30, 2020 – Jan 2, 2021",
        "start": "2020-12-30T18:00Z",
        "end": "2021-01-02T00:00Z",
        "peak": "921 mb (Dec 31, 12Z–18Z) near 51N 172E",
        "peak_time": "2020-12-31T12:00Z",
        "note": "Record low pressure for the North Pacific and Alaska",
        "era": "pyba",
        # NCEI's file stamps for 31 Dec 2020 - 1 Jan 2021 are ~5 h off (one reads hour 24);
        # these pairs were matched by each chart's ISSUED block. 31 Dec 00Z is not archived.
        "pairs": {
            "2020-12-30T18:00Z": ["2020/12/30/PYBA08_2020123021.gif", "2020/12/30/PYBA07_2020123021.gif"],
            "2020-12-31T06:00Z": ["2020/12/31/PYBA04_2020123105.gif", "2020/12/31/PYBA03_2020123105.gif"],
            "2020-12-31T12:00Z": ["2020/12/31/PYBA06_2020123111.gif", "2020/12/31/PYBA05_2020123111.gif"],
            "2020-12-31T18:00Z": ["2020/12/31/PYBA08_2020123116.gif", "2020/12/31/PYBA07_2020123116.gif"],
            "2021-01-01T00:00Z": ["2021/01/01/PYBA02_2021010124.gif", "2021/01/01/PYBA01_2021010124.gif"],
            "2021-01-01T06:00Z": ["2021/01/01/PYBA04_2021010105.gif", "2021/01/01/PYBA03_2021010105.gif"],
            "2021-01-01T12:00Z": ["2021/01/01/PYBA06_2021010111.gif", "2021/01/01/PYBA05_2021010111.gif"],
            "2021-01-01T18:00Z": ["2021/01/01/PYBA08_2021010116.gif", "2021/01/01/PYBA07_2021010116.gif"],
            "2021-01-02T00:00Z": ["2021/01/01/PYBA02_2021010123.gif", "2021/01/01/PYBA01_2021010123.gif"],
        },
    }

# Storms whose central pressure fell below 940 mb, newest first.
# Found by scanning every OPC High Seas Forecast (HSFEP1, 2001-2026, via the Iowa Environmental
# Mesonet text archive) for analyzed lows under 940 mb, linking them into tracks, and dropping
# bulletin typos (e.g. 932 for 962). HSFEP1 covers the Pacific east of ~160E, so storms that
# peaked farther west may be missing or show only the part of the track inside that area.
# Each window runs 36 h before to 24 h after the analyzed peak.
# era "site" takes frames from this site's own archive (charts/analysis/, from June 21, 2026),
# because NCEI is missing PYBA07 (Nov 2026 on) and PYBA02 (Dec 2026 on) halves.
STORMS = [
    {"id": "2026-12-04", "title": "932 mb low · NW Pacific", "label": "Dec 4, 2026 · 932 mb", "date": "2026-12-04", "dates": "Dec 3 – 5, 2026", "start": "2026-12-03T06:00Z", "end": "2026-12-05T18:00Z", "peak": "932 mb (Dec 4, 18Z) near 48N 167E", "peak_time": "2026-12-04T18:00Z", "era": "site"},
    {"id": "2026-11-30", "title": "935 mb low · Bering Sea", "label": "Nov 30, 2026 · 935 mb", "date": "2026-11-30", "dates": "Nov 29 – Dec 1, 2026", "start": "2026-11-29T00:00Z", "end": "2026-12-01T12:00Z", "peak": "935 mb (Nov 30, 12Z) near 58N 174E", "peak_time": "2026-11-30T12:00Z", "era": "site"},
    {"id": "2026-11-25", "title": "936 mb low · off Kamchatka", "label": "Nov 25, 2026 · 936 mb", "date": "2026-11-25", "dates": "Nov 24 – 26, 2026", "start": "2026-11-24T06:00Z", "end": "2026-11-26T18:00Z", "peak": "936 mb (Nov 25, 18Z) near 59N 164E", "peak_time": "2026-11-25T18:00Z", "era": "site", "note": "Rapidly intensifying; peak analyzed just west of OPC's forecast area"},
    {"id": "2025-02-10", "title": "938 mb low · Aleutians", "label": "Feb 10, 2025 · 938 mb", "date": "2025-02-10", "dates": "Feb 9 – 11, 2025", "start": "2025-02-09T00:00Z", "end": "2025-02-11T12:00Z", "peak": "938 mb (Feb 10, 12Z) near 51N 179E", "peak_time": "2025-02-10T12:00Z", "era": "pyba"},
    {"id": "2024-12-15", "title": "934 mb low · NW Pacific", "label": "Dec 15, 2024 · 934 mb", "date": "2024-12-15", "dates": "Dec 13 – 16, 2024", "start": "2024-12-13T12:00Z", "end": "2024-12-16T00:00Z", "peak": "934 mb (Dec 15, 00Z) near 47N 171E", "peak_time": "2024-12-15T00:00Z", "era": "pyba"},
    {"id": "2024-01-02", "title": "936 mb low · south of the Aleutians", "label": "Jan 2, 2024 · 936 mb", "date": "2024-01-02", "dates": "Jan 1 – 3, 2024", "start": "2024-01-01T06:00Z", "end": "2024-01-03T18:00Z", "peak": "936 mb (Jan 2, 18Z) near 50N 171W", "peak_time": "2024-01-02T18:00Z", "era": "pyba"},
    {"id": "2023-11-19", "title": "939 mb low · western Aleutians", "label": "Nov 19, 2023 · 939 mb", "date": "2023-11-19", "dates": "Nov 18 – 20, 2023", "start": "2023-11-18T06:00Z", "end": "2023-11-20T18:00Z", "peak": "939 mb (Nov 19, 18Z) near 52N 167E", "peak_time": "2023-11-19T18:00Z", "era": "pyba"},
    {"id": "2023-02-14", "title": "932 mb low · NW Pacific", "label": "Feb 14, 2023 · 932 mb", "date": "2023-02-14", "dates": "Feb 13 – 15, 2023", "start": "2023-02-13T06:00Z", "end": "2023-02-15T18:00Z", "peak": "932 mb (Feb 14, 18Z) near 48N 161E", "peak_time": "2023-02-14T18:00Z", "era": "pyba"},
    {"id": "2023-01-25", "title": "938 mb low · off the Kuril Islands", "label": "Jan 25, 2023 · 938 mb", "date": "2023-01-25", "dates": "Jan 23 – 26, 2023", "start": "2023-01-23T18:00Z", "end": "2023-01-26T06:00Z", "peak": "938 mb (Jan 25, 06Z) near 49N 155E", "peak_time": "2023-01-25T06:00Z", "era": "pyba"},
    {"id": "2022-09-16", "title": "937 mb low · Bering Sea", "label": "Sep 16, 2022 · 937 mb", "date": "2022-09-16", "dates": "Sep 15 – 17, 2022", "start": "2022-09-15T00:00Z", "end": "2022-09-17T12:00Z", "peak": "937 mb (Sep 16, 12Z) near 57N 177E", "peak_time": "2022-09-16T12:00Z", "era": "pyba", "note": "Remnants of Typhoon Merbok"},
    {"id": "2021-01-26", "title": "938 mb low · western Aleutians", "label": "Jan 26, 2021 · 938 mb", "date": "2021-01-26", "dates": "Jan 25 – 27, 2021", "start": "2021-01-25T06:00Z", "end": "2021-01-27T18:00Z", "peak": "938 mb (Jan 26, 18Z) near 51N 173E", "peak_time": "2021-01-26T18:00Z", "era": "pyba"},
    BERING_2020,
    {"id": "2020-12-27", "title": "938 mb low · near the Dateline", "label": "Dec 27, 2020 · 938 mb", "date": "2020-12-27", "dates": "Dec 25 – 28, 2020", "start": "2020-12-25T12:00Z", "end": "2020-12-28T00:00Z", "peak": "938 mb (Dec 27, 00Z) near 49N 179E", "peak_time": "2020-12-27T00:00Z", "era": "pyba"},
    {"id": "2019-01-10", "title": "937 mb low · NW Pacific", "label": "Jan 10, 2019 · 937 mb", "date": "2019-01-10", "dates": "Jan 8 – 11, 2019", "start": "2019-01-08T18:00Z", "end": "2019-01-11T06:00Z", "peak": "937 mb (Jan 10, 06Z) near 45N 173E", "peak_time": "2019-01-10T06:00Z", "era": "pyba"},
    {"id": "2018-12-28", "title": "938 mb low · off Kamchatka", "label": "Dec 28, 2018 · 938 mb", "date": "2018-12-28", "dates": "Dec 27 – 29, 2018", "start": "2018-12-27T06:00Z", "end": "2018-12-29T18:00Z", "peak": "938 mb (Dec 28, 18Z) near 50N 159E", "peak_time": "2018-12-28T18:00Z", "era": "pyba"},
    {"id": "2017-10-30", "title": "937 mb low · off the Kuril Islands", "label": "Oct 30, 2017 · 937 mb", "date": "2017-10-30", "dates": "Oct 29 – 31, 2017", "start": "2017-10-29T00:00Z", "end": "2017-10-31T12:00Z", "peak": "937 mb (Oct 30, 12Z) near 49N 153E", "peak_time": "2017-10-30T12:00Z", "era": "pyba"},
    {"id": "2017-10-24", "title": "937 mb low · western Aleutians", "label": "Oct 24, 2017 · 937 mb", "date": "2017-10-24", "dates": "Oct 23 – 25, 2017", "start": "2017-10-23T06:00Z", "end": "2017-10-25T18:00Z", "peak": "937 mb (Oct 24, 18Z) near 53N 170E", "peak_time": "2017-10-24T18:00Z", "era": "pyba"},
    {"id": "2016-12-29", "title": "938 mb low · Bering Sea", "label": "Dec 29, 2016 · 938 mb", "date": "2016-12-29", "dates": "Dec 27 – 30, 2016", "start": "2016-12-27T12:00Z", "end": "2016-12-30T00:00Z", "peak": "938 mb (Dec 29, 00Z) near 58N 168E", "peak_time": "2016-12-29T00:00Z", "era": "pyba"},
    {"id": "2015-12-13", "title": "924 mb low · Bering Sea", "label": "Dec 13, 2015 · 924 mb", "date": "2015-12-13", "dates": "Dec 11 – 14, 2015", "start": "2015-12-11T18:00Z", "end": "2015-12-14T06:00Z", "peak": "924 mb (Dec 13, 06Z) near 54N 178W", "peak_time": "2015-12-13T06:00Z", "era": "pyba", "note": "Tied the North Pacific record low at the time"},
    {"id": "2014-11-08", "title": "924 mb low · Bering Sea", "label": "Nov 8, 2014 · 924 mb", "date": "2014-11-08", "dates": "Nov 6 – 9, 2014", "start": "2014-11-06T18:00Z", "end": "2014-11-09T06:00Z", "peak": "924 mb (Nov 8, 06Z) near 55N 169E", "peak_time": "2014-11-08T06:00Z", "era": "pyba", "note": "Remnants of Typhoon Nuri"},
    {"id": "2013-01-15", "title": "932 mb low · NW Pacific", "label": "Jan 15, 2013 · 932 mb", "date": "2013-01-15", "dates": "Jan 13 – 16, 2013", "start": "2013-01-13T18:00Z", "end": "2013-01-16T06:00Z", "peak": "932 mb (Jan 15, 06Z) near 41N 159E", "peak_time": "2013-01-15T06:00Z", "era": "pyba"},
    {"id": "2011-04-07", "title": "936 mb low · Bering Sea", "label": "Apr 7, 2011 · 936 mb", "date": "2011-04-07", "dates": "Apr 5 – 8, 2011", "start": "2011-04-05T12:00Z", "end": "2011-04-08T00:00Z", "peak": "936 mb (Apr 7, 00Z) near 56N 179W", "peak_time": "2011-04-07T00:00Z", "era": "pyba"},
    {"id": "2011-03-17", "title": "936 mb low · NW Pacific", "label": "Mar 17, 2011 · 936 mb", "date": "2011-03-17", "dates": "Mar 16 – 18, 2011", "start": "2011-03-16T00:00Z", "end": "2011-03-18T12:00Z", "peak": "936 mb (Mar 17, 12Z) near 49N 165E", "peak_time": "2011-03-17T12:00Z", "era": "pyba"},
    {"id": "2011-01-17", "title": "933 mb low · NW Pacific", "label": "Jan 17, 2011 · 933 mb", "date": "2011-01-17", "dates": "Jan 16 – 18, 2011", "start": "2011-01-16T06:00Z", "end": "2011-01-18T18:00Z", "peak": "933 mb (Jan 17, 18Z) near 46N 172E", "peak_time": "2011-01-17T18:00Z", "era": "pyba"},
    {"id": "2010-10-31", "title": "939 mb low · south of the Alaska Peninsula", "label": "Oct 31, 2010 · 939 mb", "date": "2010-10-31", "dates": "Oct 29 – Nov 1, 2010", "start": "2010-10-29T12:00Z", "end": "2010-11-01T00:00Z", "peak": "939 mb (Oct 31, 00Z) near 50N 162W", "peak_time": "2010-10-31T00:00Z", "era": "pyba"},
    {"id": "2002-12-27", "title": "939 mb low · off Kamchatka", "label": "Dec 27, 2002 · 939 mb", "date": "2002-12-27", "dates": "Dec 26 – 28, 2002", "start": "2002-12-26T06:00Z", "end": "2002-12-28T18:00Z", "peak": "939 mb (Dec 27, 18Z) near 53N 165E", "peak_time": "2002-12-27T18:00Z", "era": "halves"},
]


def build(session: requests.Session, out: Path, prev: dict | None = None) -> dict:
    return eddie.build(session, out, prev, events_cfg=STORMS, folder="storms", name="storms.json")


referenced = eddie.referenced

if __name__ == "__main__":
    s = requests.Session()
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
    p = out / "data" / "storms.json"
    build(s, out, json.loads(p.read_text()) if p.exists() else None)
