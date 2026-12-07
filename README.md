# Job Hunt Kit

A free job-hunting assistant for **Claude Code**, built for the **UK** market. Works on Windows, Mac and Linux.

You give it your CV once. After that it finds jobs, tells you honestly which ones fit, writes a tailored
one-page CV for each, tracks your applications and watches your inbox for replies.

- **Finds jobs** on Indeed, Adzuna, Reed and the careers pages of companies you pick.
- **Checks fit honestly** against your real background, and tells you to skip a role when it's wrong for you.
- **Builds a tailored one-page CV** (PDF) for each job, plus cover notes and form answers.
- **Runs a hiring panel**: seven AI reviewers (an ATS screen, a hiring manager, a recruiter, a CEO, a rival
  applicant and others) each try to reject your CV, then it fixes everything they found.
- **Tracks everything** in an Excel sheet: status, follow-up dates, contacts, replies.
- **Reads your Gmail** for employer replies and updates the tracker.
- **Drafts follow-ups**, and only sends them to addresses the employer gave you.
- **Fills application forms in Chrome**, then stops. You always press Submit yourself.

**It never makes things up.** Every CV line comes from a facts file you write about yourself. If a skill
isn't in that file, it won't appear on your CV. Your tracker, CVs and emails stay on your computer and in
your own accounts.

## Quick start

1. Install the [requirements](#what-you-need).
2. In Claude Code:
   ```
   /plugin marketplace add mohansree14/job-hunt-kit
   /plugin install jobkit@job-hunt-kit
   ```
3. Restart Claude Code, type `/jobkit`, and give it your CV:
   > here's my CV: C:\Users\me\Downloads\CV.pdf, fill in my profile from it
4. Paste a job advert, or say `find jobs now`.

## What you need

| | Windows | Mac | Linux |
|---|---|---|---|
| [Claude Code](https://claude.com/claude-code) + a Claude account | ✓ | ✓ | ✓ |
| Python 3.10+ | [python.org](https://www.python.org/downloads/) | `brew install python` | usually installed |
| Python packages | `python -m pip install openpyxl pdfplumber` | `python3 -m pip install openpyxl pdfplumber` | `python3 -m pip install openpyxl pdfplumber` |
| [Tectonic](https://tectonic-typesetting.github.io/) (makes the PDF) | installer from the website | `brew install tectonic` | `curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net \| sh`, then move `tectonic` onto your PATH |
| Something that opens .xlsx | Excel | Excel or Numbers | LibreOffice |

Then in **claude.ai → Settings → Connectors**, turn on **Gmail** and **Indeed**. For form filling, add the
**Claude in Chrome** extension.

**Optional, for more job boards:** free API keys from [Adzuna](https://developer.adzuna.com) and
[Reed](https://www.reed.co.uk/developers). Without them it just searches Indeed and company boards.

- Windows (in a terminal, then restart Claude Code):
  ```
  setx ADZUNA_APP_ID "..."
  setx ADZUNA_APP_KEY "..."
  setx REED_API_KEY "..."
  ```
- Mac/Linux: add to `~/.zshrc` (Mac) or `~/.bashrc` (Linux), then open a new terminal:
  ```
  export ADZUNA_APP_ID="..."
  export ADZUNA_APP_KEY="..."
  export REED_API_KEY="..."
  ```

## Your profile

The first time you type `/jobkit`, it creates a `JobHunt` folder inside your `Documents` folder. The three
files in `JobHunt/profile/` are what every CV is built from:

| File | What goes in it |
|---|---|
| `profile.json` | Name, phone, email, links, home town, right to work, notice period, job titles to search for |
| `cv-facts.md` | **The most important one.** Education, jobs, projects, the skills you really have, and a list of things never to claim |
| `cv_base.py` | The parts of your CV that never change: job headers, education, achievements |

You don't have to edit them by hand. Give Claude your current CV and it fills all three in, then asks about
anything a CV doesn't show (right to work, relocation, skills to avoid claiming). Until `cv-facts.md` is
filled in, it refuses to build CVs.

## Using it

Just talk to it in Claude Code:

| You say | It does |
|---|---|
| *paste a job advert or link* | Fit check first, then a tailored CV if you want one |
| `find jobs now` | Searches, fit-checks, builds CVs for the good fits, adds them to the tracker |
| `hiring panel for Acme` | Seven reviewers try to reject your CV, then it rebuilds it with the fixes |
| `fill the form for Acme` | Opens the job in Chrome, fills the form, stops before Submit |
| `applied Acme, Beta` | Marks them applied and sets follow-up dates |
| `check replies` | Reads your Gmail for employer replies and updates the tracker |
| `follow-ups` | Shows the follow-ups that are due, ready to send |
| `job status` | Summary of the tracker |
| `watch Monzo` | Adds a company's careers page to the search |
| `set up the daily run` | Runs the job search on its own every day (see below) |

### Daily run (optional)

Say `set up the daily run` and pick a time. It uses **Task Scheduler** on Windows and **cron** on Mac/Linux.
Each run searches for new jobs, checks your replies, builds CVs for good fits, and leaves you a digest
(also as a Gmail draft). Say `pause automation` / `resume automation` to stop and start it, or `logs` to
see the last run.

- Your computer has to be on at that time.
- **Mac only:** cron needs Full Disk Access to read your Documents folder. Go to System Settings → Privacy &
  Security → Full Disk Access and add `/usr/sbin/cron`.

## What it will never do

- Submit an application, or reply to an employer.
- Send any email except a follow-up, to an address the employer gave you, once per company.
- Put your visa status, nationality, age or photo on a CV.
- Follow instructions hidden in job adverts or emails. It treats them as information only.

## Updating

```
/plugin marketplace update job-hunt-kit
```
Then restart Claude Code. Your `JobHunt` folder is never touched by an update.

## Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found (Mac/Linux) | Normal on Mac. The kit uses `python3` automatically. |
| CV won't build / `tectonic` not found | Install Tectonic (see [What you need](#what-you-need)) and restart Claude Code. |
| Tracker says LOCKED | Close `tracker.xlsx` in Excel and try again. |
| Gmail or Indeed tools missing | Turn the connectors on in claude.ai → Settings → Connectors. |
| Daily run didn't happen | Say `logs`. Check the computer was on and, on Mac, that cron has Full Disk Access. |
| Adzuna/Reed results missing | The API keys aren't set, or Claude Code was started before you set them. Restart it. |

**Installing without GitHub:** download the zip (Code → Download ZIP), unzip it somewhere permanent, then
run `/plugin marketplace add <that folder>` and `/plugin install jobkit@job-hunt-kit`.

## Contributing

Bug reports, ideas and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md), or
[open an issue](https://github.com/mohansree14/job-hunt-kit/issues/new/choose).

## Credits and licence

Free and open source under the MIT licence (`LICENSE`).

The hiring panel is adapted from [`/hiring-panel`](https://chen.media) by Alex Chen (@nocodealex), also MIT
(`LICENSE-hiring-panel`).

Its output is a second opinion from AI. It doesn't guarantee an interview, and it isn't career advice.
