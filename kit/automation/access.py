"""Approval check. Only GitHub accounts the owner has added to the private repo may use the kit.

The owner approves someone by adding their GitHub account as a collaborator (Read) on REPO, and
revokes by removing them. Every script calls check() before doing anything; a success is cached for
the rest of the day, so a removal takes effect by the next day at the latest.
"""
import json, subprocess, sys
from datetime import date
from pathlib import Path

REPO = "mohansree14/job-hunt-kit"
CACHE = Path.home() / ".jobkit_access.json"


def denied(why):
    CACHE.unlink(missing_ok=True)
    sys.exit(f"ACCESS DENIED: {why}\nJob Hunt Kit only works for GitHub accounts approved by its owner "
             f"(github.com/{REPO.split('/')[0]}). Ask them to add you, then run `gh auth login`.")


def check():
    today = date.today().isoformat()
    try:
        if json.loads(CACHE.read_text(encoding="utf-8")).get("ok_on") == today:
            return
    except (OSError, ValueError):
        pass
    try:
        r = subprocess.run(["gh", "api", f"repos/{REPO}", "--jq", ".full_name"],
                           capture_output=True, text=True, timeout=30)
    except FileNotFoundError:
        denied("the GitHub CLI (gh) is not installed.")
    except subprocess.TimeoutExpired:
        denied("could not reach GitHub to confirm approval (check your internet connection).")
    if r.returncode != 0 or r.stdout.strip().lower() != REPO:
        denied("this GitHub account is not approved, or gh is not logged in.")
    CACHE.write_text(json.dumps({"ok_on": today}), encoding="utf-8")


if __name__ == "__main__":
    check()
    print("access OK")
