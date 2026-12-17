"""Tests for workspace_state.py: run `python3 tools/test_workspace_state.py` (no pytest needed)."""
import json, pathlib, shutil, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import workspace_state as W

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "templates" / "workspace"
tmp = pathlib.Path(tempfile.mkdtemp())
ws = tmp / "ws"
shutil.copytree(TEMPLATE, ws)


def run(*a, date="2026-12-16"):
    return W.main(["--ws", str(ws), "--date", date] + list(a))


def nxt():
    return (ws / "NEXT.md").read_text()


def expect_exit(*a):
    try:
        run(*a)
    except SystemExit as e:
        assert e.code not in (0, None), "expected an error exit"
        return
    raise AssertionError("expected SystemExit for " + " ".join(a))


try:
    # a workspace from the template starts with no state
    run("app", "acme-pm", "--company", "Acme", "--role", "PM", "--tags", "growth PM; activation")
    run("app", "beta-pm", "--company", "Beta", "--role", "PM")
    run("ask", "ab-tests", "Which tests did you run, and what happened?", "--app", "acme-pm", "--rank", "1", "--why", "top requirement")
    run("ask", "volumes", "How many trials a month?", "--app", "acme-pm", "--rank", "2")
    run("ask", "relocation", "Open to hybrid in SF?", "--app", "acme-pm", "--decision")
    run("ask", "standing-gap", "Any partner work?")  # raised during setup: no job yet
    run("version", "acme-pm", "v1", "--hm", "5", "--ats", "75", "--pages", "1", date="2026-12-16")
    assert "waiting on you" in nxt() and "Which tests did you run" in nxt() and "sources/state/questions.jsonl:1" in nxt()
    assert nxt().index("Which tests") < nxt().index("How many trials"), "rank orders the list"
    assert "Choices for you on this job" in nxt() and "What do you want to do next?" in nxt()

    # the same question is never written twice; a second job reuses it
    expect_exit("ask", "ab-tests", "dup", "--app", "acme-pm")
    run("need", "q-2026-12-16-ab-tests", "--app", "beta-pm", "--rank", "1")
    assert len(W.open_for(W.load_q(ws), "beta-pm")) == 1

    # partial answer: closes the record, opens the remaining part with the same jobs
    run("answer", "q-2026-12-16-ab-tests", "One 4-week test on the invoice builder.", "--remaining", "Was the lift seasonal?", "--slug", "ab-tests-seasonal", date="2026-12-17")
    qs = {q["id"]: q for q in W.load_q(ws)}
    assert qs["q-2026-12-16-ab-tests"]["status"] == "answered" and qs["q-2026-12-16-ab-tests"]["answer"].startswith("One 4-week")
    assert qs["q-2026-12-17-ab-tests-seasonal"]["status"] == "open" and "beta-pm" in qs["q-2026-12-17-ab-tests-seasonal"]["apps"]
    assert "Was the lift seasonal?" in nxt() and "Which tests did you run" not in nxt()
    assert "Answered so far across all jobs: 1" in nxt()
    expect_exit("need", "q-2026-12-16-ab-tests", "--app", "beta-pm")  # answered: nothing to ask again

    # skip is per job; moot closes it for everyone
    run("skip", "q-2026-12-16-volumes", "--app", "acme-pm")
    assert "How many trials" not in nxt()
    run("moot", "q-2026-12-16-relocation", "--reason", "cover letter dropped")
    assert "Choices for you on this job" not in nxt()

    # findings and dispositions
    f = tmp / "f.jsonl"
    f.write_text('{"where":"Summary","issue":"years wrong","fix":"9 years","sev":"high"}\nnot json\n{"where":"Skills","issue":"missing roadmap","fix":"ASK USER: roadmap?"}\n')
    run("findings", "acme-pm", "v1", "--by", "hm", "--file", str(f))
    run("dispose", "acme-pm", "v1", "v1-hm-1", "applied")
    d = tmp / "d.jsonl"; d.write_text('{"id":"v1-hm-2","disposition":"asked","reason":"q-2026-12-16-volumes"}\n')
    run("dispose", "acme-pm", "v1", "--file", str(d))
    rows = [json.loads(l) for l in (ws / "applications/acme-pm/v1/findings.jsonl").read_text().splitlines()]
    assert [r["disposition"] for r in rows] == ["applied", "asked"]
    expect_exit("dispose", "acme-pm", "v1", "v1-hm-9", "applied")
    expect_exit("dispose", "acme-pm", "v1", "v1-hm-1", "maybe")

    # requirements link to questions that exist
    run("req", "acme-pm", "3", "--req", "Experimentation", "--status", "partial", "--q", "q-2026-12-17-ab-tests-seasonal")
    expect_exit("req", "acme-pm", "4", "--req", "x", "--status", "met", "--q", "q-nope")

    # submit freezes; the version table keeps scores honest (v2 unreviewed next to v1 scores)
    run("version", "acme-pm", "v2", date="2026-12-17")
    assert "v2 has not been reviewed yet" in nxt() and "Hiring manager: 5/10" in nxt() and "from v1" in nxt()
    # NEXT.md names the resume file, and says when scores are stale
    (ws / "applications/acme-pm/v2").mkdir(parents=True); (ws / "applications/acme-pm/v2/Name-Resume-v2.pdf").write_bytes(b"%PDF")
    run("render")
    assert "applications/acme-pm/v2/Name-Resume-v2.pdf" in nxt()
    # a skipped question that a later job needs again is marked as skipped before
    run("app", "gamma-pm", "--company", "Gamma", "--role", "PM")
    expect_exit("need", "q-2026-12-16-volumes", "--app", "gamma-pm")          # skipped before; Gamma doesn't require it
    run("req", "gamma-pm", "1", "--req", "Reports on volumes", "--status", "missing", "--q", "q-2026-12-16-volumes")
    expect_exit("need", "q-2026-12-16-volumes", "--app", "gamma-pm")          # linked but not marked required
    run("req", "gamma-pm", "1", "--req", "Reports on volumes", "--status", "missing", "--q", "q-2026-12-16-volumes", "--required")
    run("need", "q-2026-12-16-volumes", "--app", "gamma-pm", "--rank", "1")  # now it is asked, once
    run("skip", "q-2026-12-16-volumes", "--app", "gamma-pm")
    expect_exit("need", "q-2026-12-16-volumes", "--app", "gamma-pm")          # never a third time
    run("need", "q-2026-12-16-volumes", "--app", "acme-pm", "--rank", "1", "--force")  # the user asked
    assert "asked again: this posting requires it" in nxt()
    # findings still without an outcome on an older live version are reported (a note, not a failure)
    run("findings", "acme-pm", "v1", "--by", "ats", "--file", str(f))
    assert W.check(ws) == 0
    # a second reviewed version shows the prior score in parentheses
    run("version", "acme-pm", "v2", "--hm", "6", "--ats", "80")
    assert "6/10 (was 5)" in nxt() and "80/100 (was 75)" in nxt()
    # thin draft: requirements without facts prompt for more material
    run("req", "acme-pm", "5", "--req", "Led pricing work", "--status", "missing", "--required")
    run("req", "acme-pm", "6", "--req", "SQL", "--status", "missing")
    assert "This draft is thin" in nxt() and "Led pricing work" in nxt()
    # edits or comments left in an older version are reported
    (ws / "applications/acme-pm/v1").mkdir(exist_ok=True); (ws / "applications/acme-pm/v1/resume.md").write_text("- bullet\n> COMMENT: shorter\n")
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): W.check(ws)
    assert "v1 has edits or comments but v2 is the latest" in buf.getvalue()
    (ws / "applications/acme-pm/v1/resume.md").unlink()
    expect_exit("submit", "acme-pm", "v3")  # no v3 folder
    (ws / "applications/acme-pm/v1").mkdir(exist_ok=True)
    run("submit", "acme-pm", "v2", date="2026-12-18")
    assert "submitted v2 (2026-12-18)" in nxt()
    assert "## 1. Beta" in nxt() and "Acme" not in nxt().split("## What do you want to do next?")[0], "a submitted job leaves the Next-up list"
    expect_exit("version", "acme-pm", "v2", "--hm", "6")  # frozen
    assert W.check(ws) == 0

    # a hand-edited NEXT.md is noticed and repaired
    (ws / "NEXT.md").write_text(nxt() + "\nhand edit\n")
    assert W.check(ws) == 1 and "hand edit" not in nxt()

    print("workspace_state tests passed")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
