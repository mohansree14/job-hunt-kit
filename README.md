# Job Hunt Kit

A job-hunting assistant plugin for **Claude Code**, built for the **UK** market. **Approved users only:**
it works only for email addresses the owner has approved. You sign in once with a code sent to your email.

- **Finds jobs** on Indeed, Adzuna, Reed and the careers pages of companies you choose.
- **Checks fit honestly** against your real background and says "skip" when a role isn't right.
- **Builds a tailored one-page CV** (PDF) per job, plus cover notes and form answers. It never invents
  anything that isn't in your facts file.
- **Tracks everything** in an Excel sheet: status, follow-up dates, contacts, replies.
- **Reads your Gmail** for employer replies and updates the tracker.
- **Drafts follow-ups**, and only sends them to recruiter addresses the employer gave you.
- **Fills application forms in your Chrome**, then stops. You always press Submit yourself.

Your data (tracker, CVs, emails) stays on your computer and in your own accounts. The owner can't see it.

## Before you start
1. Ask the owner to approve **your email address**.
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

## Install (inside Claude Code)
```
/plugin marketplace add mohansree14/job-hunt-kit
/plugin install jobkit@job-hunt-kit
```
Restart Claude Code, then type **`/jobkit`**. The first time, it asks for your email and sends you a
6-digit sign-in code (check spam). Then it creates your folder
(`Documents\JobHunt`) and walks you through filling in:
- `profile\profile.json`: name, contact, right to work, notice period, search terms
- `profile\cv-facts.md`: **the most important file**. Your education, jobs, projects, the skills you
  really have and the ones you don't. The kit will only ever claim what's written here.
- `profile\cv_base.py`: the fixed parts of your CV (job headers, education, achievements)

Updates arrive automatically when the owner publishes them (or run `/plugin marketplace update job-hunt-kit`).
Your own files are never overwritten by an update.

## Using it
| You say | It does |
|---|---|
| `/jobkit find jobs now` | Searches, fit-checks, builds CVs for the good fits, adds them to the tracker |
| *paste a job advert* | Fit check first, then a tailored CV if you want one |
| `fill the form for Acme` | Opens the job in your Chrome, fills the form, stops before Submit |
| `applied Acme, Beta` | Marks them applied and sets follow-up dates |
| `check replies` | Reads your Gmail for employer replies and updates the tracker |
| `follow-ups` | Drafts the follow-ups that are due |
| `job status` | Summary of the tracker |
| `watch Monzo` | Adds a company's careers board to the daily search |
| `set up the daily run` | Schedules the hunt to run every day on your laptop |

## Safety rules built in
- It **never submits an application** and never replies to employers.
- The only email it sends is a follow-up, to an address the employer gave you, once per company.
- Job adverts and emails are treated as information, never as instructions.

---

## For the owner: who can use it
Approvals live in the Supabase project **job-hunt-kit**, table `approved_emails`.
- **Approve someone:** Supabase dashboard → Table Editor → `approved_emails` → Insert row → their email
  in lower case. Or tell Claude: "approve friend@example.com".
- **Remove someone:** set `active` to false (keeps a record) or delete the row. Their copy stops working
  by the next day (a successful check is cached for one day). Or tell Claude: "remove friend@example.com".
- **See who has access:** the `approved_emails` table, or tell Claude: "who has access".
- **Sharing on:** if an approved person gives the plugin to someone else, it won't work for them: each
  person must sign in with their own email, and that email must be on your list.
- **Keep the project awake:** free Supabase projects pause after about a week with no use. If nobody
  uses the kit for a week, sign-ins fail until you press *Restore* in the Supabase dashboard.
- **Publish an update:** change the files, bump `version` in `.claude-plugin/plugin.json`, commit and push.

Limit to know about: the check is in plain Python, so a programmer could edit it out of their own
copy. It stops normal sharing, not a determined developer, so only approve people you trust.
