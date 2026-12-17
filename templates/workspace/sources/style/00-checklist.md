# Style guide: read me first

Four small files; each ends with **Your overrides**, which always win over the default rules above them.

| File | What it settles | Read it when |
|---|---|---|
| `framing.md` | HOW to frame true things: credit, numbers, causation, redundancy, ordering (rules F1-F14) | drafting or reviewing any bullet |
| `grammar.md` | Verb tense, first person, Oxford comma, labels, numerals (rules G1-G9; each is a switch) | every line, every draft |
| `sections.md` | The vocabulary, and for each section of the resume: purpose, content, order, length, format (Header through Cover letter) | deciding where something goes or how a section is laid out |
| `phrases.md` | Specific phrases you rejected; the build check flags them | automatically, at build |

**Which file does a correction belong in?**
- `framing.md`: *what* you claim and how: credit, numbers, causation, redundancy, ordering, what to include.
- `grammar.md`: *word-level* style: tense, person, punctuation, labels, terms, numerals, dates.
- `sections.md`: *what a section or its sub-unit is for, how it is organized, named, ordered or formatted* (including how
  experience types and skill groups are named and clustered).
A correction about a specific phrase also gets a row in `phrases.md`.

**Overrides format** (all parts): `- YYYY-MM-DD **<rule id or topic>:** "<your words>" <the rule in one line>. BAD: ... GOOD: ...`
Turning a switch off: `- YYYY-MM-DD **G3 off:** "<your words>" <what to do instead>.` and mark the default rule `[OFF]`
in place (e.g. `**G3. Oxford comma** [switch] [OFF: see overrides]`) so nobody reading only the defaults is misled.
Changing a switch or rule applies to the current application's next version; frozen
(submitted) applications are never touched.

Facts come only from `facts/`. These files govern how to say true things, never what to claim.
Rule ids are stable (notes and reviews cite them). A rule marked `[switch]` is on by default; an override can turn it off.

## Pre-review checklist (run every line on every draft)
1. Every fact and number traces to `facts/`; nothing is stronger than its source. [F1, F2, F3]
2. Credit is exact: strong verbs for what you owned, partners credited for what they owned, nothing hedged away. [F1, F14]
3. Build check: 0 block, every warn rewritten or explained in the version's `changes.md`.
4. Tagline and summary lead with what you do and mirror the posting's meaning, not its jargon. [F4; Header and Summary in sections.md]
5. Each bullet is one win, one sentence: bold label, past-tense action, outcome as a trailing clause. [F6, G1, G4]
6. No two bullets in the same employer entry cover the same accomplishment or outcome. [F5]
7. Skills are grouped by what you do, most relevant first, only hands-on tools. [F8; Skills in sections.md]
8. Experience types (if any) each have a clear theme, ordered strongest-for-this-posting first; no experience type forced where the work doesn't cluster. [Experience in sections.md]
9. Terms are consistent: one name per thing everywhere. [G6]
10. No filler, posting-speak, or telegraphic asides. [F13]
11. Your own wording survives every trim; no reviewer cut strips an explicit ask. [Your overrides]
12. The page is full only with sourced content; a light page is fine, padding is not. [Experience in sections.md]

## How to edit in context (every revision, every agent)
Before changing any line, read the whole employer entry (or section) it sits in, and find every place the same fact
already appears. After the change, re-read the entry: the new line must not repeat a neighbor, and the neighbors must not
now contradict it. In-place edits that ignore the surrounding page are the main source of redundancy across rounds.

## Your overrides
(Newest first. Only for checklist-level changes, such as a new checkable line; rule changes go in the part they belong to.)
