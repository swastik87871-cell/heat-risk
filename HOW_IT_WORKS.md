# How Heat Risk India works, explained from zero

Read this with the code open next to it. The same rule as your other projects applies: if you can explain each section below in your own words without looking, you can defend this project in any interview. The parts you can't explain are the parts to study.

Contents

1. What you need to learn (and in what order)
2. The problem: why "41°C" is not enough
3. The science in plain words
4. The big picture: five pieces
5. Step 1: the rules (`heatrisk/core.py`)
6. Step 2: getting real data (`heatrisk/sources.py`)
7. Step 3: the command-line app (`cli.py`)
8. Step 4: the web app (`web/`)
9. Step 5: testing, and keeping Python and JavaScript identical
10. Step 6: validation on real past heat waves
11. Design decisions you should be able to defend
12. Which needs it meets, and the benefits
13. Honest weaknesses, and how you'd fix them
14. Interview questions with answers
15. Exercises to make it truly yours

---

## 1. What you need to learn (and in what order)

Learn each item when you hit it in the code. The times assume basic Python and 30-60 minutes a day around school.

| # | Topic | Why this project needs it | Where it appears | Rough time |
|---|---|---|---|---|
| 1 | Python functions, lists, dicts, `zip`, `max` with a generator | Everything | `core.py` | You have this |
| 2 | Relative humidity, dew point, why sweat cools you | You can't explain the project without it | Section 3 here | 1 hour |
| 3 | Reading a formula and turning it into code (units: °C vs °F) | Heat index is defined in °F | `heat_index_c` | 1 hour |
| 4 | HTTP and JSON APIs: URL query strings, `urllib`, status codes like 429 | All data comes from free APIs | `sources.py` | 2 hours |
| 5 | Closures (a function that returns a function) | `daily_normals` returns `normal(date)` | `core.py` | 30 min |
| 6 | `argparse` for command-line tools | The CLI | `cli.py` | 30 min |
| 7 | pytest: `parametrize`, `monkeypatch`, `approx` | 62 tests | `tests/` | 2 hours |
| 8 | JavaScript: `fetch`, `async/await`, `Map`, template strings, DOM events | The web app | `web/app.js` | 3-4 hours |
| 9 | `localStorage` (caching in the browser) | Normals are downloaded once per place | `app.js` | 20 min |
| 10 | GitHub Actions + Pages | Tests run, then the site deploys | `.github/workflows/pages.yml` | 1 hour |
| 11 | Basic statistics: mean, bias, why a "normal" is an average over years | Validation and the IMD rule | `validate.py` | 1 hour |

---

## 2. The problem: why "41°C" is not enough

Your body cools itself mostly by sweating. Sweat only cools you when it **evaporates**. In humid air, evaporation is slow, so the same temperature is much more dangerous.

- 44°C with 15% humidity: dry. You sweat a lot and lose water fast, but sweat still works.
- 36°C with 75% humidity: sweat barely evaporates. Your core temperature can rise even while you sit in the shade.

On top of that, danger depends on **time of day** and **how long** it lasts. A construction worker needs to know "work 05:00-09:00 and after 18:00", not "it's hot".

People affected: tens of millions of outdoor workers in India (construction, agriculture, delivery, street vending), plus the elderly, small children, pregnant women and people with heart, kidney or lung disease. In 2024 the Health Ministry logged 40,000+ suspected heatstroke cases between March and mid-June. The real toll is probably much higher, because heat deaths are often recorded as something else.

---

## 3. The science in plain words

**Relative humidity (RH):** how full the air is of water vapour, as a percentage of the most it could hold at that temperature.

**Heat index ("feels like"):** a formula from the US National Weather Service. It was fitted to experiments on how hot a person in the shade *feels* at a given temperature and humidity. It is defined in °F, so the code converts °C → °F → formula → °C.
- It starts with a simple formula. If the result is 80°F or more, it switches to a bigger "regression" formula (Rothfusz), with two small corrections for very dry and very humid air.
- IMD uses the same equation for its experimental heat index, with Indian colour bands: **green ≤ 35°C, yellow 36-45, orange 46-55, red > 55** ([PIB, 20 Jul 2023](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1941012)). These are the app's four levels.
- The NWS bands are stricter: its "Danger" starts at 103°F (39.4°C), where heat exhaustion is likely "with prolonged exposure and/or physical activity". The app uses that line for one thing only: deciding which hours are too hot for **hard physical work**.

**Wet-bulb temperature (Tw):** the temperature a wet cloth would reach as water evaporates from it. It is the lowest temperature sweat can cool you towards. We use Stull's 2011 formula, which is accurate to about ±1°C for normal conditions.
- 35°C Tw was long called the theoretical limit of human survival.
- Lab experiments at Penn State (Vecellio et al., 2022) found that young, healthy people lost control of their core temperature at about **31°C Tw** in humid heat. So this project treats Tw ≥ 31°C as Extreme (red).

**IMD heat-wave rules** (India Meteorological Department, [definition](https://mausam.imd.gov.in/pdfs/heatcolduser/Definition.pdf)):
- It only counts once Tmax ≥ 40°C (plains) or ≥ 30°C (hills).
- Departure from normal of 4.5-6.4°C is a **heat wave**. More than 6.4°C is a **severe heat wave**.
- Or by the actual temperature: Tmax ≥ 45°C is a heat wave, ≥ 47°C is severe.
- Officially it is *declared* only when 2+ stations in a sub-division meet the rule for 2 consecutive days. We check one point on one day.

- **Warm night:** on a day that reached 40°C, a minimum temperature 4.5-6.4°C above its normal is a warm night, and more than 6.4°C above is a very warm night.

**Normal:** the average maximum temperature for that place on that calendar date, over many years. "Departure" = today's Tmax − normal.

---

## 4. The big picture: five pieces

```
 Open-Meteo API ──► sources.py ──► core.py (the rules) ──► cli.py      (terminal, `heat-risk`)
 NASA POWER API ──┘                    │                └► validate.py (report on past summers)
                                       └── ported to ──► web/engine.js ──► web/app.js (browser)
                                                tests/vectors.json checks both give identical answers
```

The key idea: **all the decisions live in one place** (`core.py`) as **pure functions**. A pure function gives the same output for the same input and does no network or file access. That makes every rule easy to test.

---

## 5. Step 1: the rules (`heatrisk/core.py`)

Go through it function by function:

- `heat_index_c(t_c, rh)`: °C → °F, simple formula, then switch to the Rothfusz regression if needed, apply the corrections, then back to °C.
- `wet_bulb_c(t_c, rh)`: Stull's formula, copied exactly from the paper.
- `felt_c(t_c, rh)`: `max(heat index, air temperature)`. **This is a design decision. See section 11.**
- `hour_level(t_c, rh)`: IMD colour band from the felt temperature (0-3), band from wet-bulb (3 if ≥ 31 else 0), take the max.
- `hard_work_ok(t_c, rh)`: True if felt < 39.4°C and the hour is below orange.
- `imd_flag(tmax, normal, hilly)`: implements both IMD rules and returns the worse one.
- `imd_night_flag(tmax, tmin, tmin_normal)`: IMD's warm-night rule. It only counts when the day reached 40°C, then a minimum 4.5-6.4°C above normal is a warm night, and more than that is a very warm night.
- `_doy(date)` and `daily_normals(records, window=7)`: builds a "normal" for each calendar day. It averages every year's Tmax within ±7 days of that date. Averaging over a window smooths out noise, because 10 years gives only 10 values per exact date but 150 values with a ±7-day window. 29 Feb is folded onto 28 Feb, and the window wraps around New Year.
- `safer_windows(hours, ok)`: finds continuous runs of daytime hours (05-21) where hard work is OK.
- `summarize_day(...)`: puts it all together for one day. If IMD's rule fires, the day is at least orange (red for a severe heat wave).

---

## 6. Step 2: getting real data (`heatrisk/sources.py`)

- **Open-Meteo** (no key): `geocode()` turns a town name into latitude/longitude. `forecast()` gets 7 days of hourly temperature and humidity in local time. `normals()` gets 2011-2020 daily Tmax from the ERA5 archive.
- **NASA POWER** (no key): hourly history back to 2001. It is used only for validation.
- `group_by_day()` turns a long hourly list into `{date: (hours, temps, rhs)}` and **skips missing values** instead of crashing.
- Only the standard library is used (`urllib`, `json`), so there is nothing to install.
- Errors: a "place not found" result raises `LookupError`. API error JSON (for example, a rate limit) raises `RuntimeError`. Network problems arrive as `OSError` (`urllib`'s errors are subclasses of it).

---

## 7. Step 3: the command-line app (`heatrisk/cli.py`)

`pyproject.toml` declares a console script, so `pip install` creates a `heat-risk` command that calls `heatrisk.cli:main`. `argparse` reads either a place name or `--lat/--lon`. If the normals can't be downloaded, the app **carries on** with IMD's absolute rule and says so. Something useful beats a crash. If the forecast itself fails, it prints a clear message and exits with code 1. `--json` prints the same results as JSON for other programs. Messages then go to stderr, so stdout stays valid JSON.

---

## 8. Step 4: the web app (`web/`)

- `engine.js` is a line-by-line port of `core.py`. It works both in Node (for tests) and in the browser (as `window.HeatEngine`).
- **Sharing:** after a search the address becomes `?lat=..&lon=..&name=..`, so the link opens the same place. The WhatsApp button builds a `wa.me` link with a one-line summary. The place name from the link is only ever inserted with `textContent`, never as HTML, so a crafted link can't inject code.
- `app.js` keeps every piece of text in a table `T` with `en` and `hi` versions. Elements in `index.html` carry `data-t="key"`, and `applyLang()` fills them in. The choice is saved in `localStorage`. Then it does this:
  1. Geocodes the town. If several places share the name, it shows buttons so the person can choose.
  2. Fetches the forecast.
  3. Gets the normals: from `localStorage` if cached, otherwise from the archive API.
  4. Summarises each day.
  5. Draws the day cards, the detail panel and the 24-hour colour strip.
- **Offline:** `sw.js` is a service worker that keeps a copy of the app's own files. `app.js` saves the last forecast in `localStorage`, and if the network fails it shows that forecast with a clear "saved on ..." note. `manifest.webmanifest` lets people add it to the home screen like an app.
- **Across India:** `scripts/snapshot.py` runs in GitHub Actions every morning (cron `30 0 * * *` UTC = 6:00 AM IST) and on every deploy. It asks Open-Meteo for ~50 cities (`scripts/cities.json`) in **one** request, runs the same `summarize_day` on each, sorts hottest first and writes `web/today.json`. The page fetches that static file and hides the section if it is missing. This is the "precompute, then serve static files" idea from the scaling answer, in a small form. Limit: the snapshot has no normals, so only IMD's absolute 45/47°C heat-wave rule applies there; tapping a city gives the full outlook.
- There is **no server**. The browser calls the free APIs directly (they allow it with CORS headers). So hosting is free on GitHub Pages, and it can't go down because of your server.
- Accessibility: every colour also has a text label, the buttons have `aria-label`s, the status line uses `aria-live`, and the colours were darkened so white text has enough contrast.

---

## 9. Step 5: testing, and keeping Python and JavaScript identical

There are three kinds of tests:

1. **Correctness against published numbers.** The heat index is checked against the NWS chart (90°F/60% → 100°F, 100°F/50% → 118°F, 96°F/40% → 101°F). Wet-bulb is checked against Stull's worked example (20°C, 50% → 13.7°C). These prove the formulas are typed correctly, which tests generated from your own code never can.
2. **Rule tests:** the edges of the IMD rule (departure 4.4 / 4.5 / 6.4 / 6.5), hills, leap day, year wrap-around, the felt-temperature floor, parsers for both API formats, and the CLI with the network faked by `monkeypatch`.
3. **Parity tests:** `tests/vectors.json` holds inputs and Python's outputs. `tests/engine.test.js` checks that JavaScript gives the same answers. If you change a rule in one language and forget the other, a test fails.

Note: the parity inputs are synthetic (made-up test inputs) and labelled that way. They are not presented as weather.

---

## 10. Step 6: validation on real past heat waves

`scripts/validate.py` downloads 91 days of real hourly data per city from NASA POWER, plus 1991-2020 normals from the same source, and counts how many days land at each level. See `VALIDATION.md` and the README.

What you learn from it:
- The mild control city (Bengaluru) has a median of 0 hours too hot for hard work per day. Delhi has 9. That is a good sign that the rules discriminate.
- **It changed the design.** On the first version's US scale, Delhi was "Danger" on 71 of 91 days. A warning that is always on gets ignored. Switching to IMD's bands brought that down to 36 orange/red days, and every record day stayed red.
- The hottest days in the data match the real record days (Delhi on 28-29 May 2024, Kolkata on 30 April 2024).
- **Reanalysis data is biased.** It read 3.9°C too hot for Kolkata and 1.3°C too hot for Delhi compared with official stations. This is the most important lesson: always check your data source against ground truth before believing it.

- **Grids fail in mountains.** Shimla's grid cell is at 898 m instead of about 2,200 m, so the data says 42°C. Always check the elevation of your grid cell.

What it does **not** prove: that the app reduces harm. Only a real user study could show that.

---

## 11. Design decisions you should be able to defend

1. **"Felt" never below air temperature.** The NWS regression was fitted for humid US conditions. For 48°C at 10% humidity it outputs about 45°C, which would understate India's dry heat. Taking `max(HI, T)` is conservative.
2. **Take the worst of several signals** (heat index, wet-bulb, IMD rule). For a safety tool, a false alarm costs less than a missed alarm, up to a point. See the next item.
3. **Two thresholds for two questions.** "How dangerous is today for the public?" uses IMD's Indian colour bands, which people already recognise. "When can I do heavy work?" uses the stricter NWS line, because a working body makes its own heat. With one threshold for both, you either cry wolf every day or tell labourers that 44°C at noon is fine.
4. **Alert fatigue was measured, not guessed.** The validation showed the US scale lit up "Danger" on 71 of 91 Delhi days, so I switched the day level to IMD's bands (36 days). The UI also leads with **safer hours** and **hours too hot for hard work**, which vary a lot from day to day, and shows **departure from normal** to say what is *unusual*.
5. **10-year normals instead of 30** to fit Open-Meteo's free rate limit. A 30-year request counts as hundreds of API calls. It is cached per ~25 km cell so each place downloads it only once.
6. **No backend, no API keys.** Free to host, nothing to leak, nothing to maintain.

---

## 12. Which needs it meets, and the benefits

| Who | Need | What the tool gives |
|---|---|---|
| Outdoor workers, contractors, delivery riders | When can I work safely this week? | Safer hours per day, hour-by-hour strip |
| Families with elderly people or babies | Which days need extra care? | Day level + plain advice + warning signs + 108/112 |
| Employers, schools, event organisers | Plan shifts, games and assemblies ahead | A 7-day outlook, not just today |
| People in humid cities (Kolkata, Chennai, Mumbai) | "It's only 36°C, why do I feel ill?" | Wet-bulb and heat index make humid heat visible |

Benefits: free, no sign-up, works on a cheap phone browser, uses only public data, and is honest about its limits.

---

## 13. Honest weaknesses, and how you'd fix them

| Weakness | Fix |
|---|---|
| Only English and Hindi (and the Hindi was written by AI, not yet checked by a native speaker) | Add Bengali, Telugu, Marathi and Tamil to the `T` table in `app.js`, and get each one checked by a native speaker |
| No sun, wind or work-rate | Use WBGT (Wet Bulb Globe Temperature), the occupational standard. Needs solar radiation and wind, which Open-Meteo has, and a validated WBGT model (e.g. Liljegren) |
| 10-year reanalysis normals | Use IMD's station normals where available |
| No coastal rule, rough "hills" test | Add a coastline-distance check and use IMD's sub-division list |
| No user testing | Show it to 5-10 workers or a contractor. Measure whether they understand the levels and whether it changes when they work |
| No push alerts | A daily SMS or WhatsApp message would reach far more people than a website. It would need a server and a cost plan |

---

## 14. Interview questions with answers

**Q: Why not just show the temperature?**
Because danger depends on humidity and duration. 36°C at 75% RH has a wet-bulb near 31°C, which lab studies show young healthy adults can't sustain. That is more dangerous than 44°C dry heat, which most apps show as "hotter".

**Q: What is the heat index, and what is its biggest weakness here?**
It is a regression fitted to estimate "felt" temperature for an adult in the shade in US conditions. In very dry, very hot air it can come out below the air temperature, so I floor it at air temperature. It also ignores direct sun, which can add up to 15°F, and wind.

**Q: How do you know your formulas are right?**
Tests compare them with published reference values: the NWS heat-index chart and Stull's worked example. Tests that only compare code with its own earlier output can't catch a typo in a formula.

**Q: How do you keep the JavaScript and Python versions in sync?**
With shared test vectors. Python generates expected outputs into `vectors.json`, and a Node test checks the JS engine against the same file. Any drift fails CI.

**Q: Why did you change from the US heat-index scale to IMD's?**
My own validation showed that on the US scale, Delhi was "Danger" on 71 of 91 summer days, and Chennai in December came out as "High". A constant warning carries no information and gets ignored. IMD's bands are calibrated for India and match the colours people already see. That cut Delhi's orange/red days to 36 without losing any record days. I kept the stricter US line for one question, whether hard physical work is safe, because that is what it was designed for.

**Q: What did you learn from the validation?**
That the data source matters. NASA's reanalysis read Kolkata's record day at 46.9°C when the station measured 43.0°C. Comparing against the place's *own* normal from the same source cancels much of that bias. That is one reason IMD's departure rule is useful.

**Q: Why no backend?**
The APIs allow browser calls, so a backend would add cost, an attack surface and maintenance with no benefit. The trade-off is that I depend on Open-Meteo's free limits, which is why the normals are cached.

**Q: What happens when the API fails?**
Normals failing means the app falls back to IMD's absolute rule and says so. The forecast failing gives a clear error message, not a crash. Missing hourly values are skipped.

**Q: How would you scale this to millions of users?**
Precompute forecasts on a schedule and serve static JSON from a CDN, instead of each browser calling the APIs. The site already does this for ~50 cities (`scripts/snapshot.py`, daily in GitHub Actions); the next step is India's ~780 districts. Then add SMS or WhatsApp alerts for opted-in users.

**Q: Is this safe to rely on?**
No, and the app says so. It is guidance. IMD is the authority. Forecast grids miss urban heat islands. A real deployment would need validation with health data and user testing.

---

## 15. Exercises to make it truly yours

1. Read every Hindi string in `app.js` aloud. Fix anything that sounds unnatural, then add one more language you know.
2. Check the warm-night flag against IMD's published warm-night days for Delhi in June 2024. Does it miss some, and why?
3. Add a "work-rate" option (light / heavy) that lowers the safer-hours threshold for heavy work.
4. Find a data source that handles hill towns (for example, IMD station data for Shimla) and redo the Shimla row properly.
5. Find IMD's station normal for one city and compare it with the app's 10-year ERA5 normal. How big is the gap?
6. Show the app to 3 people who work outdoors. Write down what confused them and fix the top problem.
