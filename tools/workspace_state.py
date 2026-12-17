#!/usr/bin/env python3
"""workspace_state: the only writer of workspace state, and the only maker of NEXT.md.

State (all under the workspace):
  sources/state/questions.jsonl          one record per question or decision; the ONLY place its text and status live
  applications/<app>/state.json          company, role, versions (scores), requirements, submitted
  applications/<app>/vN/findings.jsonl  reviewer findings with their disposition
  NEXT.md                                generated view of all of it; never edit by hand

Every command that changes state re-renders NEXT.md. Run from the workspace folder, or pass --ws.

  workspace_state.py ask <slug> "<text>" [--app <app>] [--rank N] [--why "..."] [--decision]
  workspace_state.py need <id> --app <app> [--rank N] [--force]  another application needs an existing open question.
        A question the user skipped before is added only if this application has a `required` requirement
        (see req --required) that is partial or missing and linked to it with --q, and at most once per application;
        otherwise it is refused. --force is for when the user asks for it.
  workspace_state.py answer <id> "<user's words>" [--remaining "<text>" --slug <slug>]    (partial answer: the rest becomes a new open question)
  workspace_state.py skip <id> --app <app>      workspace_state.py moot <id> --reason "..."
  workspace_state.py app <app> --company "..." --role "..." [--tags "growth PM; self-serve B2B; activation"]   create or update an application
  workspace_state.py req <app> <n> --req "..." --status met|partial|missing [--evidence "..."] [--q <id>] [--required]
  workspace_state.py version <app> <vN> [--hm 5.5] [--ats 84] [--pages 1]     record a version and its scores
  workspace_state.py findings <app> <vN> --by hm|ats|factcheck --file <path or ->    import a reviewer's JSON lines {where, issue, fix, sev}; ids are made for you
  workspace_state.py dispose <app> <vN> --file <path or ->     JSON lines {id, disposition: applied|declined|asked, reason}   (or: workspace_state.py dispose <app> <vN> <fid> <disposition> [--reason ".."])
  workspace_state.py submit <app> <vN>
  workspace_state.py list [--app <app>] [--all]      workspace_state.py render      workspace_state.py check
Put --date YYYY-MM-DD before the command to set "today" (tests, examples).
"""
import argparse, datetime, json, pathlib, re, sys

def find_ws(arg):
    p = pathlib.Path(arg or ".").resolve()
    for d in [p] + list(p.parents):
        if (d / "resume-kit.ini").exists():
            return d
    sys.exit("workspace_state: no resume-kit.ini found; run from your workspace folder or pass --ws")


def qpath(ws): return ws / "sources" / "state" / "questions.jsonl"
def adir(ws, app): return ws / "applications" / app


def load_q(ws):
    f = qpath(ws)
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def save_q(ws, qs):
    f = qpath(ws); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in qs))


def load_app(ws, app):
    f = adir(ws, app) / "state.json"
    if not f.exists(): sys.exit("workspace_state: no application '%s'; create it with: workspace_state.py app %s --company ... --role ..." % (app, app))
    return json.loads(f.read_text())


def save_app(ws, app, st):
    d = adir(ws, app); d.mkdir(parents=True, exist_ok=True)
    (d / "state.json").write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")


def apps(ws):
    base = ws / "applications"
    return sorted(p.parent.name for p in base.glob("*/state.json")) if base.exists() else []


def read_jsonl(f):
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def write_jsonl(f, rows):
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def read_lines(src):
    text = sys.stdin.read() if src == "-" else pathlib.Path(src).read_text()
    return [json.loads(l) for l in text.splitlines() if l.strip().startswith("{")]


def get_q(qs, qid):
    for q in qs:
        if q["id"] == qid: return q
    sys.exit("workspace_state: unknown question id '%s' (see: workspace_state.py list --all)" % qid)


def applies(q, app):
    return q["status"] == "open" and app in q.get("apps", {}) and app not in q.get("skipped_for", [])


def open_for(qs, app):
    return sorted((q for q in qs if applies(q, app)), key=lambda q: (q["apps"][app], q["id"]))


# ---------------------------------------------------------------- render
ORDER = {"waiting-on-you": 0, "drafting": 1, "submitted": 2}
SCORE_HELP = ("How to read the scores: **Hiring manager** is a fresh simulated reviewer's rating of how likely they would be to interview you, out of 10. "
              "**ATS** is how much of the posting's key wording and format an applicant-tracking system would pick up, out of 100. "
              "Higher is better. \"(was X)\" is the previous reviewed version. Each round uses a fresh reviewer, so small moves (a few ATS points, half a point of the 10) are noise; look for bigger or repeated gains.")


def num(x): return ("%g" % x) if x is not None else "-"


def reviewed(v):
    return v.get("hm") is not None or v.get("ats") is not None


def score_cell(versions, key, outof):
    """'5.5 (was 4.5)'; adds where it came from when the newest version has not been reviewed."""
    rv = [v for v in versions if v.get(key) is not None]
    if not rv: return "not reviewed"
    txt = num(rv[-1][key]) + ("/%d" % outof)
    if len(rv) > 1: txt += " (was %s)" % num(rv[-2][key])
    if versions and versions[-1]["v"] != rv[-1]["v"]: txt += " from %s" % rv[-1]["v"]
    return txt


def pdf_of(ws, app, v):
    d = adir(ws, app) / v
    pdfs = sorted(d.glob("*Resume*.pdf")) or sorted(d.glob("*.pdf"))
    return str(pdfs[0].relative_to(ws)) if pdfs else None


REPO = pathlib.Path(__file__).resolve().parent.parent


def link(ws, rel, label, line=None):
    """A markdown link. Absolute for a real workspace, so it opens from any session folder; relative inside this repo (the example)."""
    p = ws.resolve() / rel
    inside_repo = str(p).startswith(str(REPO) + "/")
    target = str(rel) if inside_repo else str(p)
    if line: target += ":%d" % line
    if " " in target: target = "<%s>" % target
    return "[%s](%s)" % (label, target)


def qline_numbers(ws):
    f = qpath(ws)
    ids = [json.loads(l)["id"] for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
    return {qid: n for n, qid in enumerate(ids, 1)}


def coverage(s):
    rq = s.get("requirements", [])
    return len(rq), sum(1 for r in rq if r["status"] == "met"), sum(1 for r in rq if r["status"] == "partial")


def question_counts(qs, app):
    mine = [q for q in qs if app in q.get("apps", {})]
    return (len(mine), sum(1 for q in mine if q["status"] == "answered"),
            sum(1 for q in mine if q["status"] == "open" and app in q.get("skipped_for", [])), len(open_for(qs, app)))


def render(ws):
    qs = load_q(ws); lines = qline_numbers(ws)
    sts = {a: load_app(ws, a) for a in apps(ws)}
    live = sorted((a for a in sts if sts[a]["state"] != "submitted"), key=lambda a: (ORDER.get(sts[a]["state"], 1), a))
    out = ["<!-- generated by `workspace_state.py render`; never edit by hand. Say what you want in chat instead. -->", "# Next up", "",
           "This page is rebuilt after every change. It shows where each job stands and what would help most. You never edit it.", ""]
    if not live:
        out += ["Nothing is waiting. Paste a job link and say \"tailor my resume for <link>\".", ""]
    for i, a in enumerate(live, 1):
        s = sts[a]; vs = s["versions"]; last = vs[-1] if vs else None
        out.append("## %d. %s, %s" % (i, s["company"], s["role"]))
        if last:
            pdf = pdf_of(ws, a, last["v"])
            out.append("**Open the resume:** %s (%s, the newest version)." % (link(ws, pdf, pdf.split("/")[-1]) if pdf else "PDF not built yet", last["v"]))
            out.append("To comment inline, use only %s; edits to an older version are ignored." % link(ws, "applications/%s/%s/resume.md" % (a, last["v"]), "%s/resume.md" % last["v"]))
        out.append("Status: %s." % s["state"].replace("-", " "))
        if any(reviewed(v) for v in vs):
            out.append("Hiring manager: %s. ATS: %s.%s" % (score_cell(vs, "hm", 10), score_cell(vs, "ats", 100),
                       "" if reviewed(last) else " %s has not been reviewed yet." % last["v"]))
        elif last:
            out.append("%s has not been reviewed yet." % last["v"])
        total, met, part = coverage(s)
        if total:
            out.append("Posting requirements backed by your facts: %d of %d (%d partly)." % (met, total, part))
        qq = [q for q in open_for(qs, a) if q.get("kind") != "decision"]
        dd = [q for q in open_for(qs, a) if q.get("kind") == "decision"]
        thin = total and met * 2 < total
        if thin:
            gaps = [r for r in s["requirements"] if r["status"] != "met"]
            gaps.sort(key=lambda r: (not r.get("required"), r["status"] != "partial", r["n"]))
            out += ["", "**This draft is thin: most of what the posting asks for has no approved fact behind it yet.** Two ways to fix that:",
                    "- Add material: put more of your work (older resumes, project docs, notes) in `sources/inventory/`, then say \"mine my sources for this job\".",
                    "- Tell me about work that fits. The posting asks for these and I have nothing on them:"]
            out += ["  - %s" % r["req"] for r in gaps[:3]]
        if qq:
            out += ["", "Questions that would improve it, best first (say \"ask me\" and I'll go one at a time):"]
            for n, q in enumerate(qq[:3], 1):
                rec = " " + link(ws, "sources/state/questions.jsonl", "record", lines[q["id"]]) if q["id"] in lines else ""
                out.append("%d. %s%s%s" % (n, q["text"], rec, " (asked again: this posting requires it)" if a in q.get("reasked_for", []) else ""))
            if len(qq) > 3:
                out.append("%d more, lower value: say \"what else can improve it?\"" % (len(qq) - 3))
        if dd:
            out += ["", "Choices for you on this job:"] + ["- %s %s" % (q["text"], link(ws, "sources/state/questions.jsonl", "record", lines[q["id"]])) for q in dd]
        if not qq and not dd and not thin:
            out += ["", "Nothing needs you on this job. Say \"next version\" for a fresh review, or \"I submitted %s\"." % (s["latest"] or "it")]
        out.append("")
    if live: out += ["## What do you want to do next?",
            "1. **Review the resume.** Open the PDF linked above.",
            "2. **Answer questions** to give the next draft more to work with: say \"ask me\". Each answer becomes a fact used in this job and later ones. \"Skip\" or \"no idea\" is a fine answer.",
            "3. **Comment on the draft inline** (optional): in the `resume.md` linked above, add a line starting with `> COMMENT:` right below the bullet it is about, or edit the text directly. Then say \"apply my comments\".",
            "4. **Give feedback on style and framing** (\"too wordy\", \"never say cross-functional\"). I'll ask whether it applies to all your future resumes or only this job.",
            "5. **Address the reviewers' feedback without more input from me:** say \"next version\". I'll apply every fix that needs nothing from you, then review the new draft again.",
            "6. **Pause this job and start another:** paste the link and say \"tailor my resume for <link>\". Everything here stays as it is.",
            "",
            "Sent your application? Say \"I submitted <job> <version>\". That version is locked and never edited again, its questions leave this list, and its wording becomes the model for similar jobs. If you changed anything before sending, tell me first and I'll make that the final version.",
            ""]
    out += ["## All applications", SCORE_HELP, "",
            "| Job | State | Latest | Hiring manager | ATS | Requirements backed | Questions answered | Still open |", "|---|---|---|---|---|---|---|---|"]
    for a in sorted(sts, key=lambda a: (ORDER.get(sts[a]["state"], 1), a)):
        s = sts[a]; vs = s["versions"]; st = s["state"].replace("-", " ")
        if s.get("submitted"):
            sp = pdf_of(ws, a, s["submitted"]["v"])
            st = "submitted %s (%s)%s" % (s["submitted"]["v"], s["submitted"]["date"], (", " + link(ws, sp, "PDF")) if sp else "")
            vs = [v for v in vs if v["v"] <= s["submitted"]["v"]]
        total, met, part = coverage(s)
        asked, ans, skipped, left = question_counts(qs, a)
        qtxt = "%d of %d%s" % (ans, asked, (" (%d skipped)" % skipped) if skipped else "") if asked else "none asked"
        out.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            link(ws, "applications/%s/" % a, "%s, %s" % (s["company"], s["role"])), st, s["latest"] or "-", score_cell(vs, "hm", 10), score_cell(vs, "ats", 100),
            ("%d of %d" % (met, total)) if total else "-", qtxt, ("%d at submission" % left) if s.get("submitted") else str(left)))
    ans_all = sum(1 for q in qs if q["status"] == "answered")
    out += ["", "Answered so far across all jobs: %d. Every question and your words are in `sources/state/questions.jsonl`." % ans_all]
    (ws / "NEXT.md").write_text("\n".join(out).rstrip() + "\n")


def check(ws):
    qs = load_q(ws); ids = {q["id"] for q in qs}; bad = []
    for q in qs:
        for a in q.get("apps", {}):
            if a not in apps(ws): bad.append("%s names unknown application %s" % (q["id"], a))
    for a in apps(ws):
        s = load_app(ws, a)
        for r in s["requirements"]:
            if r.get("q") and r["q"] not in ids: bad.append("%s requirement %s names unknown %s" % (a, r["n"], r["q"]))
        if s["latest"] and not (adir(ws, a) / s["latest"]).is_dir(): bad.append("%s latest %s has no folder" % (a, s["latest"]))
        if s.get("submitted") and not (adir(ws, a) / s["submitted"]["v"]).is_dir(): bad.append("%s submitted %s has no folder" % (a, s["submitted"]["v"]))
    nxt = ws / "NEXT.md"; old = nxt.read_text() if nxt.exists() else None
    render(ws)
    if old is not None and old != nxt.read_text(): bad.append("NEXT.md was stale or hand-edited (re-rendered now)")
    notes = []
    for a in apps(ws):
        s = load_app(ws, a)
        if s["state"] == "submitted": continue
        for v in s["versions"][:-1]:
            n = sum(1 for r in read_jsonl(adir(ws, a) / v["v"] / "findings.jsonl") if r.get("disposition") == "open")
            if n: notes.append("%s %s has %d findings with no disposition (applied, declined or asked): record them with `dispose`" % (a, v["v"], n))
    for a in apps(ws):
        s = load_app(ws, a)
        if s["state"] == "submitted" or not s["latest"]: continue
        for v in s["versions"][:-1]:
            f = adir(ws, a) / v["v"] / "resume.md"; snap = adir(ws, a) / v["v"] / ".preview" / "resume.built.md"
            if f.exists() and (re.search(r"^>\s*COMMENT:", f.read_text(), re.M) or (snap.exists() and snap.read_text() != f.read_text())):
                notes.append("%s %s has edits or comments but %s is the latest: carry them to a new version (apply-comments does this), and tell the user to edit only %s" % (a, v["v"], s["latest"], s["latest"]))
    for n in notes: print("note: " + n)
    print("workspace_state.py check: " + ("ok" if not bad else "\n  ".join(["%d problem(s)" % len(bad)] + bad)))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="workspace_state.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ws"); ap.add_argument("--date")
    sp = ap.add_subparsers(dest="cmd", required=True)
    def add(name, *args, **flags):
        p = sp.add_parser(name)
        for a in args: p.add_argument(a)
        for f, kw in flags.items(): p.add_argument("--" + f.replace("_", "-"), **kw)
        return p
    add("ask", "slug", "text", app={}, rank={"type": int, "default": 5}, why={"default": ""}, decision={"action": "store_true"})
    add("need", "id", app={"required": True}, rank={"type": int, "default": 5}, force={"action": "store_true"})
    add("answer", "id", "words", remaining={}, slug={})
    add("skip", "id", app={"required": True}); add("moot", "id", reason={"required": True})
    add("app", "app", company={}, role={}, tags={})
    add("req", "app", "n", req={"required": True}, status={"required": True, "choices": ["met", "partial", "missing"]}, evidence={"default": ""}, q={}, required={"action": "store_true"})
    add("version", "app", "v", hm={"type": float}, ats={"type": float}, pages={"type": int})
    add("findings", "app", "v", by={"required": True, "choices": ["hm", "ats", "factcheck"]}, file={"required": True})
    dp = add("dispose", "app", "v", file={}, reason={"default": ""})
    dp.add_argument("fid", nargs="?"); dp.add_argument("disposition", nargs="?")
    add("submit", "app", "v")
    add("list", app={}, all={"action": "store_true"}); add("render"); add("check")
    # argparse needs "--help" for the module docstring: -h prints it via description.
    a = ap.parse_args(argv)
    ws = find_ws(a.ws)
    today = a.date or datetime.date.today().isoformat()
    qs = load_q(ws)

    if a.cmd == "ask":
        if not re.fullmatch(r"[a-z0-9-]+", a.slug): sys.exit("workspace_state: slug must be lowercase letters, digits and hyphens")
        qid = "q-%s-%s" % (today, a.slug)
        if any(q["id"] == qid for q in qs): sys.exit("workspace_state: %s exists; use: workspace_state.py need %s --app %s" % (qid, qid, a.app))
        if a.app: load_app(ws, a.app)
        qs.append({"id": qid, "kind": "decision" if a.decision else "question", "text": a.text, "why": a.why, "status": "open",
                   "raised_on": today, "apps": {a.app: a.rank} if a.app else {}, "skipped_for": [], "answer": None})
        print("asked", qid)
    elif a.cmd == "need":
        q = get_q(qs, a.id); load_app(ws, a.app)
        if q["status"] != "open": sys.exit("workspace_state: %s is %s; nothing to ask again" % (q["id"], q["status"]))
        skipped_before = bool(q["skipped_for"]) or bool(q.get("reasked_for"))
        if skipped_before and not a.force:
            if a.app in q.get("reasked_for", []):
                sys.exit("workspace_state: %s was already asked again for %s once; not asking a third time (--force if the user asks)" % (q["id"], a.app))
            reqs = load_app(ws, a.app)["requirements"]
            if not any(r.get("q") == q["id"] and r.get("required") and r["status"] in ("partial", "missing") for r in reqs):
                sys.exit("workspace_state: %s was skipped before, and %s has no required, uncovered requirement linked to it (workspace_state.py req ... --required --q %s). Not asking."
                         % (q["id"], a.app, q["id"]))
        q["apps"][a.app] = a.rank
        if skipped_before:
            if a.app in q["skipped_for"]: q["skipped_for"].remove(a.app)
            q.setdefault("reasked_for", []).append(a.app)
        print("added %s to %s at rank %d%s" % (q["id"], a.app, a.rank, " (skipped before: say so when you ask)" if skipped_before else ""))
    elif a.cmd == "answer":
        q = get_q(qs, a.id)
        q.update(status="answered", answer=a.words, answered_on=today)
        if q.get("kind") == "decision":
            print("answered %s (a decision about one job: no fact to edit). Log it with history_append.py --tag application:<app>/<vN> if it should be on record." % q["id"])
        else:
            print("answered %s. Next: edit the fact in place (cite who, date, topic), then history_append.py with --tag 'answers %s'." % (q["id"], q["id"]))
        if a.remaining:
            if not a.slug: sys.exit("workspace_state: --remaining needs --slug for the new question's id")
            nid = "q-%s-%s" % (today, a.slug)
            qs.append({"id": nid, "kind": q["kind"], "text": a.remaining, "why": q.get("why", ""), "status": "open", "raised_on": today,
                       "apps": dict(q["apps"]), "skipped_for": list(q.get("skipped_for", [])), "answer": None, "parent": q["id"]})
            print("still open:", nid)
    elif a.cmd == "skip":
        q = get_q(qs, a.id)
        if a.app not in q["skipped_for"]: q["skipped_for"].append(a.app)
    elif a.cmd == "moot":
        q = get_q(qs, a.id); q.update(status="moot", moot_reason=a.reason, moot_on=today)
    elif a.cmd == "app":
        f = adir(ws, a.app) / "state.json"
        s = json.loads(f.read_text()) if f.exists() else {"company": "", "role": "", "state": "drafting", "latest": None, "submitted": None, "versions": [], "requirements": []}
        if a.company: s["company"] = a.company
        if a.role: s["role"] = a.role
        if a.tags: s["tags"] = [x.strip() for x in a.tags.split(";") if x.strip()]
        save_app(ws, a.app, s)
    elif a.cmd == "req":
        s = load_app(ws, a.app); n = int(a.n)
        if a.q: get_q(qs, a.q)
        s["requirements"] = [r for r in s["requirements"] if r["n"] != n] + [{"n": n, "req": a.req, "status": a.status, "evidence": a.evidence, "q": a.q, "required": a.required}]
        s["requirements"].sort(key=lambda r: r["n"]); save_app(ws, a.app, s)
    elif a.cmd == "version":
        s = load_app(ws, a.app)
        if s.get("submitted") and s["submitted"]["v"] == a.v: sys.exit("workspace_state: %s is submitted and frozen" % a.v)
        rec = next((v for v in s["versions"] if v["v"] == a.v), None)
        if rec is None: rec = {"v": a.v, "date": today, "hm": None, "ats": None, "pages": None}; s["versions"].append(rec)
        for k in ("hm", "ats", "pages"):
            if getattr(a, k) is not None: rec[k] = getattr(a, k)
        s["latest"] = s["versions"][-1]["v"]
        if s["state"] != "submitted": s["state"] = "waiting-on-you" if open_for(qs, a.app) else "drafting"
        save_app(ws, a.app, s)
    elif a.cmd == "findings":
        load_app(ws, a.app); f = adir(ws, a.app) / a.v / "findings.jsonl"; f.parent.mkdir(parents=True, exist_ok=True)
        rows = read_jsonl(f); n = sum(1 for r in rows if r.get("by") == a.by)
        for r in read_lines(a.file):
            n += 1
            for k in ("where", "issue"):
                if not r.get(k): sys.exit("workspace_state: every finding needs '%s'" % k)
            rows.append({"id": "%s-%s-%d" % (a.v, a.by, n), "by": a.by, "sev": r.get("sev", "med"), "where": r["where"], "issue": r["issue"],
                         "fix": r.get("fix", ""), "disposition": "open"})
        write_jsonl(f, rows); print("%d findings in %s" % (len(rows), f.relative_to(ws)))
    elif a.cmd == "dispose":
        load_app(ws, a.app); f = adir(ws, a.app) / a.v / "findings.jsonl"; rows = read_jsonl(f)
        upd = read_lines(a.file) if a.file else [{"id": a.fid, "disposition": a.disposition, "reason": a.reason}]
        for u in upd:
            if u.get("disposition") not in ("applied", "declined", "asked"): sys.exit("workspace_state: disposition must be applied, declined or asked")
            r = next((x for x in rows if x["id"] == u["id"]), None)
            if r is None: sys.exit("workspace_state: no finding %s in %s" % (u["id"], f.relative_to(ws)))
            r["disposition"] = u["disposition"]
            if u.get("reason"): r["reason"] = u["reason"]
        write_jsonl(f, rows)
    elif a.cmd == "submit":
        s = load_app(ws, a.app)
        if not (adir(ws, a.app) / a.v).is_dir(): sys.exit("workspace_state: no folder %s" % a.v)
        s["submitted"] = {"v": a.v, "date": today}; s["state"] = "submitted"; save_app(ws, a.app, s)
        left = [q["id"] for q in open_for(qs, a.app)]
        print("submitted %s %s (frozen). Questions left open for this job: %s" % (a.app, a.v, ", ".join(left) or "none"))
    elif a.cmd == "list":
        for q in qs:
            if a.app and not (a.app in q.get("apps", {})): continue
            if not a.all and q["status"] != "open": continue
            rank = q.get("apps", {}).get(a.app, "") if a.app else ""
            sk = (" [skipped for: %s]" % ", ".join(q["skipped_for"])) if q.get("skipped_for") else ""
            print("%-8s %s %s%s%s  %s" % (q["status"], q["id"], ("[rank %s] " % rank) if rank != "" else "", "(decision)" if q.get("kind") == "decision" else "", sk, q["text"][:100]))
        return 0
    elif a.cmd == "render":
        render(ws); return 0
    elif a.cmd == "check":
        return check(ws)
    save_q(ws, qs)
    for name in apps(ws):  # keep the 'waiting' flag honest after question changes
        s = load_app(ws, name)
        if s["state"] in ("waiting-on-you", "drafting") and s["versions"]:
            s["state"] = "waiting-on-you" if open_for(qs, name) else "drafting"; save_app(ws, name, s)
    render(ws)
    return 0


if __name__ == "__main__":
    sys.exit(main())
