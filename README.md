# Heat Risk India

**A 7-day heat-stress outlook for any town in India. It tells outdoor workers and families *which hours* are safer, and it counts humidity, not just temperature.**

**Two ways to use it, for two audiences:**

| You are... | Use | How |
|---|---|---|
| Anyone: a worker, a family, a school, an employer | **The website** | Open **https://swastik87871-cell.github.io/heat-risk/** on any phone. No app, no sign-up |
| A developer, researcher or student | **The Python package + CLI** | `pip install git+https://github.com/swastik87871-cell/heat-risk` (details below) |

![Heat Risk India showing Delhi, 26 May - 1 June 2024](docs/screenshot-delhi-2024-replay.png)
*Screenshot: real NASA POWER data for Delhi's May 2024 heat wave, replayed through the app. It is not a live forecast. The live app uses the current Open-Meteo forecast.*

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
| **Risk level** (Low / Caution / High / Danger / Extreme) | One clear word, based on the heat index and wet-bulb temperature, never lower than IMD's heat-wave rule |
| **Safer outdoor hours** (05:00-21:00, below Danger) | The practical answer for anyone who must work outside |
| **Hours at Danger or worse** | Shows how long the dangerous part of the day lasts, not just that it exists |
| **Compared with normal** | IMD's own departure-from-normal rule: is this heat unusual for *this* place? |
| **Hourly colour strip** | See the whole day at a glance |
| Advice, heatstroke warning signs, who is most at risk | What to actually do, and **108 / 112** for emergencies |
| **English / हिंदी** switch, works on phones | The people most at risk often don't read English |
| Pick-a-place list when names repeat | "Aurangabad" exists in two states. The app lets you choose instead of guessing |

There is also a command-line version for developers:

```
$ heat-risk Nagpur
date       level      Tmax  Tmin  felt  wetbulb   vs normal  IMD              safer outdoor hours
2026-12-15 Caution    26.8  15.9  26.8     16.0           -  -                05-21h
...
```

## How it decides (short version)

For every hour:
1. **Heat index** (US National Weather Service formula): how hot it *feels*, given humidity.
2. **Wet-bulb temperature** (Stull 2011 formula): how well sweat can cool you.
3. Level = the worse of the heat-index band and the wet-bulb band (≥ 31°C wet-bulb is always Extreme).

For each day, it also applies the **IMD heat-wave rule**. If IMD's rule says heat wave, the day is shown as at least Danger, and a severe heat wave as Extreme.

Full details, sources and design choices are in [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

## Validation on real past heat waves

`python -m scripts.validate` runs the rules over 91 real summer days per city, using NASA POWER hourly data. Full table: [VALIDATION.md](VALIDATION.md).

| Place and period | Days rated Danger or Extreme | IMD-rule heat-wave days | Hottest day in the data |
|---|---|---|---|
| Delhi, Apr-Jun 2024 | 71 / 91 | 29 | 28 May (48.5°C) |
| Nagpur, Apr-Jun 2024 | 70 / 91 | 8 | 28 May (47.6°C) |
| Vijayawada, Apr-Jun 2015 ([the deadly 2015 heat wave](https://en.wikipedia.org/wiki/2015_Indian_heat_wave)) | 65 / 91 | 7 | 20 May (48.1°C) |
| Kolkata, Apr-Jun 2024 (humid heat) | 81 / 91 | 12 | 30 Apr (46.9°C) |
| Chennai, Apr-Jun 2024 (coastal, humid) | 65 / 91 | 1 | 1 May (41.1°C) |
| Bengaluru, Apr-Jun 2024 (mild control) | 11 / 91 | 3 | 30 Apr (40.8°C) |

What this shows, honestly:
- **It does separate places.** Bengaluru, the mild control, gets Danger on 11 days. The plains cities get it on 65-81 days.
- **The hottest days line up with the real events.** Delhi's peak is 28-29 May 2024, when Safdarjung set a 79-year record of 46.8°C ([ThePrint](https://theprint.in/india/delhi-records-max-temp-of-46-8-deg-c-highest-in-79-years/2107342/)). Kolkata's peak is 30 April 2024, its hottest day in about 50 years ([Deccan Herald](https://www.deccanherald.com/india/west-bengal/at-43-degrees-celsius-kolkata-records-highest-temperature-in-50-years-3002117)).
- **The history data runs hot.** NASA's grid says Kolkata hit 46.9°C, but the official station recorded 43.0°C (+3.9°C). For Delhi on 29 May it says 48.1°C against Safdarjung's 46.8°C (+1.3°C). That is why I don't treat it as ground truth. It is also why IMD's departure rule matters: compared with its *own* normal, a model's bias mostly cancels out.
- **"Danger" is common in an Indian summer.** By the US weather service's own scale, most summer afternoons on the plains really are in the Danger band. So a day-level warning alone would cause alert fatigue. That is why the app leads with *safer hours* and *how many hours* are dangerous. Those numbers still change a lot from day to day when the level doesn't.

## Limits (read these)

- **Not an official warning.** IMD is the authority. This tool is guidance and links to [mausam.imd.gov.in](https://mausam.imd.gov.in/).
- **Model data, not a thermometer at your street.** Forecasts are on a grid of roughly 10-25 km. Cities can be hotter than the grid (the urban heat island), and the forecast can be wrong.
- **The heat index was built for the US.** It was fitted to a "typical" adult in the shade. Direct sun can add up to about 8°C (15°F) to what you feel ([NWS](https://www.weather.gov/ama/heatindex)). This tool does not model sun, wind, clothing or work rate. WBGT, the standard for workers, needs sun and wind data that free forecasts don't provide well.
- **Normals here are approximate.** IMD uses 30-year station normals. The app uses 10 years (2011-2020) of ERA5 reanalysis, to stay within the free API limits. A recent 10-year normal is warmer, so the app can *miss* some departure-based heat waves. It errs on the side of saying "not a heat wave".
- **"IMD-rule day" is not an IMD declaration.** IMD declares a heat wave only when at least 2 stations in a meteorological sub-division meet the criteria on 2 consecutive days. This tool checks the criteria for one grid point on one day.
- **Coastal rule not implemented.** IMD has a separate threshold for coastal stations (Tmax ≥ 37°C). Hills are approximated as "elevation ≥ 1000 m".
- **No warm-night rule.** IMD also flags warm nights, which need a minimum-temperature normal. The app only notes when the night stays ≥ 30°C.
- **English and Hindi only.** Many people at risk read Bengali, Telugu, Marathi, Tamil and other languages. The Hindi text was written by an AI and has not yet been checked by a native speaker.
- **Not tested with real users yet.** The next honest step is to show it to 5-10 outdoor workers or their employers and see if they understand and use it.

## Install (developers)

Needs Python 3.9+. It has no dependencies, because it uses only the standard library.

```bash
pip install git+https://github.com/swastik87871-cell/heat-risk
heat-risk Jaipur                     # 7-day outlook in the terminal
heat-risk --lat 26.45 --lon 80.33    # any point
python -m heatrisk Jaipur            # same thing
```

Or download a tagged version from the [Releases page](https://github.com/swastik87871-cell/heat-risk/releases) and run `pip install heat-risk-india-1.0.0.tar.gz`.

Use the rules in your own code:

```python
from heatrisk import heat_index_c, wet_bulb_c, hour_level, imd_flag, LEVELS

LEVELS[hour_level(36, 75)]          # 'Extreme'  (36 C, 75% humidity: wet-bulb above 31 C)
round(heat_index_c(40, 40), 1)      # 48.3       feels-like temperature in C
imd_flag(44.0, normal_c=38.0)       # 'Heat wave' (6.0 C above normal)
```

## Develop and test

```bash
git clone https://github.com/swastik87871-cell/heat-risk && cd heat-risk
pip install -e ".[test]"
python -m pytest -q                  # 47 Python tests
node --test tests/engine.test.js     # the JS engine gives the same answers as Python
python -m scripts.validate           # rebuild VALIDATION.md (uses cached data in data/)
```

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
