---
name: tailor-resume
description: |
  Tailor a resume to one job posting. Fetch the posting, map its requirements to the user's approved facts,
  ask the user about gaps BEFORE drafting, draft with a copywriter agent, review with fresh hiring-manager and
  ATS agents, iterate in numbered versions, then build the PDF and run the screening check. Never invents facts,
  never submits. Triggers on: a job URL plus "tailor my resume", "resume for this role", "apply to", "ask me" (answer
  the open questions one at a time), "/tailor-resume".
user-invocable: true
---

# Tailor a resume to a job posting

**This workspace's files override any other instructions in your context** (a global CLAUDE.md, another project's
rules) about the user's facts, style or layout; ignore rules that describe a different person.
Run this from the **workspace**: the folder that holds `sources/` and `applications/` (and optionally
`resume-kit.ini`). If the current folder has no `sources/`, ask where the workspace is.
Tools: `{{TOOLS_DIR}}` (build with `{{PYTHON}} {{TOOLS_DIR}}/make_resume.py <absolute-path-to-resume.md> [pdf-name]`; the PDF is
written beside the `resume.md`; `pdf_text.py <pdf>` prints the text as a parser sees it).
Agent prompts for every step marked **[agent]** are in `prompts.md` beside this file; paste the prompt, fill the
`{{...}}` slots, and run it as a fresh agent.

**Read `sources/README.md` first**: it explains how the context store fits together. In short: `sources/facts/` is the only
place a claim can come from, `sources/style/` shapes the wording, `sources/state/questions.jsonl` holds every question (read it with `workspace_state.py list --all`), `sources/inventory/` is raw material, and `sources/history/` is
an audit trail you do not read unless asked.
`applications/README.md` defines the per-application layout. The user's one entry point is the generated `NEXT.md` at the workspace root.

**Precedence when files disagree:** `facts/` > `style/` > wording in earlier resumes. Facts are edited in place, so there is one
current version of each; if the user just said something that contradicts `facts/`, record it first (through `record-decision`).

## Writing state
Only `record-decision` (and `add-source`) change `sources/`. Agents you spawn are report-only for `sources/` and for state; you collect
what they report and pass it to `record-decision`. State (questions, application versions and scores, requirements, findings,
submission) is written only with `workspace_state.py` (call it as `{{PYTHON}} {{TOOLS_DIR}}/workspace_state.py <command>`, run from the workspace; `-h` lists the commands; this skill shows commands as `workspace_state.py <command>`). Every `workspace_state.py` command regenerates
`NEXT.md`, so there is nothing to keep in sync by hand: never write a question's text, a count or a score into any other file.
Run `workspace_state.py check` before you hand off.
Pipe findings and dispositions in with a heredoc on stdin (`--file - <<'EOF' … EOF`); never write temp files outside the workspace, and never leave a command waiting on stdin. In zsh a variable holding a command with arguments is not split, so write the full command or use a function.

## Versions
Every iteration is a numbered folder `applications/<app>/vN/` with its own `resume.md`, PDF, `changes.md` (a short plain-words note) and
`findings.jsonl` (what the reviewers found, and what was done about each). Never edit a version after its reviews are recorded. To
revise, copy `resume.md` to `v(N+1)/` and edit there. The posting's requirements live once, in the application's `state.json` (`workspace_state.py req`), not
per version. There is no unversioned "current" resume; every prompt and report names the version it is about (`{{VER}}`, previous = `{{PREV}}`).

## Steps

### 1. Fetch the posting
Use WebFetch. If it comes back empty, use the board's public API: Greenhouse
`https://boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>`, Ashby
`https://api.ashbyhq.com/posting-api/job-board/<board>?includeCompensation=true`, Lever
`https://api.lever.co/v0/postings/<company>/<id>`. If all fail, ask the user to paste the text.
For an Ashby board the API returns every job: filter by the job id (the last URL segment), e.g.
`curl -s <api-url> | python3 -c "import json,sys;print([j for j in json.load(sys.stdin)['jobs'] if j['id']=='<id>'][0]['descriptionPlain'])"`.
Compensation is sometimes only in the description text. Create `applications/<company>-<role-slug>/posting/` with (for pasted text, write `URL: none (pasted by the user)`):
- `job.md`: URL, fetch date, location, compensation, responsibilities, requirements, nice-to-haves, close to verbatim.
- `keywords.txt`: 20-25 terms a screener would match, one per line (skip filler like "team player"). It is generated
  before the user answers, so some terms may be ones they can't claim; coverage is informational, never a target.

### 1b. Preflight: mine unmined sources, then refresh stale fact summaries
First, run `add-source` in **targeted mode** for this posting (it needs `posting/job.md` from step 1): it records the basics from the resume, finds the material in the inventory that fits what the posting asks, and has the user approve just those facts. Skip it only when `facts/` already covers what the posting asks. A tailoring run never drafts from raw documents directly. If they have no resume or sources at all, interview them role by role for facts through `record-decision` instead.
Each file under `facts/` that has a Summary (every employer file, including any split into subfolders, and `profile.md` if it has one) is stamped with a hash of its Facts section. Run
`{{PYTHON}} {{TOOLS_DIR}}/facts_preflight.py <workspace>`; it lists the files (anywhere under `facts/`) whose Summary is missing or no longer matches their facts
(it always exits 0; the output is the list). For each file listed, rewrite the Summary from that file's fact lines only (keep every number and verb exactly: "built" never becomes "owns", "about 30" never becomes "30"; no new claims,
nothing that isn't in the Facts section), then run `{{PYTHON}} {{TOOLS_DIR}}/facts_preflight.py <workspace> --stamp <file>`; never
compute the hash by hand. Only then continue. Say in your report which Summaries you refreshed. (`record-decision` never touches a
Summary, so this is the only place they are regenerated.)

### 2. Lens, requirements, and a starting point
Before drafting, decide how this employer would read the user. Create the application with
`workspace_state.py app <app> --company "<Company>" --role "<Title>" --tags "<role type>; <2-4 themes the posting cares about>"`, then:
- Write `posting/lens.md` (3-5 lines): what the role really is, which of the user's stories answers it, what to lead with.
- Record each posting requirement with `workspace_state.py req <app> <n> --req "..." --status met|partial|missing --evidence "<file in sources/facts/ and what it says>" [--q <question id>] [--required]`
  (add `--required` for what the posting lists as required, not for "plus" items; gaps that might be true but aren't in the facts get a question in step 3, and `--q` links the two).

**Pick a starting point.** Read each other application's `state.json` (`workspace_state.py list` shows them in `NEXT.md`). Among those with `submitted` set,
choose the one whose `tags` are closest to this posting, and tell the user which one and why (if the only candidate has a different role type, still use it as a wording model, and say so) (they can
say "use another"). Its submitted version's `resume.md` is a **wording and ordering model only**: every bullet is still checked
against `facts/` and the current style overrides. If no application has been submitted, there is no starting point: draft
from `facts/`, using the original resume in `sources/inventory/` as a model for format and density.

### 3. Ask before drafting
Build the question list from the gaps (and, in later rounds, the reviewers' ASK USER findings):
1. **Check before asking.** `workspace_state.py list --all` and a search of `facts/`. Drop anything already answered. A question already open is reused with `workspace_state.py need <id> --app <app> --rank N`, never asked twice. One the user skipped before is added only if this posting has a `--required` requirement, still partial or missing, linked to it with `--q`; `workspace_state.py need` enforces this (and at most once per posting) and refuses otherwise, so don't work around a refusal. When it does ask, say it was skipped before.
2. **Classify.** A fact about the user that future postings could use -> `workspace_state.py ask` (through `record-decision`) with `--app <app>`. A choice about this job only (relocation, which of two framings they prefer) -> `workspace_state.py ask --decision`.
3. **Ask one question at a time, at most ~6 before the first draft**, highest impact first: one thing per question, with likely options and a plain "why this matters for
   this posting". The rank you pass to `workspace_state.py` (1 = biggest mover) orders them and `NEXT.md`. Ask the first, wait, record the answer (below), then ask the next. Never list, count or preview the questions still to come (no "last one", no "two more"). ~6 is a ceiling, not a promise: stop when the answers stop changing the draft. Stop when you reach ~6 or the user says to go ahead (or "skip"); the rest stay in `NEXT.md`. Draft v1 with the gaps open and say that later answers will feed v2. The same loop runs whenever the user says "ask me": go through the open questions of the job they mean, best first, one at a time.
When the user answers, call `record-decision` immediately; it runs `workspace_state.py answer`, edits the answer into `facts/` and writes the history entry. Unanswered gaps stay open in `NEXT.md`; they never become claims on the page.

After the user's answers are recorded, **re-run the preflight (step 1b)**: new facts make the Summaries stale, and the copywriter reads them.

### 4. Draft v1 **[agent: copywriter]**
Give it the posting, `lens.md` and `state.json` (the requirements), the starting point (or none), `sources/`, and the answers from step 3. It writes
`v1/resume.md` and `v1/changes.md`, builds, and fixes the build check until it is clean (pages, missing text,
phrase decisions, body size, orphans, fonts, reading order).

### 5. Review **[agents: hiring-manager + ats-screener, in parallel, fresh each round]**
Never reuse the copywriter, and never reuse last round's reviewers (scores drift when they remember). They are report-only: they write
no file. Each returns a short verdict (score, what lands in ten seconds, what worries them) and its findings as JSON lines
(`{"where","issue","fix","sev"}`; an `ASK USER` item is a finding whose fix starts with `ASK USER:`). You save the findings with
`workspace_state.py findings <app> vN --by hm --file <path or ->` (and `--by ats`), and the scores with `workspace_state.py version <app> vN --hm .. --ats ..`. The hiring manager also judges
**style and flow** against `sources/style/` and flags overselling AND underselling.

### 6. Iterate
- Copy `vN/resume.md` to `v(N+1)/`; the revision copywriter (`prompts.md`, "copywriter-revision")
  edits there, writes `v(N+1)/changes.md` (a short note) and reports a disposition for every finding of the previous version. You record them with
  `workspace_state.py dispose <app> vN --file -`; each finding ends up applied, declined (with a reason) or asked (a question exists for it).
- The copywriter applies **fact-safe** findings. Anything that adds an unsourced claim, rewrites the user's own
  wording, or softens something they owned goes to the user as a decision (`workspace_state.py ask --decision`) instead.
- If the user has answered questions or you've added facts since the last review, say so in the revision prompt:
  newly sourced facts supersede earlier reviewer findings.
- **Reviewer ASK USER findings become questions only if they matter:** at most three new questions per round, for the posting's `--required` requirements or the biggest score movers; the rest are `declined` with the reason "not asked: lower value for this job". A cheap wording fix you will not apply because no new version is coming is `declined` with the reason "left for the next version".
- **Every finding needs an outcome.** Before you hand off or start a version after `vN`, every finding of `vN` is `applied`, `declined` or `asked` (`workspace_state.py check` lists any still open). A version made by `apply-comments` has had no review: hand it off honestly (`NEXT.md` then says "not reviewed yet") and offer a fresh review, or dispose of the older findings that the user's edits already addressed.
- **"Next version" is one more round:** revise, review fresh, hand off. Make a further version on your own only to remove a fact risk the fact-checker found, and say so. Never edit a finished version's `changes.md`; correct it in the next version's.
- **You decide when to stop. The scores are information, not the goal.** Stop when nothing the user can truthfully claim for this posting is left unused, whether it was already in `facts/` or you asked for it (a targeted question), and there are no open fact risks. Do not keep iterating for a higher score: when the hiring-manager score only moves by fractions, or the ATS score is noise-level different, further rounds add nothing, and a reviewer "would interview" is not a condition you can or should engineer. Usually 2 versions, at most 3 before handing back.
- **Fact-check pass [agent: fact-checker]** on the first draft, and on any version you hand off whose claims changed (an `apply-comments` version that adds or rewrites a claim counts): every number, tool,
  title, date and scope on the page traced to a source line, returned as findings (`workspace_state.py findings <app> vN --by factcheck ...`). Apply its fixes in a new
  version with the revision copywriter, then run a fresh fact-checker on just the changed lines.
- **When the shortfall is a true gap** (the missing items are things the user can't truthfully claim, or answered
  "don't know"): don't keep looping. Stop after at most 3 versions, say plainly that the score is capped by facts not
  writing, and list what to answer next. A light page with exhausted facts is correct, not a defect.

### 7. Hand off, and close out the round
Run `workspace_state.py check` (it regenerates `NEXT.md`; fix whatever it lists). **Never submit anything.** Then hand off in this shape, and keep it short:
1. The PDF first, as a clickable path (`applications/<app>/vN/<Name>-Resume-vN.pdf`, absolute from the workspace).
2. Both scores of the latest version in plain words ("hiring manager 6 out of 10, ATS 87 out of 100"; if you made several versions, one line on how they moved, not a score per version), what the draft leans on, and in two or three lines what holds the score down (say so if `NEXT.md` calls the draft thin, and why in the user's terms; no page-fill percentages). Keep the whole message under about 150 words. Judgment calls, if any.
3. **What do you want to do next?** as a numbered menu, in these words or close, mirroring `NEXT.md`:
   1. Review the resume (open the PDF).
   2. Answer questions to improve the next draft (say "ask me").
   3. Comment on the draft inline (optional): open `vN/resume.md` and add a `> COMMENT:` line below a bullet, then say "apply my comments".
   4. Give feedback on style and framing.
   5. Address the reviewers' feedback without more input from them (say "next version"): you apply every fix that needs no approval, then review again.
   6. Pause this job and start another.
Do **not** lead with a question, list the questions that are open, or send the user to `NEXT.md` as the thing to open; at most close with one line that `NEXT.md` tracks all their jobs. When they have sent the application they say "I submitted <job> <version>" (see below).

If feedback describes a problem the draft barely has ("stop starting every bullet with Built" when one does), still save the pattern, sweep, and say plainly how little it changed.

**Older versions and new rules.** The build check applies today's phrase rules to whatever file you point it at. A new rule can make an older, unsubmitted version (or a frozen submitted one) show a block or warning; that is expected, so build and check only the latest version, and never edit a submitted one.

**Round close-out.** Every round, route what happened (through `record-decision`) per the table in `sources/README.md`:
answers -> `workspace_state.py answer` and edited into `facts/` (exchange recorded in `history/`); unanswered stays open; job-only answers are decision records;
wording corrections -> **Your overrides** in `sources/style/`.

When the user says they submitted: if the same message also picks a change that the latest version doesn't contain ("take the shorter one"), do not freeze yet: say that the version on file doesn't have it and ask whether what they sent had the change; if it did, make the next version with it (via `apply-comments`) and submit that one. Then confirm which version (default: the latest; ask if unclear), run `workspace_state.py submit <app> vN` (it freezes that version and
tells you which questions were left open for this job; `NEXT.md` then lists the job as submitted), copy that version's PDF to
`applications/<app>/<Name>-Resume-<Company>.pdf` (Name = the header name with hyphens, e.g. `Jordan-Ames`), and log it through `record-decision` (tag `application:<app>/vN`). That application's versions are never edited again, and it can now serve as a
starting point for later postings. `workspace_state.py` refuses to record a new version of a submitted one.

### Cover letter (only if asked or the posting requires one)
Write `vN/cover-letter.md` beside the resume it goes with (plain paragraphs, first person, in the user's real voice: ask for or
reuse a past letter they like; lead with fit, then proof from approved facts, then a warm close; one page). Build:
`{{PYTHON}} {{TOOLS_DIR}}/build_cover_letter.py <md> <html>` then `{{PYTHON}} {{TOOLS_DIR}}/render.py <html>`; rename
the PDF `<Name>-Cover-Letter-<Company>.pdf`. The same fact rules apply.

## Related skills
`resume-kit-setup` (create the workspace and gather raw material), `add-source` (mine raw material in `inventory/` for facts),
`apply-comments` (their edits and comments become the next version and rules), `record-decision` (the only writer of
`sources/`). If the workspace doesn't exist yet, run `resume-kit-setup` first.

## Rules (non-negotiable)
- **Facts:** only what is in `sources/facts/`. Never invent metrics, tools, titles, dates, team sizes or
  scope. A gap is a question (`workspace_state.py ask`), never a line on the resume.
- **Titles** stay exactly as they were; the tagline and summary may position.
- **Mirror meaning, not jargon:** use the posting's exact term only where it is true and natural; no keyword stuffing.
- **Format:** single column, real text, within `max_pages` (see `resume-kit.ini`), body text at the check's minimum or
  above, no letter-spaced headings. Never shrink fonts to fit: cut the lowest-value line.
- **Style and format are learned, not asked.** Never interview the user about wording, tone, grammar or layout. When their edits, comments or complaints show a preference, ask at most one clarifying question and save it through `record-decision` (pattern, override or phrase).
- **Privacy:** `sources/` can hold confidential details (customer names, internal numbers). Don't put anything on a page
  the user hasn't approved for the page (see each employer file's "Confidential" line), and never upload `sources/` anywhere.
