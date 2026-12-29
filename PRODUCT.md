# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Hawaiʻi surfers in general. They check the app on their phones, often from the Home Screen as an installed app, to see what the North Pacific is sending toward the islands: which storms are building, how big the swell will be and which coast will be good.

## Product Purpose
Radiofax shows NOAA's North Pacific radiofax charts (surface analysis, forecasts, wave and 500 mb charts) as looping, zoomable maps, with a storm archive. It adds a swell forecast map, swell for Hawaiʻi surf spots, and live National Weather Service High Surf alerts. Success means a Hawaiʻi surfer can open it, understand what's coming and know where to go.

## Positioning
Hawaiʻi-first. Local spots, NWS Honolulu alerts and correct Hawaiian place names (ʻokina and kahakō) come first, built on top of the raw NOAA charts that forecasters actually read.

## Operating Context
Mostly used on a phone (iPhone Home Screen web app), sometimes on a laptop. Used early in the morning and at night, and sometimes at the beach with weak or no signal. Charts are redrawn by NOAA several times a day; the site refreshes every 2 hours through GitHub Actions and is hosted on GitHub Pages.

## Capabilities and Constraints
- Static site: plain HTML, CSS and JavaScript in `web/`, no backend. Charts are fetched and stitched by `scripts/update.py` in a GitHub Actions workflow.
- Free data only: NOAA charts (tgftp, NCEI archive), NWS alerts (api.weather.gov), Open-Meteo marine forecast. No paid APIs, no accounts.
- Installable web app with offline saving (service worker in `web/sw.js`).
- Screens: Charts (Surface, Archive, Waves, 500 mb, Eddie Aikau storms, <940 mb storms), Swell map, Spots, Alerts, Saved.
- Undecided: wind and per-spot surf ratings (discussed, not built).

## Brand Commitments
- Name: Radiofax.
- Credit to Matt Lutey, who built the original NWS Radiofax viewer this is forked from, must stay visible in the app and README.

## Evidence on Hand
- Original project: github.com/mattlutey/nws-radiofax.
- Share image: `web/share.jpg` (Eddie Aikau wave photo).
- No testimonials, user numbers or press. Don't invent any.

## Product Principles
- Hawaiʻi first: local spots, local alerts, local place names spelled correctly.
- Show the real source: the NOAA charts stay at the center; added forecasts support them, not replace them.
- Free and open: no paid data, no accounts, no ads.
- Credit where it's due: Matt Lutey's original work is acknowledged.
