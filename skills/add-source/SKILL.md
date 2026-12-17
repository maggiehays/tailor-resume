---
name: add-source
description: |
  Turn raw material (a project doc, feature doc, Slack export, brain dump, the original resume) into approved career facts
  in sources/facts/. Works for one job ("targeted", what tailor-resume uses) or as a skim of everything with no job yet
  ("map my sources"). Triggers on: "map my sources", "mine my sources", "mine this", "add this to my sources",
  "here's a doc about my work", "use this Slack thread", "/add-source".
user-invocable: true
---

# Add a source: inventory -> candidate facts -> approved facts

Run from the workspace. `sources/README.md` explains the pipeline: `inventory/` (raw) -> `facts/` (approved). This skill
moves knowledge forward but **never approves anything for the user** and never edits files in `inventory/`.
Two modes. Pick by what the user asked, and never go through every document and every number when no job needs it: that
produces a pile of reconciliation work for things no resume will use.

## Register (both modes)
If an item isn't in `sources/inventory/`, put a copy there (or, for something you can't copy, record the location as an
`external:` row) and add or update its row in `inventory/index.md`: what it is, which role and dates it covers, and
**Confidential?** (leave "unknown" unless it is obvious; ask only when a job will use it). For a PDF use
`{{PYTHON}} {{TOOLS_DIR}}/pdf_text.py <file>`.

## Mode 1: targeted (a job is in play; `tailor-resume` step 1b calls this)
1. **Basics without asking.** Employers, titles and dates read from the resume are written to `facts/<employer>.md` (create from
   `facts/_employer-template.md`) with their source, through `record-decision`. They appear on the resume, where the user
   sees them; do not ask "is this your title?".
2. **Read the posting first** (`posting/job.md`, `keywords.txt`), then scan the inventory, `facts/_candidates.md` and
   `facts/_work-map.md` for material that answers what the posting asks. Extract candidates **only for that**: one thing the user
   did or one number each, with what it was, who used it, what *they* did versus partners, scope and term, and the line it came
   from. Do not improve, round or merge numbers.
3. **Ask only about what you will use.** Approvals are batched (the gap questions of `tailor-resume` step 3 are not): show up to five candidates at a time, most relevant first, one short line each
   with its quote: approve, edit or reject. At most one follow-up question per candidate (credit first), and never a list of upcoming questions. Ask the credit question ("what did you do, specifically?") where a doc says "we", and the
   volume or definition question for a metric you are about to put on the page. If two sources disagree about a candidate you
   are using, ask which is right and add the wrong number to the profile's Never-claim list. A disagreement about something this job doesn't
   use stays in `_candidates.md`, marked `CONFLICT between <file> and <file>`, until a job needs it. If a candidate disagrees with an existing
   fact, don't overwrite either: write it with `CONFLICT with facts/<file>: "<existing wording>"` and ask.
4. **Write the approved ones through `record-decision`** (inline provenance `(source: inventory/<file>)`, their words in `history/`). A
   rejected item the user doesn't want on a page goes under Never claim in `facts/profile.md`. Questions go through `workspace_state.py ask`;
   reuse an existing id from `workspace_state.py list --all` instead of duplicating.
5. **Leave the rest as it is.** Unused candidates stay in `_candidates.md` for later jobs; mark the index row `Mined: partly (<date>, for <job>)`.
   Remove processed lines from `_candidates.md`.

## Mode 2: map (no job yet; "map my sources")
The aim is a rough map of the work to steer later mining, not a verified fact base.
1. Read everything unmined. Write candidates to `facts/_candidates.md` grouped by employer, one line each with its source quote,
   exactly as in targeted mode but **unreviewed**. Do not ask the user to approve them, and do not ask which of two numbers is right;
   mark disagreements `CONFLICT between <file> and <file>` and leave them.
2. Write `facts/_work-map.md` (the leading underscore means "not facts; drafting agents ignore it"): the kinds of projects and accomplishments you found,
   grouped by theme (for example "churn and retention modelling", "email reporting and dashboards", "experimentation"), each with the employer, period and
   source files, plus two empty lists: **Proudest of** and **Safe to ignore**.
3. Show the user the themes in a few lines and ask two questions, one at a time: "Which of these are you proudest of, or most want
   to be known for?" and "Is any of it safe to ignore from now on?" Write the answers into the two lists through `record-decision`.
   Say these are not final: the map only tells later job-by-job mining where to look first, and a posting can still pull from anything
   (ask before using something marked safe to ignore).
4. Close with: "When you have a job, paste the link and I'll pick the parts that fit." Mark index rows `Mined: mapped (<date>)`.
