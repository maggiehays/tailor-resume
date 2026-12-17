---
name: apply-comments
description: |
  Apply the user's comments and hand edits to a resume, producing the next numbered version, then turn each
  correction into a durable rule or fact so the same edit never has to be made twice. Triggers on: "apply my
  comments", "I left comments in resume.md", "I edited the resume", "/apply-comments".
user-invocable: true
---

# Apply my comments

Run from the workspace. Tools: `{{TOOLS_DIR}}` · python `{{PYTHON}}`.

## How the user leaves feedback
In the application's **latest** `vN/resume.md` they either **edit the text directly** or add a comment line starting with `> COMMENT:`
**directly below** the bullet, paragraph or heading it is about (the line above it is what it refers to; a comment under a section heading is about the whole section). (Lines starting with `>` never reach the PDF.) A finished version is a record of
what was built and reviewed, so their edits become the next version, `v(N+1)`.

## Steps
0. **Look for edits in older versions too.** Run `workspace_state.py check`: it notes any older version whose `resume.md` has comments or edits. The user sometimes works in the wrong version. Carry those edits and comments onto the latest version (same diff method against that version's `.preview/resume.built.md`), restore the older file from its snapshot after saving theirs as `resume.your-edits.md`, and say plainly that you did.
1. **Find the version and diff.** The latest `vN/` is the one with the highest number. Its last build is snapshotted at
   `vN/.preview/resume.built.md`. Diff the user's `vN/resume.md` against it: every changed line is a hand edit; every
   `> COMMENT:` is a request. Stray text typed into the middle of a line is probably an accidental edit: ask. If nothing
   changed and there are no comments, say so and stop. Never touch a submitted application (its `state.json` has `submitted` set).
2. **Create the next version.** Save the user's edited file as `vN/resume.your-edits.md`, restore `vN/resume.md` from
   the snapshot (so `vN` stays what was reviewed), then create `v(N+1)/` with the user's edited `resume.md`. All further edits go in `v(N+1)`.
3. **Read the checks first.** Build `v(N+1)/resume.md` as it is (`{{PYTHON}} {{TOOLS_DIR}}/make_resume.py <absolute path>`) and read
   every warning (redundancy, phrase decisions, orphans) before deciding what to apply; the warnings explain edits that
   conflict with the rules.
4. **Classify** each item (when a style comment doesn't say whether it is for every resume or this job only, ask once; if their words say "always", "anywhere" or "never", it is for every resume):
   - *This line only:* a wording fix for this resume.
   - *A pattern:* the same correction would apply to other bullets or future resumes ("no first person", "stop
     opening with -ing").
   - *A fact:* new or corrected information (a number, a scope, who owned what), or an answer to an open question.
   - *A phrase to ban.*
5. **Apply the fix** using the user's own wording wherever they gave it. Their wording wins; never re-propose wording
   they rejected (`sources/style/phrases.md`, your overrides in `sources/style/`). **Conflicts:** if a hand edit makes a claim
   `facts/` contradicts (or drops a qualifier the facts require, like "informal"), keep their wording only if the line is
   still true, flag it in the report, and ask them to confirm the fact; if it would be false, restore the sourced wording and
   say why. A summary or tagline the user rewrote by hand is their voice: save it through `record-decision` as a wording pattern (their text as GOOD, the draft's as BAD) in `style/sections.md` **Your overrides**, so later jobs start from it, unless they said it is for this job only. If a comment can be read two ways ("cut the second clause"), apply the most literal reading, say which one you applied, and offer the other; don't hold the version waiting for an answer. If an edit **removes the only quantified outcome of a bullet, or the years of experience from the summary**, apply it (their wording wins), say plainly what it costs, and offer a shorter alternative that keeps the number; keep their version unless they pick yours. If a comment reverses an earlier deliberate choice (a skill added for ATS, a rule), apply it and note what it
   reverses in `v(N+1)/changes.md`. If a hand edit trips a hard check (redundancy inside an employer entry, a phrase block)
   or states something the facts don't support, restore the sourced wording, say exactly why, and ask the user to confirm the
   fact; if the facts really are theirs to add, record it first (`record-decision`) and then keep it.
6. **Log durable items** by calling `record-decision` for each: a fact or answer -> `workspace_state.py answer` and edited into `facts/` in place; a pattern -> **Your overrides** in the right part of `sources/style/` with their BEFORE as BAD and AFTER as
   GOOD; a phrase -> a row in `sources/style/phrases.md`. Check for an existing rule first and merge.
7. **Sweep for the pattern.** If you logged a pattern, check the whole resume for other places it applies and fix them too (say so).
8. **Rebuild and verify:** `{{PYTHON}} {{TOOLS_DIR}}/make_resume.py <absolute path to v(N+1)/resume.md>`; the check must be clean.
9. **Write `v(N+1)/changes.md`:** a section "Your edits and comments on vN": each item, what you did, quoting the exact new
   text; what you logged; anything you didn't apply and why (a fact you couldn't verify becomes a question). If a requirement's status changed, update it with `workspace_state.py req`; record the new version with `workspace_state.py version <app> v(N+1)`; `NEXT.md` regenerates itself. Then close out the findings of `vN` that are still open (`workspace_state.py check` lists them): mark each `applied` (the user's edit fixed it), `declined` (the user's edit or a rule overrides it, with the reason) or `asked` (it is waiting on a question), using `workspace_state.py dispose`.
10. **Report back** in the `tailor-resume` step 7 shape (PDF first, scores in plain words, then the numbered menu); keep it short: at most five one-line items saying what you applied, quoting the exact new text only where a number or a claim changed. Then then remove the processed `> COMMENT:` lines from `v(N+1)/resume.md` (they are preserved in
    `vN/resume.your-edits.md`; the build ignores `>` lines, so this is housekeeping), rebuild, and offer fresh reviews of `v(N+1)` (`tailor-resume` step 5). Never mark anything
    resolved on the user's behalf.

**Cover letters.** Letters aren't reviewed by agents, so edits to `vN/cover-letter.md` apply in place: save their file as
`vN/cover-letter.your-edits.md` first, then use steps 4-8 with the same logging.
