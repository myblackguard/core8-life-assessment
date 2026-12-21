# Core 8 Assessment

**A Claude skill that walks business owners and leaders through 8 areas of success. Then it hands them their top 3 Most Important Things (MITs) in each one.**

![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757) ![License: MIT](https://img.shields.io/badge/License-MIT-green)

Most assessments end with a score. This one ends with a to-do list: 24 specific actions, ranked by where you scored lowest.

## The 8 areas

| # | Area | The question behind it |
|---|---|---|
| 1 | **Self Awareness** | Do you know who you are, what you want, and how you really spend your life? |
| 2 | **Accountability** | Do you own your results and keep your word to yourself? |
| 3 | **Performance** | Does your effort turn into results that move the business? |
| 4 | **Communication** | Do people understand you, and do you understand them? |
| 5 | **Time Management** | Do your hours go to what matters most? |
| 6 | **Emotional Intelligence** | Do you manage your emotions, or do they manage you? |
| 7 | **Consistency** | Do you keep showing up after the excitement fades? |
| 8 | **Execution** | Do your ideas turn into finished work? |

## How a session works

1. **Rate.** 5 statements per area, 1-10. About 15 minutes total.
2. **Reflect.** 1 open question per area, in your own words.
3. **Score.** Each area gets a score and a band: Focus (below 5), Building (5-7.9), Strength (8+). Statements that describe bad habits are reverse scored.
4. **Pick MITs.** Your 3 lowest-scoring statements in each area become that area's top 3 MITs. Each statement maps to one concrete action.
5. **Personalize.** Claude ties each MIT to what you said in your reflections.
6. **Deliver.** You get a PDF report and an interactive visual.

No scores show until all 8 areas are done, so early results don't color later answers.

## What you get

- **PDF report:** cover with your overall score, a radar chart of all 8 areas, "Your first 3 moves" (the #1 MIT from your 3 lowest areas), and the top 3 MITs for every area.
- **Interactive visual:** a clickable radar chart. Tap an area to see its MITs and check them off as you finish them.

## Install

**Claude.ai / Claude app**
1. Download this repo as a zip, or zip the `skills/core8-life-assessment` folder.
2. Upload it in your Claude skills settings.
3. Say: *"Run the Core 8 Assessment with me."*

**Claude Code**
```bash
git clone https://github.com/myblackguard/core8-life-assessment.git
cp -r core8-life-assessment/skills/core8-life-assessment ~/.claude/skills/
pip install reportlab
```

## Repo layout
```
skills/core8-life-assessment/
  SKILL.md                    # session flow, scoring rules, delivery
  references/questions.json   # 8 areas, 40 statements, 8 reflections, 40 MIT actions
  scripts/score.py            # scores answers, picks the top 3 MITs per area
  scripts/build_pdf.py        # branded PDF report
  scripts/build_visual.py     # self-contained interactive HTML
  assets/brand.json           # name and colors for both outputs
```

## Make it yours

- **Branding:** change the name and colors in `assets/brand.json`.
- **Questions:** edit `references/questions.json`. Every statement needs an `mit` action and a `reverse` flag.

## Design choices

- **Actions, not labels.** Every low score points to one thing you can do this week.
- **Your words, not ours.** The reflection answers shape why each MIT matters to you.
- **Same questions every time.** The skill never rewords questions mid-session, so you can retake it in 90 days and compare.
- **Start with 3.** You get 24 MITs, but the report tells you which 3 to do first.

## Built by

**Michael Burks Jr.**, founder of Blackguard. I reverse-engineer the challenges high-level professionals face and build solutions that get results.

**Get clarity on your business today:** [booking.michaelburksjr.com](https://booking.michaelburksjr.com)

More work: [github.com/myblackguard](https://github.com/myblackguard)

Which of the 8 areas would you score lowest on right now?
