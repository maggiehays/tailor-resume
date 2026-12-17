---
name: resume-kit-setup
description: |
  Set up a new resume workspace: create the folder from the blank template, ask what roles the user wants next, and
  guide them to gather the raw material (past resumes, project docs, posts, notes) into it. No resume is written and no
  facts are checked during setup. Triggers on: "set up my resume kit", "start my resume workspace", "/resume-kit-setup".
user-invocable: true
---

# Set up a resume kit

Repo: `{{REPO_DIR}}` · tools: `{{TOOLS_DIR}}` · python: `{{PYTHON}}`.
Setup only prepares the environment for the first resume. It is short and plain: the user has no picture yet of how the kit
works, so ask only what they can answer from their own life. **Do not ask about:** numbers or definitions, conflicts between
documents, who did what, confidential items, banned or favorite words, grammar, tone, layout or page count. Those are
handled later: facts are checked when sources are mined (`add-source`), and wording and layout preferences are learned from
how the user reacts to drafts (their edits and complaints, saved by `record-decision`), never by a questionnaire.
Never fill a gap with a guess, and never write a fact during setup.

## Steps
If the user's message already answers a step (location, target roles, files), use it and don't ask again.
1. **Where.** First look: if the current folder (or a parent) already holds `resume-kit.ini`, that **is** the workspace: use it, never create a second one, and skip the location question. If it is empty and not inside the repo, propose it as the place. Otherwise, if the user has not said where, ask where the workspace should live (suggest `~/resume-workspace`; it must not
   be inside the repo). Create it: `{{PYTHON}} {{TOOLS_DIR}}/new_workspace.py <folder>`, then work inside it. Tool output is easy to miss, so say in your own message, in bold, that the workspace was created and where.
   Read `sources/README.md` so you know what each file is for.
2. **Roles.** Ask one question: "What kinds of roles are you looking for next? A few titles and the kind of company are
   plenty." Record the answer in `facts/profile.md` under target roles through `record-decision` (tag `new-fact`).
3. **Raw material.** This is the real work of setup. Tell them, in a few lines, that the kit writes only from their own
   documents and words, so the more of these they hand over, the better the first resume will be, and that more can be added
   any time. Show them where to put things (`sources/inventory/`) and suggest, as a plain list, what to look for:
   - their current resume, and older ones (any format: PDF, Word, pasted text)
   - LinkedIn profile text
   - project plans, specs, launch or feature docs, retros
   - performance reviews, kudos, promotion write-ups
   - blog posts, talks, newsletters, public write-ups
   - scratch pad notes, brain dumps, interview prep, job-search notes
   - exports of Slack, Notion or docs threads about their work

   Ask: "What do you have, and where is it?" Accept anything, including "just my resume". For each file they give, copy it into
   `sources/inventory/`, add a row to `inventory/index.md` (what it is, role and dates it covers; leave Confidential as
   "unknown"), and for a PDF read it with `{{PYTHON}} {{TOOLS_DIR}}/pdf_text.py <file>`. Replace the template's example row with
   the real file names. Name the original resume `original-resume.<ext>`. If they have no resume at all, record "no resume provided"
   through `record-decision` (a `new-fact` history entry); the first tailoring run will interview them for facts instead. A file they name in their message is handed over too: index it the same way. You may skim a file's first lines to describe it in the index, but record no facts from it here.
4. **Header details.** Read name, email, links and city from the resume and write them to `facts/profile.md` (Header) through
   `record-decision` with provenance `(source: inventory/<file>)` (for the history entry pass `--source inventory/<file>` instead of `--words`). Anything the resume doesn't list (a website, a GitHub link) is written as "none on the resume". Ask for them only if no resume was given. Do not read
   them back for confirmation: they appear on the first resume, where the user will see them.
5. **Hand off.** Short, in this order, and without jargon:
   1. *Your kit is set up:* where the workspace is, the roles they want, the header details found (name, email, links, city), and the
      files now in `sources/inventory/` (names only).
   2. *What happens next, in two sentences:* the kit writes only from "facts", each one thing they did, written once with the
      document it came from. For example, the resume line "Owned email reporting for 40+ campaigns monthly" becomes the fact
      "Reports on about 40 email campaigns a month (source: original-resume.txt)". Resumes are built only from facts, so nothing
      is made up.
   3. *Ask one question:* "Do you have a job you're ready to apply for? If so, paste the link. I'll read your documents with that
      job in mind, pick out the parts that fit, and draft your resume." Mention the other option on a separate line: "No job yet?
      Say **map my sources** and I'll skim everything, show you the kinds of work in there, and ask which you're proudest of and
      which to ignore."
   Do not mention conflicts or number disagreements between documents, and do not explain how skills work.
   If they paste a job link, run `tailor-resume`; its step 1b mines only what that job needs.

## Rules
- Facts only from the user's words and their own documents, and only through `add-source` or `record-decision`.
- Nothing is invented, rounded or inferred: if a resume omits something, it stays unknown.
- Never publish or upload `sources/`. Keep the workspace out of any public repo.
