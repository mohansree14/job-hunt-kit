"""Setup and update: python setup.py [data folder]

Run by the jobkit skill at the start of each session. It:
  1. checks the signed-in email is approved by the owner (automation/access.py),
  2. copies the latest scripts from the plugin into the user's data folder (their own files are never
     overwritten), and remembers the folder in ~/.jobkit.json,
  3. creates an empty tracker and reports anything still to set up.
The data folder defaults to ~/Documents/JobHunt. Safe to re-run.
"""
import importlib.util, json, shutil, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
CONFIG = Path.home() / ".jobkit.json"
CODE = ["automation/access.py", "automation/tracker.py", "automation/job_boards.py",
        "automation/daily_job_hunt.md", "automation/fill_and_stop.md", "automation/run_daily.ps1",
        "Applications/build_cvs.py"]
USER_FILES = ["profile/profile.json", "profile/cv-facts.md", "profile/cv_base.py",
              "automation/companies.json", "Applications/Example/role.py"]

sys.path.insert(0, str(KIT / "automation"))
import access
access.check()

if len(sys.argv) > 1:
    data = Path(sys.argv[1]).expanduser().resolve()
elif CONFIG.exists():
    data = Path(json.loads(CONFIG.read_text(encoding="utf-8"))["data"])
else:
    data = Path.home() / "Documents" / "JobHunt"

for rel in CODE + USER_FILES:
    src, dst = KIT / rel, data / rel
    if rel in CODE or not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
CONFIG.write_text(json.dumps({"data": str(data)}), encoding="utf-8")
print("DATA FOLDER:", data)

problems = []
profile = json.loads((data / "profile" / "profile.json").read_text(encoding="utf-8"))
if profile["name"] == "Your Name" or "EDIT ME" in profile["right_to_work"]:
    problems.append(f"Fill in {data / 'profile' / 'profile.json'}")
if "<" in (data / "profile" / "cv-facts.md").read_text(encoding="utf-8"):
    problems.append(f"Fill in {data / 'profile' / 'cv-facts.md'} (your career facts) before building CVs")
missing = [m for m in ("openpyxl", "pdfplumber") if not importlib.util.find_spec(m)]
if missing:
    problems.append(f"Install Python packages: python -m pip install {' '.join(missing)}")
if not shutil.which("tectonic"):
    problems.append("Install Tectonic (builds the PDF CVs): https://tectonic-typesetting.github.io/")

if not missing:
    subprocess.run([sys.executable, str(data / "automation" / "tracker.py"), "init"], check=True)

print("TO DO:" if problems else "READY")
for p in problems:
    print(" -", p)
