# Content guide

`content.json` is keyed by person: `a` is the first person, `m` the second, `c` and `d` the next two. The draft already uses the right keys. Allowed tags inside text: `a`, `b`, `strong`, `em`, `br`.

| Key | Shape | Notes |
|---|---|---|
| `YR.a` | One label per year, 2 to 4 words | The draft has the right number. Couples also have `YR.t` |
| `STORY.a` | Rows of `[title, text, do this, go easy on]` | The draft gives one per quarter, or one per half-year above 7 years. You may also use 12 months then quarters, or every month. `build.py` lists the counts it accepts. Mention real dates: phase changes, sign changes, birthdays |
| `BIO.a.lead` | One or two short sentences | The whole timeline in a breath, hard part included |
| `BIO.a.big` | Rising, Moon, Sun rows | Third item is one sentence |
| `BIO.a.rashi`, `.nav` | 2 or 3 sentences each | Main chart, then inner chart |
| `BIO.a.car`, `.wea` | `[planet, role, where, text, verdict]` | The verdict must match the State column. A planet hidden by the Sun or pressed by Saturn is not simply "Good" |
| `BIO.a.ph`, `.now` | Phases with dates | Dates are prefilled |
| `CAREER.a` | `sum`, `y` (one row per year: `[title, text, best months, watch]`), `fit`, `how` | |
| `WEALTH.a` | `sum`, `y`, `wind` (unexpected money), `rem` (habits) | No investment picks |
| `LIFE.a` | Rows `[heading, text]` | Health, love, one theme special to this chart, inner life |
| `GUIDE.a` | `wear`, `gem`, `man`, `act` | `wear` is prefilled. Rows `[stone, status, why]`, `[mantra, why and weekday]`, dated actions |
| `LCH.a` | `[from year, to year, name, text]` | Years and names prefilled |
| `PAST.a` | `[yyyymm, label, claim, id]` | Write each claim so it can be wrong: "Work was blocked", not "a time of change". Include hard ones. The draft gives the score of each area, so build the claim from the highest or lowest one. Never change the id |
| `RISKS.a` | See below | |
| `HELP` | 5 or 6 rows `[icon, title, text]` | Icons: `first-aid-kit`, `flower-lotus`, `shield-warning`, `wallet`, `scales`, `house-line` |
| `TOG` | Couples only, see below | |

## RISKS

- `sum`: hardest stretches first, then the areas marked High.
- `top`: 3 to 6 cards `[dates, title, what and why, one protective step]`. Pick them from "Months with 3 or more areas under pressure" and from any run marked SEVERE.
- `area`: seven areas: `money`, `well` (health), `love`, `family`, `career`, `calm` (peace of mind), `clash` (disputes and accidents). Each has:
  - `l`: one honest line that covers both the birth-chart level and the worst months.
  - `s`, `g`: prefilled by rule. Leave them.
  - `look`: what trouble would look like in daily life.
  - `h`: completes the sentence "Get professional help if ...". Give a clear trigger and who to call.
  - `p`: four practical steps, dated where timing matters, each doable without spending much.
  - `r`: `[planet, mantra, weekday, what to do or give]`.
  - `past`: prefilled when available. Leave it.

## TOG (couples)

- `title`: how the two timelines fit. Only say one steadies the other if the "When X is low" line in `facts.md` clearly shows it (well over half the months).
- `head`: verdict on the Guna Milan score. Under 18 is below the usual pass mark, and the page should say so plainly.
- `fate`: `{title, text, hold, work}`, their shared story. If love is High for either person, say so here.
- `match`: rows `[title, text, 1 to 5]` drawn from Links, including the difficult links.
- `koota`: rows `[name, points, out of, text]`. Points are calculated. Write only the text.
- `guna`, `mars`: what the score does and does not cover, and Mangal without scaremongering.
- `toA`, `toM`: `[area, text]`, what the other person changes, written to the reader as "you".
- `both`: four things they create together, at least one of them a difficulty.
- `key`: rows `[dates in words, title, text, best move, type, first index, last index]`. Type is `up`, `turn` or `down`. The index counts months from January of the start year: 0 is that January, and the last December is 12 times the number of years, minus 1 (59 for five years).
- `plan`: about six habits.
