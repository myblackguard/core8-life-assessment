---
name: core8-life-assessment
description: Run the Blackguard Core 8 Assessment with a business owner or leader, area by area, then deliver a branded PDF and an interactive visual of their top 3 MITs (Most Important Things) in each of the 8 areas.
---

# Core 8 Assessment

A life and leadership coaching assessment for business owners and leaders.
It covers 8 areas of success:

1. Self Awareness
2. Accountability
3. Performance
4. Communication
5. Time Management
6. Emotional Intelligence
7. Consistency
8. Execution

Each area has 5 statements rated 1-10 plus 1 reflection question (6 prompts per area, 48 total, about 15 minutes).
At the end the person gets:

- A branded **PDF report** (cover, snapshot radar chart, first 3 moves, top 3 MITs per area)
- An **interactive visual** (clickable radar chart; each area opens its top 3 MITs with "Done" checkboxes)

## Files

- `references/questions.json` — all 8 areas, statements, reverse-scored flags, the MIT action tied to each statement, and the reflection question. This is the source of truth. Never invent or reword questions during a session.
- `scripts/score.py` — scores answers and picks the top 3 MITs per area.
- `scripts/build_pdf.py` — builds the PDF (needs `reportlab`).
- `scripts/build_visual.py` — builds the interactive HTML page.
- `assets/brand.json` — Blackguard name and colors. Change colors here; both outputs pick them up.

## Step 1: Open the session

Read `references/questions.json` first.

Then, in a warm, direct, coach-like tone:

- Ask for their first name (for the report cover).
- Explain in 3 short lines: 8 areas, 6 prompts each, about 15 minutes. Rate each statement 1-10 (1 = not true of me, 10 = completely true of me). Answer for how things are now, not how they want them to be.
- Tell them some statements describe habits to avoid. They should still rate honestly how true each one is. The scoring handles it.

## Step 2: Run each area, one at a time

For each area, in the order in `questions.json`:

1. Show the area name, its number (e.g. "Area 3 of 8"), and its one-line `intro`.
2. Ask all 5 statements together as a numbered list. Ask for 5 numbers back (e.g. "7, 5, 8, 4, 6").
   - If the AskUserQuestion tool is available, you may use it, but a plain numbered list is faster for 5 ratings.
3. Then ask the `reflection` question on its own. Wait for the answer.
4. Validate: exactly 5 whole numbers from 1-10. If an answer is missing or out of range, ask only for the missing one.
5. Give one short, specific line of acknowledgement (not praise, not a score yet). Move to the next area.

Rules during the session:

- Do not show scores or MITs until all 8 areas are done.
- Do not skip areas. If the person wants to stop, tell them where they left off so they can resume later. Keep their answers in the conversation.
- If they ask to change an earlier rating, update it.
- Keep your own words short between areas. The person is doing the work.

## Step 3: Score

Write the answers to `answers.json` in the working directory:

```json
{
  "name": "Jordan",
  "date": "YYYY-MM-DD",
  "ratings": {"sa1": 7, "sa2": 5, "...": 0},
  "reflections": {"self_awareness": "their words", "accountability": "...", "...": ""}
}
```

Item ids are in `questions.json` (`sa1`-`sa5`, `ac1`-`ac5`, `pf`, `cm`, `tm`, `ei`, `cs`, `ex`). Reflections key by area `id`. Use the person's exact words in reflections.

Run:

```bash
python3 scripts/score.py answers.json results.json
```

How scoring works:

- Reverse-scored statements (`"reverse": true`) count as 11 minus the rating.
- Area score = average of its 5 adjusted scores (1-10).
- Bands: Focus (below 5), Building (5-7.9), Strength (8+).
- Top 3 MITs per area = the actions tied to the 3 lowest adjusted scores in that area.
- Priority areas = the 3 lowest-scoring areas. Their #1 MITs become "Your first 3 moves."

## Step 4: Personalize

Open `results.json` and fill in these empty fields. Use the person's ratings and reflection answers. Keep each one short and specific.

- `summary` (top level): 2-3 sentences. Name the strongest area, the 3 priority areas, and the pattern you see across them.
- `coach_note` (each area): 1-2 sentences on what their answers show in this area. Quote or reference their reflection where it fits.
- `why` (each MIT): 1 sentence tying this action to their situation. Use their reflection words or the statement they rated low. Example: "You said client calls eat your mornings, so this protects the first 90 minutes."

You may tighten an MIT `action` to fit their reflection (e.g. name the project they mentioned), but keep the same action. Do not change scores, order, or which MITs were picked.

Style: plain words, short sentences, active voice, talk to them as "you." No hype, no cliches, no diagnoses. If a reflection mentions a health, money, or personal crisis, stay respectful and suggest a qualified professional where it fits instead of coaching on it.

## Step 5: Build the outputs

```bash
python3 scripts/build_pdf.py results.json "Core 8 Report - <Name>.pdf"
python3 scripts/build_visual.py results.json "Core 8 Visual - <Name>.html"
```

Run the scripts with paths relative to this skill's folder, or `cd` into it first. If `reportlab` is missing, install it (`pip install reportlab`, add `--break-system-packages` if needed).

Check both before delivering:

- Open the PDF (render a page to an image if you can) and confirm the cover, radar chart, and area pages look right and no text is cut off.
- Confirm the HTML has all 8 areas and the first-3-moves cards.

## Step 6: Deliver

- Send the PDF as a file.
- For the visual: if an artifact or page-publishing tool is available, publish the HTML as an artifact so they get a live link. Otherwise send the HTML file.
- In chat, give a short wrap-up:
  - Overall score and strongest area (one line)
  - Their first 3 moves (the #1 MIT from each priority area)
  - One open question to think about, e.g. "Which of these 3 moves will you do before Friday?"

Do not paste every MIT into chat. The PDF and visual hold them.

## Re-taking the assessment

If the person took it before and shares their old `results.json` or PDF, compare area scores and call out the biggest gain and the biggest drop in the wrap-up.
