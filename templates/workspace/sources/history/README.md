# history/: the audit trail (agents don't read this)

A dated record of what changed and why, so you can answer "why does this say X, and what exactly did I tell you?". It is **not working memory**: the current truth is in `facts/`, which is edited in place, so agents never load this folder by default. They search it only when you ask where something came from.

One file per month (`2026-12.md`), so no file grows without bound. Newest entry last within a month. Entry format:

`## YYYY-MM-DD · <topic-slug> · <tag>` then your words in quotes (for an answer to a question, a pointer to the question's record instead; see below), then one `Changed:` line per file edited, with the old and new text so a person can undo it by hand.

Tag is `answers <question-id>`, `application:<name>/v<N>` (about one job only, not a fact about you), or `correction` / `decision` / `new-fact`. To find the history of a fact, take the date and topic from its inline provenance (`(Jordan, 2026-12-17, ab-tests)`): the date names the month file, the topic is in the heading.

**Questions and answers live in one place:** `sources/state/questions.jsonl`. Each record keeps the question, its status (open, answered, skipped, moot) and your exact words once answered. So an `answers` entry does not copy them; it points to the record. `tools/history_append.py` writes entries, so nobody formats them by hand.

```
## 2026-12-17 · ab-tests · answers q-2026-12-16-ab-tests
Their words and the question: q-2026-12-16-ab-tests in sources/state/questions.jsonl
Changed: facts/tallyfield.md   was: (none)   now: "Ran one A/B test of pricing page copy; result unknown."
```
