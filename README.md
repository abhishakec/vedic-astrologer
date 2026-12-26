<p align="center">
  <img src=".github/cover.png" alt="Vedic Astrologer: birth details in, an honest timeline out. A Hindu Vedic astrology skill for AI agents" width="960">
</p>

<p align="center">
  <img alt="Hindu Vedic, Lahiri sidereal" src="https://img.shields.io/badge/Hindu%20Vedic-Lahiri%20sidereal-FF8A66?style=for-the-badge">
  <img alt="Timeline from 1 to 10 years" src="https://img.shields.io/badge/Timeline-1%20to%2010%20years-6E5BD6?style=for-the-badge">
  <img alt="One person, couples and families" src="https://img.shields.io/badge/For-1%20person%20%C2%B7%20couples%20%C2%B7%20families-2F81C7?style=for-the-badge">
  <img alt="HTML, interactive" src="https://img.shields.io/badge/HTML-interactive-E34F26?style=for-the-badge&logo=html5&logoColor=white">
  <img alt="Swiss Ephemeris" src="https://img.shields.io/badge/Positions-Swiss%20Ephemeris-0B7285?style=for-the-badge">
  <img alt="Python 3.9 or later" src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <a href="https://github.com/abhishakec/vedic-astrologer/actions/workflows/ci.yml"><img alt="CI status" src="https://img.shields.io/github/actions/workflow/status/abhishakec/vedic-astrologer/ci.yml?branch=main&style=for-the-badge&logo=github&logoColor=white&label=CI"></a>
  <a href="https://github.com/abhishakec/vedic-astrologer/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/abhishakec/vedic-astrologer?style=for-the-badge&logo=github&logoColor=white&label=Release&color=C2255C"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-2E844A?style=for-the-badge"></a>
</p>

<p align="center">
  <a href="#-quick-start"><strong>Quick start</strong></a> &nbsp;·&nbsp;
  <a href="#2-have-the-birth-details-ready"><strong>Birth details</strong></a> &nbsp;·&nbsp;
  <a href="#-what-you-get"><strong>What you get</strong></a> &nbsp;·&nbsp;
  <a href="#-how-it-works"><strong>How it works</strong></a> &nbsp;·&nbsp;
  <a href="#-how-honest-is-it"><strong>How honest is it?</strong></a> &nbsp;·&nbsp;
  <a href="#-evals"><strong>Evals</strong></a> &nbsp;·&nbsp;
  <a href="SKILL.md"><strong>Skill instructions</strong></a> &nbsp;·&nbsp;
  <a href="#-credits"><strong>Credits</strong></a>
</p>

<p align="center">
  <a href="https://github.com/abhishakec/vedic-astrologer/stargazers"><img alt="Star Vedic Astrologer on GitHub" src="https://img.shields.io/github/stars/abhishakec/vedic-astrologer?style=for-the-badge&logo=github&label=%E2%AD%90%20Star%20Vedic%20Astrologer&color=FFD66E&labelColor=1E1B3A"></a>
</p>

---

<h3 align="center">Calculated first. Written plainly. Hard months included.</h3>

**Vedic Astrologer** is an AI-agent skill that turns a birth date, time and place into one interactive web page: birth chart, month-by-month timeline, risks and remedies, career, money, good dates and, for couples, a marriage match. An engine does the maths. The agent explains the result in simple words and may not add anything the engine did not calculate.

<img alt="Important" src="https://img.shields.io/badge/IMPORTANT-Read%20this%20first-8250DF?style=for-the-badge">

> Astrology is a tradition, not proven science. This is not medical, legal, financial or mental health advice, and it never replaces a professional. Every page says when to stop reading and get help.

## ✨ Why this one

<table>
<tr>
<td width="50%" valign="top">

**🧮 Calculates, never guesses**<br> Swiss Ephemeris positions, Lahiri zodiac, historical time zones. No birth time means no page: the engine refuses.

</td>
<td width="50%" valign="top">

**⚠️ Says the hard part**<br> Severe months are marked severe, with a score and dates. Warning signs come from fixed rules, so they cannot be talked down.

</td>
</tr>
<tr>
<td width="50%" valign="top">

**🛟 Knows its limits**<br> Each risk has a clear point to call a doctor, adviser or helpline, checked for the country the person lives in.

</td>
<td width="50%" valign="top">

**🧪 Can be proved wrong**<br> A Past page makes dated claims to mark right or wrong, and compares the hits with plain luck.

</td>
</tr>
<tr>
<td width="50%" valign="top">

**👥 Fits who is asking**<br> One person gets one tab. A couple also gets a Together tab. Relatives and friends get a tab each and no marriage score.

</td>
<td width="50%" valign="top">

**🔒 Stays private**<br> One HTML file. Birth details are not sent to any astrology service, and notes stay in the reader's own browser.

</td>
</tr>
</table>

## 🚀 Quick start

### 1. Install

```bash
npx skills add abhishakec/vedic-astrologer
```

Or clone it:

```bash
git clone https://github.com/abhishakec/vedic-astrologer.git ~/.claude/skills/vedic-astrologer
pip install -r ~/.claude/skills/vedic-astrologer/requirements.txt
```

In the Claude app, download `vedic-astrologer.skill` from the [latest release](https://github.com/abhishakec/vedic-astrologer/releases/latest) and add it as a skill.

**Updating:** run `npx skills update`, or `git -C ~/.claude/skills/vedic-astrologer pull` if you cloned it. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

### 2. Have the birth details ready

The result is only as good as these three, for each person:

| Give it | For best results | Why it matters |
| --- | --- | --- |
| 📅 **Date of birth** | Write the month as a word: 3 March 1992, not 03/03/92 | 04/05 could be April or May, and the wrong month makes a different chart |
| 🕘 **Time of birth** | To the minute, with am or pm, from a birth certificate or hospital record | The rising sign changes about every two hours, and each minute moves the life-period dates by 1 to 5 days |
| 📍 **Place of birth** | Town or city, and country | Sets the time zone and the rising sign |

Use the local clock time at the place of birth. The skill handles time zones and daylight saving. A rough time still works, and the page says what could change. With no time at all it won't build a page.

It also helps to say **where the person lives now**, for daily timings and helplines, and **how many years** you want, from 1 to 10.

Copy and fill in:

```text
Make a Vedic astrology dashboard for:
Name:
Date of birth:
Time of birth:
Place of birth (town, country):
Lives now in:
Years to cover: 5
```

For a couple or family, repeat the details for each person and say how they are related.

### 3. Ask your agent

| You say | You get |
| --- | --- |
| _"Do a Vedic astrology dashboard for me. Born 3 March 1992, 9:15pm, Leeds. I live in London."_ | One tab with ten pages, plus good dates |
| _"We're thinking of getting married. Can you match our kundlis and do a five-year forecast?"_ | A tab each, a Together tab and the score out of 36 |
| _"Same again, but for the next ten years."_ or _"up to 2034"_ | A longer timeline: 1 to 10 years, five if you don't say |
| _"Make charts for me, my mum and my brother."_ | A tab each, no marriage score |
| _"My friend was born 04/05/1985 and doesn't know the time."_ | Questions, not a guess |

### 4. Or run it by hand

```bash
python3 scripts/engine.py people.json out/          # charts, scores, facts.md, a draft to fill in
python3 scripts/build.py out/data.json content.json out/index.html
python3 scripts/claims.py out/data.json content.json # dated claims against the real scores
python3 scripts/check.py out/index.html             # every page at four screen sizes
```

Set the length in `people.json` with `"years": 10` or `"end_year": 2034`. The limit is ten years. Leave both out for five.

## 🔭 What you get

These pictures use made-up people. Open [the sample page](examples/couple.html) in a browser to try it.

<table>
<tr>
<td width="50%" valign="top"><img src="docs/previews/today.webp" alt="Today page with the live sky wheel, golden window and schedule" width="100%"><br><b>Today</b><br>Live sky over the birth chart, best hours, Rahu Kaal, panchang, tasks, water, mood and habits.</td>
<td width="50%" valign="top"><img src="docs/previews/risks.webp" alt="Risks page with the hardest stretches first" width="100%"><br><b>Risks</b><br>Seven areas month by month, why, how to protect yourself, the Hindu remedy and when to get help.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/previews/chart.webp" alt="Birth chart page with Rashi and Navamsa charts" width="100%"><br><b>Birth chart</b><br>Rashi and Navamsa in the North Indian style, planets, strengths, life chapters.</td>
<td width="50%" valign="top"><img src="docs/previews/match.webp" alt="Together page with the marriage score out of 36" width="100%"><br><b>Together</b><br>Guna Milan with all eight factors, how the charts affect each other, key periods and a plan.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/previews/timeline.webp" alt="Five-year timeline for a couple with both charts on one wheel" width="100%"><br><b>Timeline</b><br>Drag through every month and watch the planets move over the birth chart.</td>
<td width="50%" valign="top"><img src="docs/previews/dates.webp" alt="Dates page listing wedding dates with a warning about hard months close by" width="100%"><br><b>Dates</b><br>Good days for a goal, including weddings, with a warning when hard months are close.</td>
</tr>
<tr>
<td colspan="2" valign="top"><img src="docs/previews/risk-map.webp" alt="Risk map with seven areas across sixty months" width="100%"><br><b>Risk map</b><br>Brighter means harder. Each area opens to show the reason, the protection steps and when to get professional help.</td>
</tr>
</table>

### 📱 On a phone

<img src="docs/previews/phone.webp" alt="Four phone screens: Today, Timeline, Risks and Together" width="100%">

Also: **Career**, **Money**, **Life**, **Guidance** (stones, mantras, actions) and **Past** (test it against real life).

## ⚙️ How it works

| Step | What happens |
| --- | --- |
| **1. Positions** | Nine grahas and the rising sign, sidereal Lahiri, whole-sign houses, plus the Navamsa |
| **2. Scores** | For each day: Vimshottari dasha to the third level, transits from the Moon, Ashtakavarga, Vedic aspects, Sade Sati and the daily star. 50 is that person's own average over the first five years, so a month scores the same however long the timeline is |
| **3. Risk windows** | 100 reruns with the birth time and rule weights shaken. A window has to survive most of them, or score as severe |
| **4. Facts file** | Everything the agent may say, with tables. Nothing else is allowed on the page |
| **5. Writing** | The agent explains the facts in plain words, following [`SKILL.md`](SKILL.md) |
| **6. Checks** | The build refuses unfinished content, dated claims are compared with the scores, and every page is opened at four sizes |

## ⚖️ How honest is it?

- **Positions are solid.** They come from the Swiss Ephemeris, which is built on NASA JPL data.
- **Rules are traditional.** Schools disagree on some tables, such as Vashya and Gana points. The page says so.
- **Weights are a judgement.** Tradition does not say how much a transit counts against a dasha. The steadiness figure shows the method agrees with itself, not that an event will happen.
- **Birth time matters.** The page states how many minutes would change the charts.
- **Some things are off limits.** It does not predict death, illness, infertility or divorce, and it builds no forecast page for children.

## 🧪 Evals

`evals/` holds a regression script with made-up people and three agent test cases.

| Test, December 2026 | Result |
| --- | --- |
| Regression script, 55 checks: one person, a couple, a mother and daughter, a family of four, and timelines of 1, 7 and 10 years | All pass |
| Agent test cases, 20 checks across 3 requests, with the skill | 20 of 20 |
| The same requests without the skill | 20 of 20 |

A capable agent already does well on those checks, so they don't show the skill is better. What it adds is month-level scores, risk levels set by rule, a page tested at four sizes and a checker for written claims. The no-skill run also caught a wrong value in this skill's temperament table, since fixed. The graded pages came from the first version of the skill.

## 📁 What is inside

| Path | What it is |
| --- | --- |
| `SKILL.md` | Instructions the agent follows |
| `scripts/engine.py` | All calculations |
| `scripts/build.py`, `claims.py`, `check.py` | Page builder, claim checker and page checker |
| `references/` | Content guide, and house, planet, stone and mantra meanings |
| `assets/template.html` | The page, with no personal data in it |
| `evals/` | Regression checks and agent test cases |

## 🤝 Contributing

Corrections with a source are very welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), and please never post anyone's real birth details.

## 🙏 Credits

[Swiss Ephemeris](https://www.astro.com/swisseph/) through [pyswisseph](https://github.com/astrorigin/pyswisseph), [threex.planets](https://github.com/jeromeetienne/threex.planets) surface maps, [Phosphor](https://phosphoricons.com/) icons and the [Inter](https://rsms.me/inter/) typeface. Terms are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

## 📄 License

[MIT](LICENSE) for this repository's own code and text. The Swiss Ephemeris is installed separately and is AGPL or commercial, so check its terms before you use the engine in a closed product.

<p align="center">Made by <a href="https://github.com/abhishakec">Abhishake Chandra</a></p>
