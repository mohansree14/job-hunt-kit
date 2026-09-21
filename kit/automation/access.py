"""Approval check. The kit only works for email addresses the owner has approved.

  python access.py login you@example.com          email a 6-digit sign-in code
  python access.py verify you@example.com 123456 ["Your Name"]
                                                  finish signing in (the session is saved on this computer)
  python access.py                                check approval
  python access.py logout

Approved emails live in the owner's Supabase table public.approved_emails; users can only ask
"am I approved?" through is_approved(). A signed-in user who isn't approved is added to the owner's
access_requests table through request_access(), for the owner to approve or reject. Every script calls check() before doing anything.
A successful check is cached for the rest of the day, so a removal takes effect by the next day.
"""
import json, sys, urllib.error, urllib.request
from datetime import date
from pathlib import Path

URL = "https://xechwqmhktjausoejchj.supabase.co"
KEY = "sb_publishable_HTwObFSFePYHnoz5BvGc0Q_7ehEowm9"  # publishable key: safe to ship, the database rules do the protecting
SESSION = Path.home() / ".jobkit_session.json"
HELP = "Job Hunt Kit only works for email addresses approved by its owner."


def call(path, body, token=None):
    req = urllib.request.Request(URL + path, data=json.dumps(body).encode(), method="POST", headers={
        "apikey": KEY, "Content-Type": "application/json", "Authorization": f"Bearer {token or KEY}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        text = r.read().decode()
        return json.loads(text) if text else None


def load():
    try:
        return json.loads(SESSION.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save(s):
    SESSION.write_text(json.dumps(s), encoding="utf-8")


def denied(why):
    s = load()
    s.pop("ok_on", None)
    if s:
        save(s)
    sys.exit(f"ACCESS DENIED: {why}\n{HELP}")


def login(email):
    call("/auth/v1/otp", {"email": email.strip().lower(), "create_user": True})
    print(f"CODE SENT to {email}. Check the inbox (and spam), then run: python access.py verify {email} <code>")


def verify(email, code, name=""):
    try:
        r = call("/auth/v1/verify", {"type": "email", "email": email.strip().lower(), "token": code.strip()})
    except urllib.error.HTTPError:
        sys.exit("That code is wrong or expired. Run `python access.py login <email>` for a new one.")
    save({"email": email.strip().lower(), "name": name.strip(), "refresh_token": r["refresh_token"]})
    check()
    print(f"SIGNED IN as {email} - access OK")


def check():
    s = load()
    if s.get("ok_on") == date.today().isoformat():
        return
    if not s.get("refresh_token"):
        denied("NOT SIGNED IN. Sign in with: python access.py login <your email>")
    try:
        t = call("/auth/v1/token?grant_type=refresh_token", {"refresh_token": s["refresh_token"]})
        s["refresh_token"] = t["refresh_token"]  # refresh tokens rotate: keep the new one
        save(s)
        ok = call("/rest/v1/rpc/is_approved", {}, t["access_token"])
        status = None if ok is True else call("/rest/v1/rpc/request_access", {"p_name": s.get("name") or None}, t["access_token"])
    except urllib.error.HTTPError as e:
        if e.code in (400, 401, 403):
            SESSION.unlink(missing_ok=True)
            denied("NOT SIGNED IN (session expired). Sign in with: python access.py login <your email>")
        denied(f"the approval server returned an error ({e.code}). Try again later or tell the owner.")
    except (urllib.error.URLError, TimeoutError):
        denied("could not reach the approval server (check your internet connection, or tell the owner).")
    if status == "rejected":
        denied(f"the owner has declined access for {s['email']}.")
    if ok is not True and status != "approved":
        denied(f"REQUEST SENT. {s['email']} is waiting for the owner's approval. "
               "Try again once they've approved it (nothing else to do meanwhile).")
    s["ok_on"] = date.today().isoformat()
    save(s)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["login"] and len(args) == 2:
        login(args[1])
    elif args[:1] == ["verify"] and len(args) in (3, 4):
        verify(*args[1:])
    elif args == ["logout"]:
        SESSION.unlink(missing_ok=True)
        print("signed out")
    elif not args:
        check()
        print("access OK for", load().get("email"))
    else:
        sys.exit(__doc__)
