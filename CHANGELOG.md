# Changelog

## Unreleased
- The website is back, without the daily all-India table.
- Website: tap an hour to see its numbers, and a button that shows a real hot week (Delhi, May 2024), because in winter every town is green.
- Website fixes: a saved forecast whose days have all passed no longer claims to be shown, switching language no longer reloads the forecast, "Use my location" is rounded to about 1 km so shared links don't show a home, and saved normals take far less storage.

## 1.1.0 (2026-12-15)
- IMD warm-night rule (Python, web, validation).
- `heat-risk --json` machine-readable output.
- Website: works offline (last saved forecast + service worker), can be added to the home screen, share on WhatsApp, shareable links.
- Validation: added Mumbai (coastal) and Shimla (hills); documented that the history grid fails in the hills.
- Fixes: geocoding now only returns places in India; the forecast shows at once while normals load.
- CI: ruff lint; Pages upload and deploy in separate jobs.

## 1.0.0 (2026-12-15)
- First public version: heat index, wet-bulb, IMD heat-wave rules on IMD's colour bands, safer hours for hard outdoor work, English + Hindi website, pip-installable CLI, validation on 6 cities.
