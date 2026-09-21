"""Job tracker helper for tracker.xlsx (in the kit folder).

  python tracker.py init                      create an empty tracker.xlsx (setup.py does this)
  python tracker.py seen                     list company | role | link already tracked
  python tracker.py add rows.json             append rows (list of {header: value}), skipping duplicates
  python tracker.py status "Company" Applied  set Status (+ Date Applied / Follow-up By when Applied)
  python tracker.py update "Company" f.json   set any columns from a {header: value} object
  python tracker.py applied                   JSON of Applied/Interview/Assessment rows, for reply tracking
  python tracker.py due                       JSON of follow-ups allowed to be sent today (the only ones the run may email)
  python tracker.py apply "Company" [role]    everything needed to fill that job's application form (see fill_and_stop.md)
  python tracker.py selftest                  check the CV-filename -> application-folder logic

If Excel has the file open, new rows go to pending_rows.json and are merged on the next call.
"""
import json, sys
from copy import copy
from datetime import date, timedelta
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "tracker.xlsx"
PENDING = Path(__file__).resolve().parent / "pending_rows.json"
PROFILE = json.loads((ROOT / "profile" / "profile.json").read_text(encoding="utf-8"))
CV_PREFIX = PROFILE["name"].replace(" ", "_") + "_CV_"  # must match Applications/build_cvs.py
FOLLOW_UP_DAYS = int(PROFILE.get("follow_up_days", 7))
STATUSES = "Review & apply,CV ready,Applied,Assessment,Interview,Offer,Rejected,Withdrawn,Skipped,Expired"
COLUMNS = {  # header: width
    "Date Added": 11, "Company": 24, "Role": 34, "Location": 20, "Work Mode": 16, "Salary": 12, "Posted On": 11,
    "Source": 8, "Job Link": 32, "Fit Verdict": 22, "Key Gaps": 36, "CV Job Title Used": 20, "CV File": 38,
    "Cover Note": 30, "Status": 16, "Date Applied": 12, "Follow-up By": 13, "Notes": 60, "Contact Name": 22,
    "Contact Role": 34, "Contact Route": 50, "Contact Confidence": 30, "Follow-up Sent": 14,
    "Follow-up Date Sent": 16, "Follow-up Email": 28, "Response Status": 28, "Last Reply Date": 28,
    "Last Reply Summary": 28, "Email Thread ID": 28,
}
EXTRA_COLUMNS = ["Follow-up Email", "Response Status", "Last Reply Date", "Last Reply Summary", "Email Thread ID"]
# A reply of any of these kinds means a human is already engaged: never send a chaser.
ENGAGED = {"Assessment", "Interview", "Offer", "Rejected", "Recruiter question"}


def init():
    if XLSX.exists():
        print("tracker already exists:", XLSX)
        return
    wb = Workbook()
    ws = wb.active
    ws.title = "Applications"
    for col, (name, width) in enumerate(COLUMNS.items(), 1):
        c = ws.cell(1, col, name)
        c.font, c.fill = Font(bold=True, color="FFFFFFFF"), PatternFill("solid", fgColor="FF305496")
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[c.column_letter].width = width
    ws.freeze_panes = "C2"
    fix_status_dropdown(ws, {"Status": list(COLUMNS).index("Status") + 1})
    wb.save(XLSX)
    print("created", XLSX)


def load():
    wb = load_workbook(XLSX)
    ws = wb["Applications"]
    head = {ws.cell(1, c).value: c for c in range(1, ws.max_column + 1)}
    for name in EXTRA_COLUMNS:
        if name not in head:
            col = ws.max_column + 1
            src = ws.cell(1, 1)
            c = ws.cell(1, col, name)
            c.font, c.fill, c.alignment = copy(src.font), copy(src.fill), copy(src.alignment)
            ws.column_dimensions[c.column_letter].width = 28
            head[name] = col
    return wb, ws, head


def rows(ws, head):
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, head["Company"]).value:
            yield r, {h: ws.cell(r, c).value for h, c in head.items()}


def keys(company, role, link):
    # Indeed short links differ per search for the same job, so company+role is the real key.
    ks = {f"{(company or '').lower().strip()}|{(role or '').lower().strip()}"}
    if link:
        ks.add(link.strip())
    return ks


def existing(ws, head):
    seen = set()
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, head["Company"]).value:
            seen |= keys(ws.cell(r, head["Company"]).value, ws.cell(r, head["Role"]).value, ws.cell(r, head["Job Link"]).value)
    return seen


def fix_status_dropdown(ws, head):
    col = ws.cell(1, head["Status"]).column_letter
    ws.data_validations.dataValidation = [d for d in ws.data_validations.dataValidation if f"{col}2" not in str(d.sqref)]
    dv = DataValidation(type="list", formula1=f'"{STATUSES}"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}2:{col}1000")


def save(wb):
    try:
        wb.save(XLSX)
        return True
    except PermissionError:
        return False


def add(rows):
    pending = json.loads(PENDING.read_text(encoding="utf-8")) if PENDING.exists() else []
    rows = pending + rows
    wb, ws, head = load()
    seen = existing(ws, head)
    added = []
    for row in rows:
        k = keys(row.get("Company"), row.get("Role"), row.get("Job Link"))
        if k & seen:
            continue
        r = ws.max_row + 1
        for h, v in row.items():
            if h not in head:
                raise SystemExit(f"unknown column: {h!r}. Columns: {list(head)}")
            c = ws.cell(r, head[h], v)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if h == "Job Link" and v:
                c.hyperlink, c.style = v, "Hyperlink"
            if h in ("CV File", "Cover Note") and v and Path(v).exists():
                c.value, c.hyperlink, c.style = Path(v).name, str(Path(v)), "Hyperlink"
        seen |= k
        added.append(row.get("Company"))
    fix_status_dropdown(ws, head)
    ws.auto_filter.ref = ws.dimensions
    if save(wb):
        PENDING.unlink(missing_ok=True)
        print("added:", added or "nothing new")
    else:
        PENDING.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        print("TRACKER LOCKED (open in Excel) - rows kept in", PENDING)


def status(company, value):
    wb, ws, head = load()
    hits = [r for r in range(2, ws.max_row + 1)
            if company.lower() in str(ws.cell(r, head["Company"]).value or "").lower()]
    if not hits:
        raise SystemExit(f"no row matches {company!r}")
    for r in hits:
        ws.cell(r, head["Status"]).value = value
        if value == "Applied":
            ws.cell(r, head["Date Applied"]).value = ws.cell(r, head["Date Applied"]).value or date.today().isoformat()
            ws.cell(r, head["Follow-up By"]).value = ws.cell(r, head["Follow-up By"]).value or (date.today() + timedelta(days=FOLLOW_UP_DAYS)).isoformat()
    print("updated" if save(wb) else "TRACKER LOCKED - close Excel and retry", [ws.cell(r, head["Company"]).value for r in hits])


def update(company, values):
    wb, ws, head = load()
    hits = [r for r, row in rows(ws, head) if company.lower() in str(row["Company"]).lower()]
    if len(hits) != 1:
        raise SystemExit(f"{company!r} matches {len(hits)} rows - use a more specific name")
    for h, v in values.items():
        if h not in head:
            raise SystemExit(f"unknown column: {h!r}")
        ws.cell(hits[0], head[h]).value = v
    print("updated" if save(wb) else "TRACKER LOCKED - close Excel and retry", company, list(values))


def pack(company, role=""):
    """Everything needed to fill one application form. Consumed by fill_and_stop.md."""
    wb, ws, head = load()
    hits = [row for _, row in rows(ws, head)
            if company.lower() in str(row["Company"]).lower()
            and role.lower() in str(row["Role"] or "").lower()]
    if len(hits) != 1:
        names = [f'{r["Company"]} - {r["Role"]}' for r in hits]
        raise SystemExit(f"{company!r} {role!r} matches {len(hits)} rows{': ' + str(names) if names else ''}"
                         " - pass a role substring as the 3rd argument")
    print(json.dumps(one(hits[0]), indent=2, default=str))


def one(row):
    # add() rewrites CV File to the bare filename, so the slug is the only place the folder name survives.
    cv = Path(str(row["CV File"] or "")).name
    slug = cv[len(CV_PREFIX):-len(".pdf")] if cv.startswith(CV_PREFIX) else ""
    folder = ROOT / "Applications" / slug if slug else None
    answers = folder / f"Form_answers_{slug}.txt" if folder else None
    cover = folder / f"Cover_note_{slug}.txt" if folder else None
    return {
        "Company": row["Company"], "Role": row["Role"], "Status": row["Status"],
        "Job Link": row["Job Link"], "Location": row["Location"], "Work Mode": row["Work Mode"],
        "Salary advertised": row["Salary"], "Key Gaps": row["Key Gaps"],
        "CV to attach": str(folder / cv) if folder and (folder / cv).exists() else None,
        "Cover note": str(cover) if cover and cover.exists() else None,
        "Form answers": answers.read_text(encoding="utf-8") if answers and answers.exists() else None,
    }


def selftest():
    import tempfile
    global ROOT
    real = ROOT
    with tempfile.TemporaryDirectory() as tmp:
        ROOT = Path(tmp)
        folder = ROOT / "Applications" / "Acme_Ltd"
        folder.mkdir(parents=True)
        (folder / f"{CV_PREFIX}Acme_Ltd.pdf").write_bytes(b"%PDF")
        (folder / "Form_answers_Acme_Ltd.txt").write_text("notice: 1 month", encoding="utf-8")
        row = {k: None for k in COLUMNS} | {"Company": "Acme Ltd", "CV File": f"{CV_PREFIX}Acme_Ltd.pdf"}
        p = one(row)
        assert p["CV to attach"] == str(folder / f"{CV_PREFIX}Acme_Ltd.pdf"), p
        assert p["Form answers"] == "notice: 1 month" and p["Cover note"] is None, p
        assert one(row | {"CV File": "someone_else.pdf"})["CV to attach"] is None
    ROOT = real
    print("selftest OK")


def iso(v):
    return v.isoformat()[:10] if hasattr(v, "isoformat") else str(v or "")[:10]


def applied():
    wb, ws, head = load()
    keep = ("Company", "Role", "Date Applied", "Contact Name", "Follow-up Email", "Response Status",
            "Last Reply Date", "Email Thread ID", "Status")
    out = [{k: iso(row[k]) if "Date" in k else row[k] for k in keep}
           for _, row in rows(ws, head) if row["Status"] in ("Applied", "Assessment", "Interview")]
    print(json.dumps(out, indent=2, default=str))


def due():
    wb, ws, head = load()
    today = date.today().isoformat()
    out = []
    for _, row in rows(ws, head):
        if (row["Status"] == "Applied"
                and iso(row["Follow-up By"]) and iso(row["Follow-up By"]) <= today
                and str(row["Follow-up Sent"] or "No").strip() == "No"
                and (row["Response Status"] or "") not in ENGAGED):
            out.append({k: iso(row[k]) if "Date" in k else row[k] for k in
                        ("Company", "Role", "Date Applied", "Contact Name", "Contact Role", "Contact Route",
                         "Follow-up Email", "Email Thread ID", "Job Link", "Key Gaps", "Notes")})
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    import access
    access.check()
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "init":
        init()
    elif cmd == "seen":
        wb, ws, head = load()
        for r in range(2, ws.max_row + 1):
            if ws.cell(r, head["Company"]).value:
                print(" | ".join(str(ws.cell(r, head[h]).value) for h in ("Company", "Role", "Job Link", "Status")))
    elif cmd == "add":
        add(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    elif cmd == "status":
        status(sys.argv[2], sys.argv[3])
    elif cmd == "update":
        update(sys.argv[2], json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")))
    elif cmd == "applied":
        applied()
    elif cmd == "due":
        due()
    elif cmd == "apply":
        pack(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
    elif cmd == "selftest":
        selftest()
    else:
        print(__doc__)
