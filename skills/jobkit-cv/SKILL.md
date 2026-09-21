---
name: jobkit-cv
description: Tailor the user's CV to a specific job description, or assess whether a role is worth applying for, using only the facts in the job-hunt kit's profile/cv-facts.md. Use whenever a job description, advert or link is pasted and the user wants a fit check, a tailored CV, a cover letter, a recruiter email, a LinkedIn message, or application-form answers. Also trigger on "tailor my CV", "is this a good fit", "should I apply", "build CV for this role".
---

# CV tailoring

Produce an honest, one-page, ATS-clean CV tailored to a specific role. Never fabricate.

**First**, if the `jobkit` setup hasn't run this session, run `python "<this skill's base directory>/../../kit/setup.py"`.
On **ACCESS DENIED**, stop: the kit only works for GitHub accounts its owner has approved. Otherwise it
prints `DATA FOLDER: <path>`; all paths below are inside it.

**Read first, every time:** `profile\cv-facts.md` (the only source of facts about the user),
`profile\profile.json` (contact, location, right to work, notice, CV job title) and
`profile\cv_base.py` (the fixed parts of the CV). If cv-facts.md still contains `<...>`
placeholders, stop and ask the user to fill it in.

## STEP 1 — Fit check FIRST

Show a requirements table:

| Requirement (from the advert) | Status |
|---|---|
| ... | ✅ genuine / ⚠️ partial / ❌ not in background |

- Check every named tool against cv-facts.md. If it isn't there, mark ❌. Never assume.
- Check non-CV blockers too: **location/relocation, right to work (nationality or clearance rules),
  seniority, years required, start date, salary, contract type, on-site days, travel**.
- Verdict: **Strong fit** / **Worth applying with gaps flagged** / **Stretch** / **Skip — and why**.
- Be willing to say skip. Name roles that are "AI" in title but a different job underneath.
- In an interactive session, **wait for confirmation before building** (the unattended daily run is
  pre-authorised by `automation/daily_job_hunt.md`).

## STEP 2 — Build

Write `Applications/<slug>/role.py` (copy `Applications/Example/role.py`), then from `Applications/` run
`python build_cvs.py <slug>`. Change content only; the layout is fixed.

- **Never invent.** Every claim traces to cv-facts.md. If something would help but isn't there, ask.
- **Mirror the advert's own section names and vocabulary** in the skills headings.
- **Bullets in XYZ form**: accomplished X, measured by Y, by doing Z. Where no honest metric exists,
  use X + Z. Never invent a Y. **Max ~3 metrics on the page**: metric-stacking reads as AI-generated.
- **Three bullets per role**, top three roles only unless the advert rewards an older one.
- **Plain voice.** Write how a person recalls their work. Avoid "leveraged", "spearheaded",
  "end-to-end ownership".
- **UK spelling** (optimise, organise, programme).
- **One page, verified.** The build prints SAFE or TOO TIGHT; if tight, trim wording and rebuild. Never
  force-fit with `\enlargethispage`.
- **Job title**: use the contract title from profile.json (`cv_job_title`). If cv-facts.md records an
  honest alternative, **flag the choice** to the user each time rather than deciding silently.

## STEP 3 — Report
1. What changed and why, tied to specific lines in the advert.
2. **Every gap found.** Don't hide them; they come up at interview.

## HARD RULES
- Never fabricate skills, tools, employers, dates or metrics.
- **Never overstate seniority.** No "led a team" unless cv-facts.md says so.
- **Never put on the CV:** visa status, sponsorship, nationality, age, photo, marital status.
- **Never state a location they don't live in.** Use the home location, or "(open to relocating to
  <city>)" when cv-facts.md allows relocation.
- Respect every item in NEVER CLAIM and "Adjacent, not equal".
- If asked to add something untrue, push back rather than comply.

## FOLLOW-UPS (same honesty rules)
- **Cover letter**: one page, ~350 words, mirrors the advert's distinctive phrases. Name gaps only when
  the advert invites candidates who don't meet everything.
- **Recruiter email**: 4 short paragraphs, CV attached, state right to work from profile.json.
- **LinkedIn note**: verify it's under 200 characters.
- **Application answers**: check character minimums and maximums; verify counts.
- **Contract roles**: always ask day rate, IR35 status, extension scope, start date.
