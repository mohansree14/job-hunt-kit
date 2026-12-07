# Contributing

Thanks for helping. Bug reports, ideas and pull requests are all welcome.

## Report a bug or suggest an idea
Open an [issue](https://github.com/mohansree14/job-hunt-kit/issues/new/choose) and pick a form.
For a bug, say which system you're on (Windows, Mac or Linux), the kit version (in
`.claude-plugin/plugin.json`), what you said to Claude and what happened.

**Never paste your CV, `cv-facts.md`, `profile.json`, tracker or emails into an issue.** Issues are public.

## Send a change
1. Fork the repo and create a branch.
2. Make your change. Keep it small and focused on one thing.
3. Test it in Claude Code: `/plugin marketplace add <your fork's folder>`, then
   `/plugin install jobkit@job-hunt-kit`, restart, and try it with `/jobkit`.
   Run `claude plugin validate .` too.
4. Open a pull request saying what it changes and how you tested it.

## Where things live
| Path | What |
|---|---|
| `skills/jobkit/SKILL.md` | The main skill: tracker, search, replies, follow-ups, form filling |
| `skills/jobkit/cv.md` | Fit checks, CVs, cover letters, form answers |
| `skills/jobkit/panel.md` | The hiring panel |
| `kit/` | Python scripts and templates copied into each user's `Documents/JobHunt` folder |
| `kit/automation/daily_job_hunt.md` | Instructions for the unattended daily run |

## Ground rules
- **Honesty rules stay.** Changes must not let the kit invent skills, employers, dates or numbers, overstate
  seniority, or put visa status, nationality, age or photos on a CV.
- **Safety rules stay.** It never submits applications, never replies to employers, and only sends
  follow-ups to addresses from the tracker.
- **No personal data in commits.** Templates use placeholders like `<...>` and `Your Name`.
- No new Python dependencies unless there's no other way. It's `openpyxl` and `pdfplumber` today.
- It must keep working on Windows, Mac and Linux.

By contributing, you agree your work is released under the [MIT licence](LICENSE).
