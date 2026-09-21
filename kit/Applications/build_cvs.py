"""Build tailored CVs: Applications/<slug>/role.py -> <Name>_CV_<slug>.pdf. Run: python build_cvs.py [slug ...]

role.py defines ROLE = dict(location, summary, skills=[(heading, text)], projects=[...],
optional experience={job_key: [bullets]}, headers={job_key: header}). Fixed CV parts live in profile/cv_base.py.
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
PROFILE_DIR = HERE.parent / "profile"
sys.path.insert(0, str(PROFILE_DIR))  # role.py files can `from cv_base import ...`
import cv_base

PROFILE = json.loads((PROFILE_DIR / "profile.json").read_text(encoding="utf-8"))
PREFIX = PROFILE["name"].replace(" ", "_") + "_CV_"

PREAMBLE = r"""\documentclass[10.5pt, a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[left=0.45in, right=0.45in, top=0.28in, bottom=0.25in]{geometry}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{titlesec}
\usepackage{xcolor}
\usepackage{helvet}
\renewcommand{\familydefault}{\sfdefault}

\hypersetup{colorlinks=false, hidelinks}
\pagestyle{empty}
\raggedright
\titleformat{\section}{\small\bfseries\uppercase}{}{0em}{}[\titlerule]
\titlespacing{\section}{0pt}{3pt}{2pt}
\setlist[itemize]{noitemsep, topsep=0pt, leftmargin=1.2em, partopsep=0pt, parsep=0pt}

\begin{document}
"""


def tex_escape(s):
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$")):
        s = s.replace(a, b)
    return s


def header(location):
    p = PROFILE
    links = "  |\n ".join(rf"\href{{{l['url']}}}{{{tex_escape(l['label'])}}}" for l in p["links"])
    return rf"""
\begin{{center}}
    {{\LARGE \textbf{{{tex_escape(p['name'])}}}}} \\
    \vspace{{1pt}}
    \small Mobile: {tex_escape(p['phone'])} | Email: {tex_escape(p['cv_email'])} | {location}  \\
   {links}
\end{{center}}
"""


def items(bullets):
    return "\\begin{itemize}\n" + "".join(f"    \\item {b}\n" for b in bullets) + "\\end{itemize}\n"


def build(c):
    exp = []
    for job in cv_base.JOBS:
        bullets = c.get("experience", {}).get(job["key"], job["bullets"])
        if job.get("optional") and job["key"] not in c.get("experience", {}):
            continue
        exp += [c.get("headers", {}).get(job["key"], job["header"]), items(bullets), ""]
    return (PREAMBLE + header(c.get("location", PROFILE["cv_location_default"]))
            + "\n\\section{Summary}\n" + c["summary"] + "\n"
            + "\n\\section{Technical Expertise}\n" + items([f"\\textbf{{{k}:}} {v}" for k, v in c["skills"]])
            + "\n\\section{Professional Experience}\n" + "\n".join(exp)
            + "".join(cv_base.AFTER_EXPERIENCE) + cv_base.EDUCATION
            + "\n\\section{Project Highlights}\n" + "\n\n".join(c["projects"]) + "\n"
            + cv_base.TAIL + "\n\\end{document}\n")


def compile_and_check(slug, tex):
    import pdfplumber
    out = HERE / slug
    out.mkdir(exist_ok=True)
    name = PREFIX + slug
    (out / f"{name}.tex").write_text(tex, encoding="utf-8")
    r = subprocess.run(["tectonic", "--chatter", "minimal", f"{name}.tex"], cwd=out, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:])
        return False
    with pdfplumber.open(out / f"{name}.pdf") as pdf:
        p = pdf.pages[0]
        margin = p.height - max(w["bottom"] for w in p.extract_words())
        ok = len(pdf.pages) == 1 and margin >= 25
        print(f"{slug:14} pages={len(pdf.pages)} margin={margin:5.1f}pt {'SAFE' if ok else 'TOO TIGHT - trim'}")
    return ok


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent / "automation"))
    import access
    access.check()
    import runpy
    roles = {f.parent.name: runpy.run_path(str(f))["ROLE"] for f in HERE.glob("*/role.py")}
    wanted = sys.argv[1:] or list(roles)
    missing = [s for s in wanted if s not in roles]
    if missing:
        sys.exit(f"no Applications/<slug>/role.py for: {missing}")
    results = [compile_and_check(s, build(roles[s])) for s in wanted]
    sys.exit(0 if all(results) else 1)
