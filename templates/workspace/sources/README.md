# sources/: the context store

Everything an agent knows about you lives here. Nothing else is read as truth. Knowledge moves one way:

```
inventory/  ──mine──▶  facts/  ──draft from──▶  applications/<job>/vN/resume.md
 (raw)       (you approve)  (current truth)         (one tailored resume per iteration)
                              ▲
   state/questions.jsonl ──you answer──▶ edited in place into facts/    style/ shapes how facts are worded
                                  (history/ keeps the audit trail; agents don't read it)
```

| Path | What it is | Who writes it |
|---|---|---|
| `inventory/` | Raw material: your original resume, project docs, feature docs, Slack/Notion exports, brain dumps. `index.md` lists each item. | You add files; agents read them and tick `mined` in the index. **Never edited by agents.** |
| `facts/` | The approved, current-only truth. `profile.md` (header, positioning, target roles, never-claim) plus one file per employer. A resume claim must trace to a fact here. A file starting with `_` is not facts: `_candidates.md` is an unreviewed queue, and `_work-map.md` is a rough map of the kinds of work in your sources (what you're proudest of, what to ignore) that only steers where to look first. | Agents propose; **you approve**. Written only through the `record-decision` and `add-source` skills. |
| `state/` | Records with a lifecycle, written only by the `workspace_state.py` tool (`tools/workspace_state.py`): `questions.jsonl` has every question the agents have asked you, with its status (open, answered, skipped for one job, moot), which jobs need it and how urgently, and your exact words once answered. **The one place a question's text and status live.** You never edit it; you answer in chat. | `workspace_state.py`, called by the `record-decision` skill. |
| `history/` | The audit trail: your words, dated, one file per month. **Not working memory and not read by agents by default**; searched only when you ask "why does it say X?". | Agents append (through `record-decision`). Never rewritten. |
| `style/` | How true things get written: framing, grammar, section specs, banned phrases. Each part ends with **Your overrides**, which win. `style/phrases.md` may also hold a confidential name as a `block` row, so the build catches it; keep this workspace private. | Agents add overrides when you correct a draft. |

## What an agent loads
Always: this README, `facts/` (the profile and every employer file), `style/`, the open questions (`workspace_state.py list`), and the current application's `state.json`. On request only: `history/`, `inventory/`, and older versions. Keep each employer file under about 300 lines (split by initiative past that, into a subfolder: `facts/<employer>/<initiative>.md`, each with its own Summary) and start it with a short **Summary** an agent can skim before opening the detail. Each Summary carries a hash of its file's Facts section (`**Summary (facts hash 3fa9c1):**`). `record-decision` edits only the specific fact line and never the Summary; at the start of each tailoring run a **preflight** (`tools/facts_preflight.py`) lists the Summaries whose hash no longer matches, the agent regenerates each from the fact lines only, and the script stamps the new hash. So summaries refresh once per resume, not once per decision, and a stale one can't slip through unnoticed.

## Precedence when files disagree
`facts/` > `style/` (style shapes wording, never facts) > wording in earlier resumes. Facts are edited in place, so there is only one current version of each; each carries short inline provenance, like `(Jordan, 2026-12-17, ab-tests)`: who, when, and the topic of the `history/` entry. A previous resume is a wording and ordering model only; nothing on it counts as approved until it traces to `facts/`.

## Questions
One list, `state/questions.jsonl`, read and written through `workspace_state.py` only. Everything the user sees about it (the ranked "answer these" list, counts, what is answered) is generated into the workspace's `NEXT.md`; nothing copies a question's text or status.
- **A question belongs to the jobs that need it**, each with its own rank, so a new posting reuses what you already answered and only asks what it makes relevant (`workspace_state.py need`).
- **A question that is only about one job** (relocation, salary, "which of these two framings do you prefer") is a *decision* record for that job; answering it logs an `application:` entry, not a fact.
- **Skipping** is per job. **Partly answered** closes the record and opens a new one for the rest. **Moot** means your own change removed the reason to ask.

## Round close-out (what every iteration writes back)
| What happened | Where it goes |
|---|---|
| You answered with a new fact | `workspace_state.py answer` (your words are kept on the question) → edit the fact into `facts/<employer>.md` in place with inline provenance → one `history/` entry that points to the question and lists what changed |
| You didn't answer | the question stays open; `NEXT.md` keeps showing it |
| The answer only matters for this job | `workspace_state.py answer` on the decision record + a tagged `history/` entry, not `facts/` |
| You corrected wording | an entry in **Your overrides** in the matching `style/` file |
| You submitted | `workspace_state.py submit`: that version is frozen; later tailoring runs can pick it as a starting point |

## Starting points
There is no separate "base resume". When you tailor a new resume, the agent picks the closest *submitted* application (from each application's `state.json`) as a wording and ordering model, or, if there is none yet, drafts from `facts/` and your original resume in `inventory/`.
