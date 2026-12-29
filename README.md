# Radiofax · North Pacific charts for Hawaiʻi

**Live site: https://jennyriess.github.io/nws-radiofax/**

A redesigned, installable version of the NWS radiofax chart viewer: NOAA's North Pacific surface analyses (West and East charts stitched into one), archive loops, Eddie Aikau and big-storm chart sets, live High Surf alerts from NWS Honolulu, and charts you can save for use with no signal.

## Credit
Built on the original **[NWS Radiofax viewer by Matt Lutey](https://github.com/mattlutey/nws-radiofax)** ([live](https://mattlutey.github.io/nws-radiofax/)). The chart pipeline, stitching, archive and Eddie Aikau storm sets are his work; this fork adds the redesign, the installable app (offline saving) and the alerts.

Charts are broadcast by the NWS Point Reyes radiofax station and cover the whole North Pacific, Hawaiʻi included. Alerts come from the National Weather Service API (api.weather.gov).

## What's new in this fork
- Mobile-first redesign: night-ocean palette, floating tab bar (Charts · Swell · Spots · Alerts · Saved), dim-blue night mode.
- Installable app (Add to Home Screen) with offline saving of the latest charts or the last 7 / 30 days of the archive.
- High Surf Advisory banner and an Alerts panel with the full NWS text, refreshed every 15 minutes.
- Swell tab: a 5-day open-ocean swell map of the North Pacific around Hawaiʻi, with direction arrows and the swell off Oʻahu.
- Spots tab: 5-day swell for North Shore, West Side, South Shore, East Side, Kauaʻi North and Maui North. Swell data: NOAA WaveWatch III via the free [Open-Meteo Marine API](https://open-meteo.com/en/docs/marine-weather-api) (open-ocean swell, not surf face height).
- Link previews: `web/share.jpg` is the image shown when the link is shared.

---

## Original README

NOAA Pacific surface analyses from the [NWS Point Reyes radiofax page](https://www.weather.gov/marine/ptreyes), with the West (Part 2) and East (Part 1) charts combined into one full-Pacific chart. It updates automatically and keeps every combined chart in an archive.

## How it works
- `.github/workflows/update.yml` runs every 2 hours, at 5 past odd UTC hours. That's just after NOAA's usual posting times (around :35–:55 past 02, 08, 14 and 20 UTC). It checks NOAA's timestamps and, only when a chart has changed, downloads, stitches and republishes the site to GitHub Pages. If GitHub's publish step fails, it waits a minute and retries once.
- `scripts/update.py` places the East chart 1199 px right of the West chart, with no vertical shift. Both are 1440×1728, so the combined chart is 2639×1728. A pair is stitched only once both halves are from the same run.
- `web/index.html` is the viewer. It has Surface, Archive (with a period picker, time slider and loop), Waves and 500 mb tabs, plus zoom/pan, Night mode and PNG download.
- Images aren't committed to git. The archive lives on the published site and is kept between runs in the Actions cache, so each run downloads only what's missing.

## Backfilling older charts
NOAA only serves the latest charts, but NCEI keeps a permanent archive (`ncei.noaa.gov/data/ncep-charts/access/YYYY/MM/DD/`). To add past analyses, open Actions → Update charts → Run workflow and enter a start date in **backfill_from** (e.g. `2026-06-21`). Cycles already in the archive are left alone, and NCEI posts each month a few days after it ends.
- NCEI never archives PYBA07 (18Z East), so backfilled 18Z charts show only the West half and are labelled "West only".
- Cycles where NCEI is missing the West half (or the East half for 00/06/12Z) are skipped.

## Eddie Aikau storm sets
`scripts/eddie.py` builds every surface analysis from 4 days before each past Eddie Aikau contest through contest day, from NCEI's archive, into `eddie/<year>/` with `data/eddie.json`. Run it from Actions → Update charts → Run workflow with **eddie** ticked; only missing frames are fetched, and regular updates keep them.
- 2002–2024 frames match the live site's 2639×1728 layout. 2001 (full-Pacific chart, decoded from raw 6-bit fax by `scripts/sixbit.py`) and 1999 (hand-drawn) use their own layouts, twice daily.

## Storage
- Each combined chart plus its thumbnail is about 140 KB. At 4 a day, that's roughly 200 MB a year.
- GitHub Pages sites must stay under 1 GB. The archive is kept forever (`--keep-days 0`) until the site reaches 900 MB (`--max-mb 900`, about 4 years). After that, the oldest charts are dropped one at a time to make room.

## Settings (in the workflow file)
- Archive length: `--keep-days` (0 = forever) and `--max-mb`.
- Check frequency: the `cron` line.
