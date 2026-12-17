# Phrase decisions
The check reads the tables below and flags matches in a resume's resume.md. Each row is one line that starts with a pipe and a backtick, with exactly 7 cells: Pattern (a Python regex), Level (block or warn), Scope (all, or comma-separated tags matched against the application folder name and the `role-type:` front-matter tag), Decided, Context (why), Say instead, Lift if.
Inside a pattern, `\|` means OR. Matching is case-insensitive and multi-line (`^`/`$` anchor each line), against the resume text without `>` comment lines (headings such as `#### Type name:` lines are included, so you can ban a heading pattern). Never write a pattern that can match an empty string.

| Pattern | Level | Scope | Decided | Context | Say instead | Lift if |
|---|---|---|---|---|---|---|
| `ninja\|rockstar\|guru` | block | all | starter | Posting-speak that reads as filler, not a person. | Say what you did. | — |
| `results-driven\|team player\|passionate about` | warn | all | starter | Generic claims a bullet doesn't prove. | Cut it or replace with the specific thing. | — |
