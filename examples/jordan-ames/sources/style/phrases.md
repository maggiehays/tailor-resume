# Phrase decisions
The check reads the tables below and flags matches in a resume's resume.md. Each row is one line that starts with a pipe and a backtick, with exactly 7 cells: Pattern (a Python regex), Level (block or warn), Scope (all, or comma-separated tags matched against the application folder name and the `role-type:` front-matter tag), Decided, Context (why), Say instead, Lift if.
Inside a pattern, `\|` means OR. Matching is case-insensitive and multi-line (`^`/`$` anchor each line), against the resume text without `>` comment lines (headings such as `#### Type name:` lines are included, so you can ban a heading pattern). Never write a pattern that can match an empty string.

| Pattern | Level | Scope | Decided | Context | Say instead | Lift if |
|---|---|---|---|---|---|---|
| `#1 (billing\|payments) (platform\|product)` | block | all | 2026-01-05 | No source backs a ranking claim, and a skeptical reader will challenge it. | Name the real scale: "used by 3,000+ small businesses". | A dated third-party ranking is added to approved-sources |
| `results-driven\|passionate about\|team player` | warn | all | 2026-01-05 | Generic filler that says nothing a bullet doesn't show. | Cut it, or replace it with the specific thing. | — |
| `ninja\|rockstar\|guru` | block | all | 2026-01-05 | Reads as posting-speak, not a person. | Say what you did. | — |
