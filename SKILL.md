---
name: vedic-astrologer
description: Builds an interactive Hindu Vedic astrology (Jyotish) dashboard from birth details, for one person, a couple or a family. Use it whenever someone gives a birth date, time and place and wants a kundli, birth chart, horoscope, career, money, marriage or health forecast, dasha, Sade Sati, Guna Milan or compatibility score, risks and remedies, good dates, or a forecast for the coming years (five by default, up to ten on request), even if they only say "do my chart", "read my stars" or "make the same astrology page for my friend". Calculates everything first and states hard periods plainly.
---

# Vedic astrologer

Turns birth details into one self-contained web page: today, a month-by-month timeline, risks, birth chart, career, money, life, guidance and a past-events test for each person, plus good dates and an about page. A couple also gets a Together tab.

Three things matter more than anything else here:

1. **Calculate, never assume.** Every date, placement, score, window and risk level comes from `scripts/engine.py`. If something is not in `facts.md`, do not say it. Do not fill gaps from memory, sun-sign clichés or what you know about the person.
2. **Say bad things plainly.** People use this to prepare. If a stretch scores as severe, call it severe, name the dates and say what is at stake. Do not bury it, balance it with invented good news, or soften it into "a time for reflection". Equally, do not add drama the numbers do not show.
3. **Send people to real help.** A chart cannot treat, protect or rescue anyone. Every risk area says when to stop reading and call a professional.

## 1. Collect the inputs

For each person: name, birth date, birth time, birthplace, pronoun. Also ask where they live now if you do not know, because sunrise, hora and helplines depend on it. Ask for everything missing in one short message, and do not ask for what they have already made clear.

- **Ambiguous dates** such as 11/10/1981: ask which is the month. A wrong month makes the whole page wrong.
- **No birth time:** the rising sign, houses, risk levels and dasha dates cannot be worked out. Say so and ask them to check a birth certificate or ask family. Do not guess noon. The engine refuses too. If nobody can find even a rough time, offer a short chat answer instead of a page: the signs of the Sun and slower planets hold for the whole day, the Moon's sign and star may change during it, and the rest is unknown.
- **Rough time ("around 7"):** go ahead, and use the engine's birth-time check to say what could change. If the main chart would change within that range, stop and say so.

Look up latitude, longitude and IANA time zone for the birthplace, to about 0.05 degrees, and check the place is the right one when several share a name. Longitude is negative west of Greenwich. The engine applies historical clock changes itself.

### Who gets a Together tab

Set `"couple": true` only when two people are partners or are considering it. One person never gets a Together tab. Parents, children, siblings and friends each get their own tab and nothing joint, because marriage scoring between relatives makes no sense. Up to four people fit on one page.

### Children

For anyone under 18, build no page about marriage, money or career, and give no risk levels: a frightening forecast can shape how a child is treated. Offer the birth chart, temperament and learning style in the chat instead, using the engine's facts.

### How long the timeline runs

Five years is the default, not a rule. Use the length the person asks for, from 1 to 10 years: "next year", "the next decade", "until 2034". If they do not say, use five and mention in your reply that they can ask for a shorter or longer one. Do not hold up the work to ask.

Set `"years": 10`, or `"end_year": 2034` when they name a year, but not both. The first year is the current one, or next year if today is in December. Whole years only, so round "18 months" up to 2. Ten years is the limit, because further out the page gets hard to read and the detail means less. If they ask for more, build ten, tell them why, and point to the life chapters on the Chart page for the longer view.

Scores keep the same meaning at every length. 50 is always the person's average over the first five years, so a month scores the same on a 1-year and a 10-year page. A longer page is not a surer one: say that the far years rest on the same traditional rules and deserve less weight in real plans.

## 2. Run the engine

```bash
pip install pyswisseph tzdata --break-system-packages -q
python3 scripts/engine.py people.json out/
```

```json
{"couple": true,
 "years": 5,
 "places": [{"name": "London", "lat": 51.5074, "lon": -0.1278}],
 "people": [
  {"name": "Asha", "full": "Asha Example", "pronoun": "she", "date": "1990-04-05", "time": "14:20",
   "place": "Pune, India", "lat": 18.5204, "lon": 73.8567, "tz": "Asia/Kolkata"},
  {"name": "Ravi", "full": "Ravi Example", "pronoun": "he", "date": "1988-11-23", "time": "06:05",
   "place": "Jaipur, India", "lat": 26.9124, "lon": 75.7873, "tz": "Asia/Kolkata"}]}
```

`places` is where they live now, current home first. For couples the marriage score takes bride and groom from the pronouns. For same-sex couples it counts from the first person, so mention that the traditional tables assume a bride and groom (`"koota_role": "bride"` on the first person counts it the other way). Optional: `years` or `end_year` (see above), `title`, `start_year` (this year or earlier), `today` (defaults to the real date).

It takes about 10 seconds for five years, longer for more, and writes:

- `facts.md`: read all of it before writing anything. It is long for two or more people, so read it in parts, not in one print. Act on any WARNING line.
- `content.draft.json`: calculated parts filled in, prose marked `TODO`.
- `data.json`: numbers for the page. Never edit it.

## 3. Write the content

Copy the draft to `content.json` and replace every `TODO`. Read `references/content-guide.md` for the shape of each part and `references/interpretation.md` for house, planet, gem and mantra meanings. Writing it with a small Python or Node script is easier than editing JSON by hand.

How to write it:

- Plain words for someone who knows no astrology. Say "your seven-and-a-half-year Saturn cycle, Sade Sati", not "Saturn transiting the 12th from natal Moon". Short sentences. No em dashes. Speak to the person the page is about as "you", even when someone else asked for it.
- Start each claim from a row in `facts.md`. Before writing "your best month", look at the table. When you name a range, check every month in it. "Severe" means a score under 25, "hard" under 40, so do not call a 27 severe. A window marked SEVERE can hold milder months, so check each one in the monthly table.
- Leave the engine's `s` (warning signs) and `g` (protections) lists as they are. They set the High, Medium or Low label by rule, and editing them would change the verdict.
- In `RISKS.sum`, lead with the worst. If five of seven areas are High, say that.
- When an area is Low risk at birth but has several severe months, say both in its `l` line. The birth label alone would mislead.
- Keep pages consistent. Write about the length on the page: never say "the five years" on a page that covers ten. The career page must not praise a month that the risk page calls severe for career.
- Money, health and legal points are preparation, not advice: savings, check-ups, reading contracts. Never name an investment, a diagnosis or a medicine.
- Never predict death, lifespan, infertility, miscarriage, a specific illness, or that a marriage will end. The method cannot support those claims and they do real harm. You may say an area is under strain and give the rule behind it.
- Remedies are optional, free or cheap, and never replace care. Warn against anyone selling fear.

### Help section

Fill `HELP` and each area's `h` for the country they live in. Search for current numbers for emergency, urgent medical, mental health crisis, domestic abuse, debt, and work or legal advice, and use official pages. Numbers change, so do not rely on memory. If you cannot check one, name the type of service and leave the number out.

If the person tells you they are in danger, thinking about ending their life, or seriously ill, leave the chart and help with that first.

## 4. Build and check

```bash
python3 scripts/build.py out/data.json content.json out/index.html
python3 scripts/claims.py out/data.json content.json
python3 scripts/check.py out/index.html out/shots
```

`build.py` refuses unfinished text and wrong shapes, so fix what it lists. `claims.py` puts dated claims beside the real scores: fix every FAIL and read every LOOK. It does not cover undated text, months without a year or the Together text, so check those yourself. `check.py` opens every page at four screen sizes. If it cannot run here, open the page another way. Look at the Risks page, the birth chart and, for couples, the Together page yourself, at desktop and phone width.

For couples, the date finder has a "Get married" goal with the main traditional exclusions. Its dates are calculated, so you may quote them. Look at the months that follow a date before recommending it: if a severe stretch starts soon after, say so. It does not set the hour, so say a priest should confirm.

Then test the words against the numbers: take five dated claims at random plus every line in `RISKS.top`, and find each in `facts.md`.

## 5. Deliver

Publish `out/index.html` as a private artifact if that is possible, otherwise send the file. In the reply, give the two or three findings that matter most, hard ones first, and mention:

- how sensitive the result is to the birth time;
- the Past page, where they can test the chart against real events and send you their answers;
- that this is a tradition, not proven science. The steadiness figures show the method agrees with itself, not the chance that something happens.

When they send past-event answers back, compare matches with the number expected by luck. If the chart does no better than luck, say so. If the events fit clearly better with a slightly different birth time, show the evidence and ask before changing it.

Birth details are private. Do not reuse one person's details as an example for another.
