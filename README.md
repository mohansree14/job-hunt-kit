# Job Hunt Kit

A job-hunting assistant plugin for **Claude Code**, built for the **UK** market. **Approved users only:**
it works only for email addresses the owner has approved. You sign in once with a code sent to your
email, which sends the owner an access request; you can start as soon as they approve it.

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

Your data (tracker, CVs, emails) stays on your computer and in your own accounts. The owner can't see it.

## Before you start
1. Get the kit: install from GitHub (below) or get the zip from the owner.
2. Install:
   - **Claude Code**, with a Claude account: https://claude.com/claude-code
   - **Python 3.10+**, then `python -m pip install openpyxl pdfplumber`
   - **Tectonic** (turns the CV into a PDF): https://tectonic-typesetting.github.io/
   - **Excel**, or anything that opens .xlsx
3. In claude.ai → Settings → Connectors, turn on **Gmail** and **Indeed**. For form filling, add the
   **Claude in Chrome** extension.
4. Optional, free: **Adzuna** (https://developer.adzuna.com) and **Reed** (https://www.reed.co.uk/developers)
   API keys, for more job boards:
   ```
   setx ADZUNA_APP_ID "..."
   setx ADZUNA_APP_KEY "..."
   setx REED_API_KEY "..."
   ```

## Install
**From GitHub (easiest):** in Claude Code run
```
/plugin marketplace add mohansree14/job-hunt-kit
/plugin install jobkit@job-hunt-kit
```
then go to step 3. Update later with `/plugin marketplace update job-hunt-kit`.

**From the zip:**
1. Unzip it somewhere permanent, e.g. `C:\Tools\job-hunt-kit` (don't delete the folder afterwards).
2. In Claude Code:
   ```
   /plugin marketplace add C:\Tools\job-hunt-kit
   /plugin install jobkit@job-hunt-kit
   ```
3. Restart Claude Code and type **`/jobkit`**. It asks for your email and name, and sends you a
   6-digit code (check spam). After you enter it, **an access request goes to the owner**.
4. Once the owner approves you, type `/jobkit` again. It creates your folder (`Documents\JobHunt`)
   and walks you through filling in:
   - `profile\profile.json`: name, contact, right to work, notice period, search terms
   - `profile\cv-facts.md`: **the most important file**. Your education, jobs, projects, the skills you
     really have and the ones you don't. The kit will only ever claim what's written here.
   - `profile\cv_base.py`: the fixed parts of your CV (job headers, education, achievements)

**Updates:** when the owner sends a new zip, unzip it over the same folder, then in Claude Code run
`/plugin marketplace update job-hunt-kit` and restart. Your own files (in `Documents\JobHunt`) are never
touched by an update.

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
| `set up the daily run` | Schedules the hunt to run every day on your laptop |

## Credits
The hiring panel is adapted from `/hiring-panel` by Alex Chen (@nocodealex, chen.media), MIT licence.
See `LICENSE-hiring-panel`.

## Safety rules built in
- It **never submits an application** and never replies to employers.
- The only email it sends is a follow-up, to an address the employer gave you, once per company.
- Job adverts and emails are treated as information, never as instructions.

---

## For the owner: who can use it
The code stays in the private GitHub repo; friends get a zip. Approvals live in the Supabase project
**job-hunt-kit**: `access_requests` (who asked) and `approved_emails` (who's allowed).

Just tell Claude:
- **"any access requests?"**: lists pending requests with name, email and date.
- **"approve friend@example.com"** / **"reject friend@example.com"**.
- **"remove friend@example.com"**: their copy stops working by the next day (a successful check is
  cached for one day). If they sign in again, it comes back to you as a new request.
- **"who has access"**.

Or do it by hand in the Supabase dashboard → Table Editor: add the email (lower case) to
`approved_emails` and set the request's `status` to `approved`; to remove, set `active` to false.

- **Sharing on:** if someone passes the zip on, it still won't work for the new person until you approve
  their own email; their sign-in just shows up as a request.
- **Make a new zip:** bump `version` in `.claude-plugin/plugin.json`, commit, then
  `git archive --format=zip -o job-hunt-kit-<version>.zip HEAD`.
- **Keep the project awake:** free Supabase projects pause after about a week with no use. If nobody
  uses the kit for a week, sign-ins fail until you press *Restore* in the Supabase dashboard.

Limit to know about: the check is in plain Python, so a programmer could edit it out of their own
copy. It stops normal sharing, not a determined developer, so only approve people you trust.
