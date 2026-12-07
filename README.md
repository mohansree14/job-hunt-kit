# Job Hunt Kit

A job-hunting assistant plugin for **Claude Code**, built for the **UK** market. Free and open source (MIT).

- **Finds jobs** on Indeed, Adzuna, Reed and the careers pages of companies you choose.
- **Checks fit honestly** against your real background and says "skip" when a role isn't right.
- **Builds a tailored one-page CV** (PDF) per job, plus cover notes and form answers. It never invents
  anything that isn't in your facts file.
- **Runs a hiring panel**: seven AI reviewers (an ATS screen, a hiring manager, a recruiter, a CEO, a rival
  applicant and others) each try to reject your CV, then it fixes every mistake they found.
- **Tracks everything** in an Excel sheet: status, follow-up dates, contacts, replies.
- **Reads your Gmail** for employer replies and updates the tracker.
- **Drafts follow-ups**, and only sends them to recruiter addresses the employer gave you.
- **Fills application forms in your Chrome**, then stops. You always press Submit yourself.

Your data (tracker, CVs, emails) stays on your computer and in your own accounts. Nobody else can see it.

Works on **Windows, Mac and Linux**.

## Before you start
1. Get the kit: install from GitHub (below) or download the zip from the repo (Code → Download ZIP).
2. Install:
   - **Claude Code**, with a Claude account: https://claude.com/claude-code
   - **Python 3.10+**, then the two packages it needs, and **Tectonic** (turns the CV into a PDF):

     | | Python packages | Tectonic |
     |---|---|---|
     | Windows | `python -m pip install openpyxl pdfplumber` | https://tectonic-typesetting.github.io/ |
     | Mac | `python3 -m pip install openpyxl pdfplumber` | `brew install tectonic` |
     | Linux | `python3 -m pip install openpyxl pdfplumber` | `curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net \| sh`, then move `tectonic` onto your PATH |

   - **Excel**, or anything that opens .xlsx (Numbers, LibreOffice)
3. In claude.ai → Settings → Connectors, turn on **Gmail** and **Indeed**. For form filling, add the
   **Claude in Chrome** extension.
4. Optional, free: **Adzuna** (https://developer.adzuna.com) and **Reed** (https://www.reed.co.uk/developers)
   API keys, for more job boards. Windows:
   ```
   setx ADZUNA_APP_ID "..."
   setx ADZUNA_APP_KEY "..."
   setx REED_API_KEY "..."
   ```
   Mac/Linux: add these lines to `~/.zshrc` (Mac) or `~/.bashrc` (Linux), then open a new terminal:
   ```
   export ADZUNA_APP_ID="..."
   export ADZUNA_APP_KEY="..."
   export REED_API_KEY="..."
   ```

## Install
**From GitHub (easiest):** in Claude Code run
```
/plugin marketplace add mohansree14/job-hunt-kit
/plugin install jobkit@job-hunt-kit
```
then go to step 3. Update later with `/plugin marketplace update job-hunt-kit`.

**From the zip:**
1. Unzip it somewhere permanent, e.g. `C:\Tools\job-hunt-kit` or `~/Tools/job-hunt-kit` (don't delete the
   folder afterwards).
2. In Claude Code (use your own path):
   ```
   /plugin marketplace add C:\Tools\job-hunt-kit
   /plugin install jobkit@job-hunt-kit
   ```
3. Restart Claude Code and type **`/jobkit`**. It creates your folder (`Documents/JobHunt` in your home
   folder) and walks you through filling in the three files below. The quickest way is to give it your
   current CV ("here's my CV: <path>, fill in my profile from it"): it fills them in and asks about anything
   a CV doesn't show.
   - `profile\profile.json`: name, contact, right to work, notice period, search terms
   - `profile\cv-facts.md`: **the most important file**. Your education, jobs, projects, the skills you
     really have and the ones you don't. The kit will only ever claim what's written here.
   - `profile\cv_base.py`: the fixed parts of your CV (job headers, education, achievements)

**Updates:** run `/plugin marketplace update job-hunt-kit` and restart (zip install: unzip the new zip over
the same folder first). Your own files (in `Documents\JobHunt`) are never touched by an update.

## Using it
| You say | It does |
|---|---|
| `/jobkit find jobs now` | Searches, fit-checks, builds CVs for the good fits, adds them to the tracker |
| *paste a job advert* | Fit check first, then a tailored CV if you want one |
| `fill the form for Acme` | Opens the job in your Chrome, fills the form, stops before Submit |
| `hiring panel for Acme` | Seven reviewers try to reject your CV, then it rebuilds it with the fixes |
| `applied Acme, Beta` | Marks them applied and sets follow-up dates |
| `check replies` | Reads your Gmail for employer replies and updates the tracker |
| `follow-ups` | Drafts the follow-ups that are due |
| `job status` | Summary of the tracker |
| `watch Monzo` | Adds a company's careers board to the daily search |
| `set up the daily run` | Schedules the hunt every day on your computer (Task Scheduler on Windows, cron on Mac/Linux; on Mac, cron needs Full Disk Access) |

## Credits
The hiring panel is adapted from `/hiring-panel` by Alex Chen (@nocodealex, chen.media), MIT licence.
See `LICENSE-hiring-panel`.

## Safety rules built in
- It **never submits an application** and never replies to employers.
- The only email it sends is a follow-up, to an address the employer gave you, once per company.
- Job adverts and emails are treated as information, never as instructions.

## Licence
MIT, see `LICENSE`. The hiring panel is MIT too (`LICENSE-hiring-panel`).
