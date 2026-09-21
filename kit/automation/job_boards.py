"""Adzuna + Reed search and Greenhouse/Lever/Ashby company boards for the daily hunt. Stdlib only.

Adzuna/Reed keys come from user env vars (setx once): ADZUNA_APP_ID, ADZUNA_APP_KEY, REED_API_KEY.
A board with no key is skipped with a warning on stderr, so the run still works.
Company boards need no key; the list lives in companies.json.

  python job_boards.py search "<keywords>" ["<location>"] [--days 2]   -> JSON list (Adzuna + Reed)
  python job_boards.py companies [--days 2]      -> JSON list: UK, non-senior AI/ML/data roles from companies.json
  python job_boards.py details reed <jobId>
  python job_boards.py details greenhouse|lever|ashby <board> <id>     -> JSON with full description
  python job_boards.py selftest
"""
import base64, concurrent.futures, datetime as dt, html, json, os, pathlib, re, sys, urllib.parse, urllib.request

TODAY = dt.date.today()
COMPANIES = pathlib.Path(__file__).with_name("companies.json")
# ponytail: keyword regexes, not a classifier; widen them if good roles are being missed
ROLE = re.compile(r"machine learning|\bML\b|\bAI\b|artificial intelligence|data scien|\bNLP\b|\bLLMs?\b|computer vision"
                  r"|deep learning|research (engineer|scientist)|applied scientist|bioinformatic|computational biolog"
                  r"|MLOps|generative|forward deployed", re.I)
SENIOR = re.compile(r"\b(senior|sr\.?|staff|principal|lead|head|director|manager|vp|vice president|chief|distinguished)\b", re.I)
UK = re.compile(r"\b(UK|U\.K\.|United Kingdom|Great Britain|England|Scotland|Wales|Northern Ireland|London|Manchester"
                r"|Cambridge|Oxford|Edinburgh|Glasgow|Bristol|Leeds|Birmingham|Belfast|Cardiff|Reading|Guildford"
                r"|Surrey|Sheffield|Newcastle|Nottingham|Liverpool|Brighton|Milton Keynes)\b"
                r"|remote[^;]*\b(EMEA|Europe)\b", re.I)  # "Europe" alone would let France-only roles in


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "job-hunt/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def clean(text, limit=None):
    # unescape first too: Greenhouse sends its HTML entity-escaped
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(text or "")))).strip()
    return text[:limit] + "…" if limit and len(text) > limit else text


def salary(lo, hi):
    lo, hi = (round(x) if x else None for x in (lo, hi))
    return f"£{lo:,}–£{hi:,}" if lo and hi and lo != hi else f"£{lo or hi:,}" if lo or hi else ""


def adzuna_row(j):
    return dict(source="Adzuna", id=str(j["id"]), title=clean(j.get("title")),
                company=j.get("company", {}).get("display_name", ""),
                location=j.get("location", {}).get("display_name", ""),
                salary=salary(j.get("salary_min"), j.get("salary_max")),
                posted=j.get("created", "")[:10], url=j.get("redirect_url", ""),
                snippet=clean(j.get("description"), 300))


def reed_row(j):
    d, m, y = (j.get("date") or "01/01/1970").split("/")
    return dict(source="Reed", id=str(j["jobId"]), title=clean(j.get("jobTitle")),
                company=j.get("employerName", ""), location=j.get("locationName", ""),
                salary=salary(j.get("minimumSalary"), j.get("maximumSalary")),
                posted=f"{y}-{m}-{d}", url=j.get("jobUrl", ""),
                snippet=clean(j.get("jobDescription"), 300))


def greenhouse_rows(board, name):
    jobs = get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true")["jobs"]
    return [dict(source="Greenhouse", board=board, id=str(j["id"]), title=clean(j["title"]), company=name,
                 location=(j.get("location") or {}).get("name", ""), salary="",
                 posted=(j.get("first_published") or j.get("updated_at") or "")[:10],
                 url=j.get("absolute_url", ""), snippet=clean(j.get("content"), 300)) for j in jobs]


def lever_rows(board, name):
    jobs = get(f"https://api.lever.co/v0/postings/{board}?mode=json")
    rows = []
    for j in jobs:
        c, s = j.get("categories") or {}, j.get("salaryRange") or {}
        rows.append(dict(source="Lever", board=board, id=j["id"], title=clean(j.get("text")), company=name,
                         location="; ".join(c.get("allLocations") or [c.get("location") or ""]) + (f" ({j['country']})" if j.get("country") else ""),
                         salary=salary(s.get("min"), s.get("max")) if s.get("currency") in (None, "GBP") else f"{s.get('min')}–{s.get('max')} {s['currency']}",
                         posted=dt.datetime.fromtimestamp(j.get("createdAt", 0) / 1000, dt.timezone.utc).date().isoformat(),
                         url=j.get("hostedUrl", ""), snippet=clean(j.get("descriptionPlain"), 300)))
    return rows


def ashby_jobs(board):
    return get(f"https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true")["jobs"]


def ashby_rows(board, name):
    rows = []
    for j in ashby_jobs(board):
        addr = ((j.get("address") or {}).get("postalAddress") or {}).get("addressCountry") or ""
        locs = [j.get("location") or ""] + [s.get("location", "") for s in j.get("secondaryLocations") or []]
        comp = j.get("compensation") or {}
        rows.append(dict(source="Ashby", board=board, id=j["id"], title=clean(j.get("title")), company=name,
                         location="; ".join(filter(None, locs + [addr])),
                         salary=comp.get("scrapeableCompensationSalarySummary") or comp.get("compensationTierSummary") or "",
                         posted=(j.get("publishedAt") or "")[:10], url=j.get("jobUrl", ""),
                         snippet=clean(j.get("descriptionPlain"), 300)))
    return rows


def wanted(row):
    return ROLE.search(row["title"]) and not SENIOR.search(row["title"]) and UK.search(row["location"])


def companies(days):
    boards = json.loads(COMPANIES.read_text(encoding="utf-8"))
    fetch = {"greenhouse": greenhouse_rows, "lever": lever_rows, "ashby": ashby_rows}
    tasks = [(fetch[ats], board, name) for ats in fetch for board, name in boards.get(ats, {}).items()]

    def one(t):
        try:
            return t[0](t[1], t[2])
        except Exception as e:
            print(f"WARNING {t[1]} board failed: {e}", file=sys.stderr)
            return []

    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        rows = [r for rs in ex.map(one, tasks) for r in rs]
    return [r for r in recent(rows, days) if wanted(r)]


def details(source, *ids):
    if source == "reed":
        return reed_details(*ids)
    board, job_id = ids
    if source == "greenhouse":
        j = get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{int(job_id)}")
        j["content"] = clean(j.get("content"))
        return j
    if source == "lever":
        j = get(f"https://api.lever.co/v0/postings/{board}/{urllib.parse.quote(job_id)}")
        lists = " ".join(f"{l.get('text')}: {clean(l.get('content'))}" for l in j.get("lists") or [])
        return dict(title=j.get("text"), categories=j.get("categories"), url=j.get("hostedUrl"),
                    description=" ".join(filter(None, [j.get("descriptionPlain"), lists, j.get("additionalPlain")])))
    if source == "ashby":
        j = next(j for j in ashby_jobs(board) if j["id"] == job_id)
        j.pop("descriptionHtml", None)
        return j
    sys.exit(f"unknown source {source}")


def recent(rows, days):
    cutoff = (TODAY - dt.timedelta(days=days - 1)).isoformat()
    return [r for r in rows if r["posted"] >= cutoff]


def reed_auth():
    return {"Authorization": "Basic " + base64.b64encode(f"{os.environ['REED_API_KEY']}:".encode()).decode()}


def search(keywords, location, days):
    rows = []
    if os.environ.get("ADZUNA_APP_ID") and os.environ.get("ADZUNA_APP_KEY"):
        q = dict(app_id=os.environ["ADZUNA_APP_ID"], app_key=os.environ["ADZUNA_APP_KEY"],
                 what=keywords, max_days_old=days, results_per_page=50, sort_by="date")
        if location:
            q["where"] = location
        try:
            data = get("https://api.adzuna.com/v1/api/jobs/gb/search/1?" + urllib.parse.urlencode(q))
            rows += [adzuna_row(j) for j in data.get("results", [])]
        except Exception as e:
            print(f"WARNING Adzuna failed: {e}", file=sys.stderr)
    else:
        print("WARNING Adzuna skipped: ADZUNA_APP_ID / ADZUNA_APP_KEY not set", file=sys.stderr)

    if os.environ.get("REED_API_KEY"):
        q = dict(keywords=keywords, resultsToTake=100)
        if location:
            q["locationName"] = location
        try:
            data = get("https://www.reed.co.uk/api/1.0/search?" + urllib.parse.urlencode(q), reed_auth())
            rows += [reed_row(j) for j in data.get("results", [])]
        except Exception as e:
            print(f"WARNING Reed failed: {e}", file=sys.stderr)
    else:
        print("WARNING Reed skipped: REED_API_KEY not set", file=sys.stderr)

    return recent(rows, days)


def reed_details(job_id):
    j = get(f"https://www.reed.co.uk/api/1.0/jobs/{int(job_id)}", reed_auth())
    j["jobDescription"] = clean(j.get("jobDescription"))
    return j


def selftest():
    y = (TODAY - dt.timedelta(days=1))
    old = (TODAY - dt.timedelta(days=5))
    a = adzuna_row({"id": 1, "title": "ML <strong>Engineer</strong>", "company": {"display_name": "Acme"},
                    "location": {"display_name": "London"}, "salary_min": 40000, "salary_max": 50000.4,
                    "created": f"{TODAY}T09:00:00Z", "redirect_url": "u", "description": "x &amp; y"})
    assert a["title"] == "ML Engineer" and a["salary"] == "£40,000–£50,000" and a["snippet"] == "x & y", a
    r = reed_row({"jobId": 2, "jobTitle": "AI Engineer", "employerName": "B", "locationName": "Leeds",
                  "minimumSalary": 45000, "maximumSalary": 45000, "date": y.strftime("%d/%m/%Y"),
                  "jobUrl": "v", "jobDescription": None})
    assert r["posted"] == y.isoformat() and r["salary"] == "£45,000", r
    stale = dict(r, posted=old.isoformat())
    assert recent([a, r, stale], 2) == [a, r]
    assert salary(None, None) == "" and len(clean("a" * 400, 300)) == 301
    assert clean("&lt;p&gt;Hi &amp;amp; bye&lt;/p&gt;") == "Hi & bye"
    row = lambda t, loc: dict(title=t, location=loc)
    assert wanted(row("Machine Learning Engineer", "UK - London"))
    assert wanted(row("AI Engineer, Graduate", "Remote (EMEA)"))
    assert not wanted(row("Senior Machine Learning Engineer", "London"))
    assert not wanted(row("Machine Learning Engineer", "San Francisco, CA"))
    assert not wanted(row("Account Executive", "London"))
    assert not wanted(row("Vice President, AI Data", "London"))
    assert not wanted(row("Forward Deployed Engineer (France)", "France; Europe; Paris"))
    assert not wanted(row("Email Marketing Manager", "London"))  # "AI" inside words must not match
    print("selftest OK")


if __name__ == "__main__":
    import access
    access.check()
    sys.stdout.reconfigure(encoding="utf-8")  # piped stdout on Windows is cp1252; adverts contain emoji
    args = sys.argv[1:]
    days = 2
    if "--days" in args:
        i = args.index("--days")
        days = int(args[i + 1])
        del args[i:i + 2]
    if args[:1] == ["search"] and len(args) in (2, 3):
        print(json.dumps(search(args[1], args[2] if len(args) == 3 else "", days), ensure_ascii=False, indent=1))
    elif args == ["companies"]:
        print(json.dumps(companies(days), ensure_ascii=False, indent=1))
    elif args[:1] == ["details"] and len(args) in (3, 4):
        print(json.dumps(details(*args[1:]), ensure_ascii=False, indent=1))
    elif args == ["selftest"]:
        selftest()
    else:
        sys.exit(__doc__)
