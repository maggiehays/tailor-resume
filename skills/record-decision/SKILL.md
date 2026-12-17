---
name: record-decision
description: |
  The single way to write to the workspace's sources/: record an answer, new fact, correction, decision, or new
  open question so old information stops creeping back. Triggers on: "remember this", "log this decision",
  "that's wrong, it was ...", "never say ...", "/record-decision". Other skills call it too.
user-invocable: true
---

# Record a decision

Run from the workspace. `sources/README.md` explains the files. This skill is the **only** writer of `sources/history/`,
`sources/facts/` and `sources/style/`, and the only caller of `workspace_state.py` (`{{PYTHON}} {{TOOLS_DIR}}/workspace_state.py`, run from the workspace; shown below as `workspace_state.py <command>`, always called with that full path; it owns questions, application state and `NEXT.md`; `workspace_state.py -h` lists its commands) (besides `add-source`, which also owns `sources/inventory/index.md` and the review queue `sources/facts/_candidates.md`, and writes approved facts through this skill).
First **classify** what the user said, then do the steps that apply, in order:

| It is... | Steps |
|---|---|
| A new or corrected **fact** about them (including a target role from setup or an answer to a question; tag `new-fact`) | 1, 2, 3, 5 |
| An **answer** to an open question (`q-2026-12-16-ab-tests`) | 1, 2, 3, 4 (`workspace_state.py answer`) |
| An answer or choice about **one job only** (relocation, "use framing A here"; these are decision records) | 4 (`workspace_state.py answer`), 2 (tag `application:`); not 1 or 3 |
| A **wording pattern** or style preference | 2, 6 |
| A **phrase** to ban | 2 (tag `decision`), 6 (phrases) |
| A **new question** the agents need answered (raised by a gap or a review) | 4 (raise) |
| The user says **"I submitted it"** | 2 (tag `application:`), 5 (`workspace_state.py submit`; see `tailor-resume` step 7) |
| The user **declines or overrides** a suggestion ("add dbt to my skills"), or it would break the facts | 2 (tag `decision`); explain why and offer the honest alternative; change nothing else |
| The user **skips** a question ("no idea", "skip") | 4 (`workspace_state.py skip`); not 1 or 3 |
| The user says they **don't remember**, "no idea" or "not sure" | the same as skipping: 4 (`workspace_state.py skip`); never record a guess, and don't re-ask them in the same round |
| The user says **"no"** or "I never did that" | an answer: 4 (`workspace_state.py answer`), and write the negative into the employer file or `profile.md` (Honest gaps or Never claim) so no draft claims it; 1, 2, 3 |
| A user edit makes a question **irrelevant** (they cut the bullet it was about) | 4 (`workspace_state.py moot`) |

1. **The current fact, in place.** Update `sources/facts/<employer>.md` (or `profile.md` for header, positioning, education/extras,
   never-claim) **in place** to match: replace the old wording, so there is only one current version; add at most a one-line
   "Not: ..." if the old phrasing is easy to slip back into. Create the employer file from `facts/_employer-template.md` if it's a
   new employer. A fact is general by default ("the 9% lift was relative"); add a scope tag only when the user says it holds for one
   application. Add inline provenance in one of these forms: `(<Name>, <date>, <topic>)` for something they said (`<topic>` = the slug of the history heading from step 2), `(source: inventory/<file>)` for a document, or both joined: `(source: inventory/<file>; <Name>, <date>)`. If their answer doesn't say which employer it belongs to, ask which (one short question) before writing it.
   Where their exact phrasing matters (their wording wins), quote it inside the fact. If they said "we" and the personal part is
   unclear, record it as said and raise a credit question ("what did you do, specifically?"). Then grep `facts/` for stale references
   to a resolved or partly answered question id (e.g. an "Honest gaps" line in `profile.md`) and update them. Keep employer files under ~300 lines: past that, split by
   initiative into a subfolder (`facts/<employer>/<initiative>.md`, each with its own Summary line). **Never edit an employer file's Summary line:** it is regenerated and stamped at the start of the next tailoring run
   (`tailor-resume` preflight), so only the specific fact line changes here.
2. **The audit trail.** Only after the edit in step 1 has succeeded (if a write was refused, fix that first; never log a change that is not on disk). Append it with `{{PYTHON}} {{TOOLS_DIR}}/history_append.py <workspace> --topic <slug> --tag <tag> [--words "..."] [--changed "file|was|now" | --changed-json ...] [--note ...]` (it creates the month file and formats the entry; `history/README.md` shows the format): `## YYYY-MM-DD · <topic-slug> · <tag>`, then the undo information, one line per edit: `Changed: <file>   was: <old text or (none)>   now: <new text>` (the fact is overwritten, so this is the only record of the old wording). For an `answers <question-id>` tag, leave out `--words` and the question text: both already live on the question's record (`workspace_state.py list --all` shows it), and the entry only points to it. Use `--words` for exchanges that are not answers (a correction, a decision, a new fact). **Confidential names (a vendor, a customer) never go into `--words`, `--changed` or `--note`:** write "the vendor" or "the customer" instead; the only place the real name lives is the `block` row in `phrases.md`. Tag = `answers <question-id>`, `application:<name>/v<N>`, `correction`, `decision` or `new-fact`. Agents never read history by default; it exists so the user can later ask where a fact came from.
3. **Facts from an answer carry through.** If the answer changes a claim on a resume in progress, say so; the application's
   next version (the highest `vN` + 1) will use it (step 5 records that). Never edit a submitted application's files.
4. **Questions** live only in `sources/state/questions.jsonl`, written only by `workspace_state.py`; each record holds its text, status (open, answered, skipped for one job, moot), the applications that need it with a rank for each, and the user's answer. Never copy a question's text or status into another file; refer to its id.
   - *Raising:* first `workspace_state.py list --all` and search `facts/`. Already answered or a fact -> don't ask. Already open -> `workspace_state.py need <id> --app <app> --rank N` (a new job needs it too). Otherwise `workspace_state.py ask <slug> "<question>" --app <app> --rank N --why "<what it would unlock>"` (id becomes `q-<today>-<slug>`; one thing per question; rank 1 = the biggest score mover for that job). A choice that concerns one job only is a decision: add `--decision`.
   - *Answered:* `workspace_state.py answer <id> "<their words>"`. The record stays (status answered) with their words, so history and views need only the id.
   - *Partly answered:* `workspace_state.py answer <id> "<their words>" --remaining "<what is still open>" --slug <new-slug>`; the rest becomes a new open question for the same jobs.
   - *Skipped:* `workspace_state.py skip <id> --app <app>` (skips it for that job only). A later job re-asks it only through `workspace_state.py need`, which accepts it only when that job has a `--required` requirement, partial or missing, linked to it (`workspace_state.py req ... --required --q <id>`), at most once per job, and refuses otherwise; say it was skipped before when you ask.
   - *Moot:* `workspace_state.py moot <id> --reason "..."` when the user's own change removes the reason to ask.
5. **The application.** `workspace_state.py` keeps `NEXT.md`, the user's single entry point, up to date by itself after every command; never edit it by hand. Record versions and scores with `workspace_state.py version <app> vN --hm .. --ats ..`, requirement rows with `workspace_state.py req`, and submission with `workspace_state.py submit <app> vN`. Finish with `workspace_state.py check`; fix anything it reports.
6. **The pattern.** A wording pattern -> add an entry to **Your overrides** (newest first, dated, their words, GOOD/BAD from their
   before and after) in the right part of `sources/style/`: *framing.md* (credit, numbers, causation, redundancy, ordering),
   *grammar.md* (tense, person, punctuation, labels), or *sections.md* (what a section is for, how it's organized, named or
   formatted). Overrides win over the default rules above them; add a line to `00-checklist.md` only if it's checkable. Where it
   belongs and the entry format are in `sources/style/00-checklist.md` ("Which file does a correction belong in?"). First read the
   existing rules: merge into a matching rule or supersede a conflicting one (say so). Turning a switch off: add the override and
   mark the default rule `[OFF]` in place; then sweep the current application's next version so existing text matches.
   If the correction renames or splits an experience type, the new one-line descriptions are content: propose them and ask.
   When a part's overrides pass ~15 entries, consolidate: merge same-topic entries and fold durable ones into the rule text.
   A **confidential name** (a vendor or customer that must never appear) -> a `block` row in `phrases.md` with scope `all` so the build catches it; everywhere else (history, `NEXT.md`, changes.md, chat) refer to it as "the vendor" or "the customer", never by name. A specific rejected phrase -> a row in `sources/style/phrases.md` (7 cells; a narrow regex that can't match an empty
   string; a Why). Patterns are case-insensitive and multi-line, and match the resume text without `>` comment lines; test the
   new row against the application's latest `resume.md` and against the text it should NOT match before saving.

Then tell the user in 1-3 lines what changed ("Fact updated in facts/acme.md; ab-tests question answered; v3 will use it"), and that `NEXT.md` is current.
