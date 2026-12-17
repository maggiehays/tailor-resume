# applications/: one folder per job

Open the newest `vN/` PDF to review a job. `NEXT.md` at the workspace root is generated and tracks where every job stands. This folder holds the work itself.

```
applications/<company-role>/
├── state.json             versions and scores, the posting's requirements (met / partial / missing, each linked to a
│                          question), submitted version. Written only by `workspace_state.py`; you never edit it.
├── posting/               job.md (the posting), keywords.txt, lens.md (how this employer would read you): inputs
├── v1/                    one numbered folder per iteration; a finished version is never edited
│   ├── resume.md            this iteration's resume text (edit it, or leave `> COMMENT:` lines)
│   ├── <Name>-Resume-v1.pdf
│   ├── findings.jsonl       what the reviewers found, with what was done about each (applied / declined / asked)
│   ├── changes.md           a short note on what changed from the previous version and why, in plain words
│   └── cover-letter.md      only if one was asked for
├── v2/ ...                starts as a copy of v1's resume.md, then revised
└── <Name>-Resume-<Company>.pdf   copy of the version you submit, added at hand-off
```

Nothing else is kept per version: no copied requirement tables, no long review essays. The requirements live once in `state.json`; the reviewers' findings live once in `findings.jsonl`; the reviewers' score lives in `state.json`.
