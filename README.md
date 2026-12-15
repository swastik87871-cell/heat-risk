# Heat Risk India

**A 7-day heat-stress outlook for any town in India. It tells outdoor workers and families *which hours* are safer, and it counts humidity, not just temperature.**

**Two ways to use it, for two audiences:**

| You are... | Use | How |
|---|---|---|
| Anyone: a worker, a family, a school, an employer | **The website** | Open **https://swastik87871-cell.github.io/heat-risk/** on any phone. No app, no sign-up |
| A developer, researcher or student | **The Python package + CLI** | `pip install git+https://github.com/swastik87871-cell/heat-risk` (details below) |

![Heat Risk India showing Delhi, 26 May - 1 June 2024](docs/screenshot-delhi-2024-replay.png)
*Screenshots: real NASA POWER data for Delhi's May 2024 heat wave, replayed through the app. They are not a live forecast. The live app uses the current Open-Meteo forecast.*

<img src="docs/screenshot-mobile-hindi.png" alt="The same data on a phone, in Hindi" width="300">

## What this project shows (for reviewers)

- **Turning published science into tested code:** NWS heat index, Stull wet-bulb and IMD's rules. Each one is checked against reference values, not just against itself.
- **Validating on real data, and changing the design because of it:** the US danger scale caused alert fatigue on Indian data, so I switched to IMD's bands (see Validation).
- **Two deliverables from one engine:** a static website for the public (no backend, offline-capable, English + Hindi, accessibility-checked) and a pip-installable package + CLI for developers. Python and JavaScript are kept identical by shared test vectors.
- **Engineering hygiene:** 62 tests + lint in CI, automatic deploys, versioned releases, and honest limits.

## The problem

- India's summers are getting more dangerous. Between March and mid-June 2024, India's Health Ministry logged **40,000+ suspected heatstroke cases and 110+ confirmed heat deaths** ([Business Standard](https://www.business-standard.com/india-news/110-heatwave-deaths-over-40k-cases-of-heatstroke-reported-in-india-124062000358_1.html)). Scientists say the real toll was far higher, at more than 700 deaths ([Down To Earth](https://www.downtoearth.org.in/amp/story/climate-change/seeing-red-india-had-over-700-heat-deaths-in-2024-much-higher-than-official-toll-claim-scientists)).
- Most people only see one number, such as "41°C", on a weather app. That hides two things that decide whether heat can hurt you:
  1. **Humidity.** At 36°C and 75% humidity, sweat can barely evaporate. That can be more dangerous than 44°C dry heat.
  2. **Timing.** A day can be deadly at 2 pm and fine at 6 am. Construction workers, farm workers, delivery riders and street vendors need to know *when* to work, not just that it is "hot".
- IMD issues official heat-wave warnings by district. But they don't tell an individual which hours are safer, and many people never see them.

## What it does

Type a town (or use your location). For each of the next 7 days you get:

| Output | Why it matters |
|---|---|
| **Risk level** in IMD's own colours: Low (green), Caution (yellow), Danger (orange), Extreme (red) | One clear word, on the same colour scale Indians already see in IMD warnings |
| **Safer hours for hard outdoor work** (05:00-21:00) | The practical answer for anyone who must work outside. This uses a stricter line than the day colour |
| **Hours too hot for hard work** | Shows how long the dangerous part of the day lasts, not just that it exists |
| **Compared with normal** | IMD's own departure-from-normal rule: is this heat unusual for *this* place? |
| **Warm-night flag** (IMD rule) | Hot nights stop the body recovering, and many heat deaths follow them |
| **Hourly colour strip** with ✕ on hours too hot for hard work | See the whole day at a glance |
| Advice, heatstroke warning signs, who is most at risk | What to actually do, and **108 / 112** for emergencies |
| **English / हिंदी** switch, works on phones | The people most at risk often don't read English |
| **Share on WhatsApp** + shareable link (`?lat=..&lon=..`) | Heat warnings spread person to person. A contractor can forward the week to the whole crew |
| **Works offline**, can be added to the phone's home screen | Shows the last saved forecast when there is no signal, which is common on sites and farms. It also opens straight to your town next time |
| **Across India, next 3 days**: about 50 cities, hottest first, refreshed daily | One glance shows where the heat is this week. Built once a day in GitHub Actions with a single API call, so 1 visitor or 1 million costs the same |
| Pick-a-place list when names repeat | "Aurangabad" exists in two states. The app lets you choose instead of guessing |

There is also a command-line version for developers:

```
$ heat-risk Jaipur          # real run, 15 Dec 2026 (winter, so everything is green)
Heat risk outlook for Jaipur, Rajasthan

date       level      Tmax  Tmin  felt  wetbulb   vs normal  IMD                         safer hours for hard work
2026-12-15 Low        21.3   9.4  21.3     10.5           -  -                           05-21h
2026-12-16 Low        21.2   9.9  21.2     11.9           -  -                           05-21h
...
```
(In that run the normals download was refused by the network, so "vs normal" shows "-". The tool carried on with IMD's 45/47°C rule, which is the intended fallback.)

## How it decides (short version)

For every hour:
1. **Heat index** (the US National Weather Service formula, which IMD also uses): how hot it *feels*, given humidity.
2. **Wet-bulb temperature** (Stull 2011 formula): how well sweat can cool you.
3. **Colour** = IMD's experimental heat-index bands: green ≤ 35°C, yellow 36-45, orange 46-55, red > 55 ([PIB, 2023](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1941012)). A wet-bulb of 31°C or more is always red.
4. **Hard outdoor work** is flagged as too hot once the heat index reaches 39.4°C (103°F). That is where the NWS says heat exhaustion is likely "with prolonged exposure and/or physical activity". It is stricter than the colour, because a working body makes its own heat too.

For each day, it also applies the **IMD heat-wave rules**. If IMD's rule says heat wave, the day is at least orange, and a severe heat wave is red.

Full details, sources and design choices are in [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

## Validation on real past heat waves

`python -m scripts.validate` runs the rules over 91 real summer days per city, using NASA POWER hourly data. Full table: [VALIDATION.md](VALIDATION.md).

| Place and period | Days orange or red | IMD-rule heat-wave days | Median hours/day too hot for hard work | Hottest day in the data |
|---|---|---|---|---|
| Delhi, Apr-Jun 2024 | 36 / 91 | 29 | 9 | 28 May (48.5°C) |
| Nagpur, Apr-Jun 2024 | 11 / 91 | 8 | 7 | 28 May (47.6°C) |
| Vijayawada, Apr-Jun 2015 ([the deadly 2015 heat wave](https://en.wikipedia.org/wiki/2015_Indian_heat_wave)) | 8 / 91 | 7 | 5 | 20 May (48.1°C) |
| Kolkata, Apr-Jun 2024 (humid heat) | 23 / 91 | 12 | 8 | 30 Apr (46.9°C) |
| Chennai, Apr-Jun 2024 (coastal, humid) | 8 / 91 | 1 | 4 | 1 May (41.1°C) |
| Mumbai, Apr-Jun 2024 (coastal, humid) | 2 / 91 | 1 | 5 | 28 Apr (44.1°C) |
| Shimla, Apr-Jun 2024 (hills) | 7 / 91 | 7 | 0 | 30 May (42.0°C) ⚠️ see below |
| Bengaluru, Apr-Jun 2024 (mild control) | 3 / 91 | 3 | 0 | 30 Apr (40.8°C) |

What this shows, honestly:
- **It separates places and days.** Bengaluru, the mild control, has 0 hours too hot for hard work on a typical day. Delhi has 9. The orange and red days cluster in the real heat-wave spells.
- **The hottest days line up with the real events.** Delhi's peak is 28-29 May 2024, when Safdarjung set a 79-year record of 46.8°C ([ThePrint](https://theprint.in/india/delhi-records-max-temp-of-46-8-deg-c-highest-in-79-years/2107342/)). Kolkata's peak is 30 April 2024, its hottest day in about 50 years ([Deccan Herald](https://www.deccanherald.com/india/west-bengal/at-43-degrees-celsius-kolkata-records-highest-temperature-in-50-years-3002117)).
- **The history data runs hot.** NASA's grid says Kolkata hit 46.9°C, but the official station recorded 43.0°C (+3.9°C). For Delhi on 29 May it says 48.1°C against Safdarjung's 46.8°C (+1.3°C). That is why I don't treat it as ground truth. It is also why IMD's departure rule matters: compared with its *own* normal, a model's bias mostly cancels out.
- **The history data fails in the hills.** NASA's ~50 km grid cell for Shimla sits at 898 m, while Shimla is at about 2,200 m. So it reports 42°C, which is impossible for Shimla. Hill towns can't be validated with this data. The live app uses Open-Meteo, which corrects for the real elevation of the point. A spot check on 15 Dec 2026 gave Shimla an elevation of 2,122 m and highs of 8-10°C, which is plausible, so the app's "hilly" rule (≥ 1000 m) applies there. That is one spot check, not a validation.
- **I changed the scale because of this validation.** Version 1 used the US weather service's 5 bands. On those, Delhi was "Danger" on **71 of 91 days**, and even Chennai in December came out as "High". A warning that is always on gets ignored (alert fatigue). With IMD's Indian bands, Delhi's orange/red days fell to 36, and every record day stayed red. The *work* advice kept the stricter US line, because that one is about physical labour, not general discomfort.

## Limits (read these)

- **Not an official warning.** IMD is the authority. This tool is guidance and links to [mausam.imd.gov.in](https://mausam.imd.gov.in/).
- **Model data, not a thermometer at your street.** Forecasts are on a grid of roughly 10-25 km. Cities can be hotter than the grid (the urban heat island), and the forecast can be wrong.
- **The heat index was built for the US.** It was fitted to a "typical" adult in the shade. Direct sun can add up to about 8°C (15°F) to what you feel ([NWS](https://www.weather.gov/ama/heatindex)). This tool does not model sun, wind, clothing or work rate. WBGT, the standard for workers, needs sun and wind data that free forecasts don't provide well.
- **Normals here are approximate.** IMD uses 30-year station normals. The app uses 10 years (2011-2020) of ERA5 reanalysis, to stay within the free API limits. A recent 10-year normal is warmer, so the app can *miss* some departure-based heat waves. It errs on the side of saying "not a heat wave".
- **"IMD-rule day" is not an IMD declaration.** IMD declares a heat wave only when at least 2 stations in a meteorological sub-division meet the criteria on 2 consecutive days. This tool checks the criteria for one grid point on one day.
- **Coastal rule not implemented.** IMD has a separate threshold for coastal stations (Tmax ≥ 37°C). Hills are approximated as "elevation ≥ 1000 m".
- **Warm nights are approximate.** IMD's warm-night rule compares the night's minimum with its normal. The app uses the lowest hourly temperature of the calendar day, which is usually early morning, against a 10-year normal. On the history data it flagged only 3 warm nights in Delhi's 2024 summer, which looks low, and I haven't checked it against IMD's own warm-night reports.
- **English and Hindi only.** Many people at risk read Bengali, Telugu, Marathi, Tamil and other languages. The Hindi text was written by an AI and has not yet been checked by a native speaker.
- **Not tested with real users yet.** The next honest step is to show it to 5-10 outdoor workers or their employers and see if they understand and use it.

## Install (developers)

Needs Python 3.9+. It has no dependencies, because it uses only the standard library.

```bash
pip install git+https://github.com/swastik87871-cell/heat-risk
heat-risk Jaipur                     # 7-day outlook in the terminal
heat-risk --lat 26.45 --lon 80.33    # any point
python -m heatrisk Jaipur            # same thing
heat-risk Jaipur --json              # machine-readable output for your own scripts
```

Or download a tagged version from the [Releases page](https://github.com/swastik87871-cell/heat-risk/releases) and run `pip install heat_risk_india-1.1.0-py3-none-any.whl`.

Use the rules in your own code:

```python
from heatrisk import heat_index_c, wet_bulb_c, hour_level, hard_work_ok, imd_flag, LEVELS

LEVELS[hour_level(36, 75)]          # 'Extreme'  (36 C, 75% humidity: wet-bulb above 31 C)
hard_work_ok(44, 10)                # False      (only yellow, but too hot for heavy work)
round(heat_index_c(40, 40), 1)      # 48.3       feels-like temperature in C
imd_flag(44.0, normal_c=38.0)       # 'Heat wave' (6.0 C above normal)
```

## Develop and test

```bash
git clone https://github.com/swastik87871-cell/heat-risk && cd heat-risk
pip install -e ".[test]" ruff
python -m pytest -q                  # 62 Python tests
ruff check .                         # lint (CI runs this too)
node --test tests/engine.test.js     # the JS engine gives the same answers as Python
python -m scripts.validate           # rebuild VALIDATION.md (uses cached data in data/)
```

Accessibility: the web page was scanned with [axe-core](https://github.com/dequelabs/axe-core) (WCAG 2 A/AA rules) in English and Hindi, with 0 violations. That is an automated check only, not a test with screen-reader users.

The website is `web/`: a static site with no server. Open `web/index.html` locally. GitHub Actions runs every test and then deploys `web/` to GitHub Pages.

## Project structure

```
heatrisk/core.py      the rules: heat index, wet-bulb, levels, IMD rules, normals (pure functions)
heatrisk/sources.py   Open-Meteo (forecast, geocoding, normals) and NASA POWER (history)
heatrisk/cli.py       command-line app (installed as `heat-risk`)
web/                  static web app: engine.js (port of core.py), app.js (UI), index.html, style.css
tests/                pytest + node tests; vectors.json keeps Python and JS identical
scripts/validate.py   run the rules over real past summers -> VALIDATION.md
data/                 cached NASA POWER responses used by the validation
```

## Data and credits

- Forecasts, geocoding and normals: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0, free, no key)
- History: [NASA POWER](https://power.larc.nasa.gov/) (MERRA-2 reanalysis)
- Heat index: [US National Weather Service](https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml). Wet-bulb: Stull (2011), *J. Appl. Meteor. Climatol.* Heat-wave rule: [IMD definition](https://mausam.imd.gov.in/pdfs/heatcolduser/Definition.pdf). Wet-bulb limit: [Vecellio et al. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8799385/)
