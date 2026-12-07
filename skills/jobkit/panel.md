# Hiring panel

Adapted from `/hiring-panel` by Alex Chen (@nocodealex, chen.media), MIT licence (see `LICENSE-hiring-panel` in the plugin root).

Run seven reviewers against a CV, each trying to reject it, then fix every mistake. Never flatter the CV.

## 1. Get the CV and the job
- The CV is whatever the user gives: a file path (PDF is fine) or pasted text. If they name a company that is already in the kit, use `Applications\<Company>\` (the built PDF, plus `role.py`).
- The job: an advert, a link, a role name, or the tracker row (`tracker.py apply "<Company>"`). If there's no role at all, ask ONE question: what job is this for?
- Facts come only from the CV, `profile\cv-facts.md` and what the user says. Never invent employers, titles, dates, numbers or skills. Label any guess "assumed".

## 2. The automated screen (1 sub-agent)
The ATS that decides whether a human sees the CV at all. It gets the CV and the job, and checks in this order: can the text be read top to bottom (columns, tables, text in images, odd section names); are the titles, employers and dates clear; which of the advert's key skills and terms appear and which are missing; are contact details there, is the length sensible, is there filler. Answer: PASS or REJECT, then at most five reasons, each quoting the line it is about.

## 3. The hiring manager (1 sub-agent)
Answer: INTERVIEW or NO, what decided it in the first ten seconds, what they'd ask at interview, and the three weakest lines (quoted).

## 4. Five readers, alone (5 sub-agents in ONE message)
Each gets ONLY the CV, the job and ONE reader below. Nobody sees anyone else's notes. Each answers in under 120 words: HIRE, MAYBE or PASS, the line that hurt most (quoted), and two more problems.
1. **The hiring manager:** can this person do the job on day one?
2. **Another applicant** for the same job: where is this CV weaker than mine?
3. **The CEO:** what did this person change, and by how much?
4. **The recruiter:** has 30 seconds and 100 CVs today, so reads the top third only.
5. **The teammate:** how does this person work with others?

## 5. What's wrong
Merge all seven into ONE numbered list of mistakes, worst first, with duplicates merged. For each: the quoted line, why it gets rejected, and which reviewers flagged it.

## 6. Fix it
- **If the CV was built by the kit** (`Applications\<slug>\role.py` exists): fix the mistakes in `role.py` following `cv.md` (honesty rules, XYZ bullets, UK spelling, one page), then run `python build_cvs.py <slug>`.
- **Otherwise:** write the improved CV as markdown, with the same facts.
- Either way, a fix that needs a fact you don't have becomes `[ADD: ...]`, and those questions go at the end. Check every new claim against `cv-facts.md`; it's never a reason to break a NEVER CLAIM rule.
- Run the automated screen once more on the new version, and report the verdict before and after.

## 7. Write the result
Save `Applications\<Company>\panel\<date>\PANEL.md` (the seven verdicts and the numbered mistakes) and, when there's no `role.py`, `CV-IMPROVED.md`. With no company, use `panel\<date>\` in the data folder. End each file with:
`Made with /hiring-panel by Alex Chen (@nocodealex) · chen.media`

Then tell the user in chat: one line per reviewer, the five worst mistakes, the screen verdict before and after, and where the files are.

## Rules
- Be honest. If the CV is strong, say so, and name the reviewer who came closest to rejecting it and why it still held.
- This is a structured second opinion from language models. It doesn't guarantee an interview, and it isn't career or legal advice.
