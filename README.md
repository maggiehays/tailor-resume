# tailor-resume

Tailor your resume to every job you apply to without re-explaining yourself every time. You give Claude Code your real material once (old resumes, project docs, notes). For each job posting it drafts a resume (one page by default) from what is true about you, has fresh AI reviewers critique it, asks you about the gaps instead of guessing, and remembers every answer and correction for the next job.

It exists because "ask an AI to rewrite my resume" is great for one round and terrible for the second: it forgets what you corrected, invents numbers, and overstates your role. This kit fixes that.

- **Built from facts you approved.** Every claim on a page traces to a fact you approved, and each fact points to the document or answer it came from. When something is missing, you get a question, not a made-up line. You still read the PDF before you send it; the reviewers lower the risk of a wrong claim, they don't remove it.
- **You teach it once.** Answer its questions, annotate a draft, or say "too wordy" or "never say cross-functional". Each lesson is saved and applies to every later draft and every later job, so you stop repeating yourself.
- **Second opinions on every draft.** A simulated hiring manager, an applicant-tracking-system (ATS) check and a fact-checker review each draft. They are AI too, so they are told to flag overselling and underselling alike, and each round uses a fresh reviewer.
- **A resume that survives the software.** The PDF is one clean column of real text, checked for the things that break resume parsers.

## Quick start

You need Python 3.9+ and [Claude Code](https://claude.com/claude-code), and you should be comfortable pasting a few commands into a terminal (or asking Claude Code to run them for you). Replace `<this repo>` with this repository's URL. Works on macOS, Linux and Windows (Git Bash or WSL).

**1. Install, and create your workspace.** The workspace is a private folder of your own, outside this repo, where your facts, resumes and notes live. The name is yours to pick.

```bash
git clone <this repo> && cd tailor-resume
tools/setup.sh --install-skills      # local Python environment and Chromium (for building PDFs) inside tools/, plus five skills copied into ~/.claude/skills (rerun after a `git pull`)
python3 tools/new_workspace.py ~/resume-workspace
cd ~/resume-workspace && claude
```

**2. Set up (once, a few minutes).** In Claude Code, say `set up my resume kit`. Claude asks what roles you want next and what material you have: your current and older resumes, project plans, performance reviews, blog posts, scratch-pad notes, Slack or Notion exports, anything that shows what you did. Any format works (PDF, Word, text, Markdown, exports); for things that live online, paste the text or export it to a file. A resume and a few documents is enough; thin spots become questions, not filler. If your documents disagree, you are asked only when a job needs the fact in question. Setup asks nothing about wording, style or layout. It learns those from how you react to drafts.

**3. Paste a job link and say `tailor my resume for <link>`.** Claude reads the posting, pulls out the parts of your material that fit, and asks you to approve them as facts. It then asks about gaps one question at a time, drafts, reviews, and hands you the PDF with a short menu of what to do next. Your first job is the longest (in our test runs, about a dozen short exchanges). From then on it only asks about what is new.

Want to look at finished work first? The repo has a [fictional example](examples/jordan-ames) with a full run from posting to PDF ([open the example PDF](examples/jordan-ames/applications/openai-pm-chatgpt-business-growth/v3/Jordan-Ames-Resume-v3.pdf)), including the reviewers' findings.

## From a job posting to a finished resume

```
 ONCE (setup)
┌──────────────────────────────────────────────────────────────────┐
│ YOU    Name the roles you want and drop in your documents        │
└──────────────────────────────────────────────────────────────────┘
 EACH JOB                       │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│ 1  YOU    Paste a job link                                       │
└──────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│ 2  AGENT  Reads the posting, finds the parts of your documents   │
│           that fit, and proposes them as facts                   │
└──────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│ 3  YOU    Approve or fix the facts and answer gap questions      │
│           (one at a time; skipping is fine)                      │
└──────────────────────────────────────────────────────────────────┘
                                │
                                ▼
╔═ AGENT LOOP: runs on its own, no input from you ═════════════════╗
║ 4  AGENT  Drafts the resume                                      ║
║              │                                                   ║
║              ▼                                                   ║
║ 5  AGENT  Fresh reviewers score it (hiring manager, ATS) and     ║
║           fact-check every claim                                 ║
║              │                                                   ║
║              ▼                                                   ║
║ 6  AGENT  Applies every fix that needs nothing from you          ║
║              │                                                   ║
║              └──▶ back to 4 (usually 2 to 3 drafts)              ║
╚══════════════════════════════════════════════════════════════════╝
   The loop stops when nothing you can truthfully claim is left
   unused, or when it needs facts only you have. Scores that stop
   improving are not a reason to keep going.
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│ 7  YOU    Review the PDF, then choose:                           │
│           a) answer questions, comment on the draft, or give     │
│              style feedback ───────────────────────▶ back to 3   │
│           b) send it, then say "I submitted"                     │
└──────────────────────────────────────────────────────────────────┘
                                │
                                ▼
 Version locked. What you taught it (facts, style rules) carries into
 the next job, so the next job's step 3 only asks about what is new.
```

The loop ends when every truthful, relevant thing you could say is already on the page, either because it was in your facts or because the agent asked you for it. It does not chase scores: once the hiring-manager score only moves by fractions, more drafts add nothing, and a draft is capped at about three rounds before it hands back to you. Iteration 1 of your first job is the longest because the kit has to learn your work (step 3). From iteration 2 on, and for every later job, step 3 covers only what is new, so most of the work is the agent loop and you reviewing the PDF.

## Why you can trust what it writes

- **You approve every fact before it can be used.** Facts are short statements of one thing you did, with the document or answer they came from. Where a document says "we", Claude asks what you did specifically. Where two documents disagree about something a job will use, it asks which is right.
- **Your wording wins.** Your own phrasing from your documents and answers is kept, and your edits are never silently reverted.
- **Numbers are never rounded up or strengthened.** A lift measured as relative stays relative; it never becomes percentage points. If a number has no source, it is a question. If a figure is confidential, store the wording you are willing to use ("a large retailer", "a mid-single-digit lift") and it is used exactly as written.
- **A fact-checker reads the draft.** It traces every claim and number back to your facts and marks each as supported, stronger than its source, ambiguous or unsupported. It runs on the first draft and again whenever the claims change.
- **Confidential details stay off the page.** Tell Claude what can't appear. Each employer's facts carry a confidentiality note, and a name you mark as confidential is blocked by the build check.
- **Gaps stay gaps.** Anything not in your facts, including a break between jobs, stays unknown until you say how to describe it.
- **You are the last check.** The reviewers are AI too, so they lower the risk of a wrong or inflated claim but do not remove it. Read the PDF before you send it.

Keeping it from sounding generic is a matter of material and corrections: it writes from your own documents and wording rather than a template of what resumes usually say. Out of the box it ships a deliberately short list of banned filler phrases and a set of writing rules (credit, numbers, no repeating yourself, past tense, no "I" or "my" in bullets, one sentence per bullet). The voice gets better as you correct it, because every correction is added to those rules.

## What you get back

**The resume.** A one-page PDF built from your approved facts and the posting. This is a cropped example of the layout; every name, number and date in it is invented.

![An example generated resume, cropped to a few entries per section; fades show where more of the same continues](docs/building-blocks.png)

**Two scores after every draft, and how to read them.** Both come from fresh AI reviewers that have never seen your earlier drafts. They are a second opinion to act on, not a prediction of the outcome.

- **ATS score (out of 100): "can the software read this, and does it find what it looks for?"** An applicant tracking system is the software most mid-size and large employers use to receive, parse and search applications. Recruiters often filter and rank by the keywords it extracts, and if it cannot read your file (columns, images, odd fonts) your details can come out scrambled or missing. The score is Match (up to 60: how well the posting's key terms and requirements appear in your resume, in context) plus Parseability (up to 40: whether the text extracts cleanly and in the right order). It is a simulation using a fixed formula, not any vendor's real system. Use it as a check, not a target: a keyword you cannot truthfully claim is never added to lift the score. Small startups may not run an ATS at all; the Parseability half still helps, and a human reads the same page.
- **Hiring-manager score (out of 10): "would I interview this person for this role, and what do I doubt?"** The reviewer plays the person who makes the first call on whether you move forward. It reads the resume in about ten seconds against what the posting means, not just the words it uses, and checks the choices the writer made: which of your facts lead, in what order, and how each is explained. It also flags what it cannot verify and where the writing oversells or undersells. Its rough scale: 9-10 interview right away, 7-8 interview, 5-6 recruiter screen only, under 5 no. It is not calibrated against real hiring outcomes and it is the same kind of model that wrote the draft, so read the reasons more than the number:

> **Interview: yes for a recruiter screen, not a fast track. 5.5/10 against this posting.** ... No test, holdout, or stop/scale decision anywhere. The posting says "distinguish incremental growth from activity that would have happened anyway". I cannot tell whether +18% and 41% to 63% were measured against anything. This caps the score.

The reasons usually point at facts only you can supply, which is how the score improves honestly. Fresh reviewers each round also means small moves (a few ATS points, half a point of the 10) are noise. Look for bigger or repeated gains. The ATS reviewer also lists the keywords it found and missed:

> **Score: 84/100** = Match 46/60 + Parseability 38/40. Keywords: 11/20 present. Absent: acquisition, experimentation, cohort, strategy, go-to-market ...

**What the reviewers catch.** Two real findings from the fictional example run:

> **Pricing bullet (fact-checker):** credited Jordan with the revenue model, which Finance owned. Reworded so Jordan owns the proposal and rollout, with Finance on the model.
> **Health-score bullet (hiring-manager reviewer):** "usage-based" appears in no source. Removed.

**A progress page across all your jobs.** For each job it links the PDF, shows both scores with the previous round's in parentheses, says how many of the posting's requirements your facts back, and lists the questions that would help most, best first. Nothing is invented to fill the gaps.

## Teaching it once

After every draft you get the same short menu. Pick whichever is easiest; you never have to edit a settings file.

1. **Review the resume.** Open the PDF.
2. **Answer questions.** Say "ask me" and it asks one at a time, the most valuable first. Each answer becomes a fact for this job and every later one. "Skip" or "no idea" is a fine answer, and nothing is guessed.
3. **Annotate the draft** (optional). Add a comment right under a bullet, or edit the text directly, then say "apply my comments". Your edits become the next version and each fix is remembered.
4. **Give feedback on style and framing**, in plain words ("too wordy", "never say cross-functional", "lead with outcomes"). Claude asks whether it applies to every future resume or only this job, and a newer correction replaces an older one it conflicts with (Claude tells you). Everything it learns is saved as readable text you can open, edit or delete later (see Workspace layout).
5. **Address the reviewers' feedback without more input from you.** One more round that applies every fix needing nothing from you, then a fresh review.
6. **Pause this job and start another.**

When you have sent an application, tell Claude. That version is locked, and it becomes the wording model for similar jobs, so your two tracks (say, marketing ops and revenue ops) don't blur.

## Out of the box, and what you can change

| | Out of the box | What you can change |
|---|---|---|
| **Layout** | One clean single-column page of real text (two if you set it, common past about ten years), with fixed typefaces (Source Sans and Source Serif) chosen because applicant-tracking parsers read them reliably. | Page limit (1 or 2), page size, accent color, density, bullet style, heading rules, how a group of related bullets is labelled, contact icons. Typefaces and the single column are not settings. |
| **Content** | Summary, skills, experience, education, in an order and length guided by your target role. | What each section is for, its order and its length, by telling Claude. Grouping bullets under labels is optional; a flat list is fine. |
| **Writing** | Rules for credit, numbers, redundancy, tense, person, punctuation, plus a short banned-phrase list. | Every rule can be turned off, reworded or added to by telling Claude what you want, and your corrections become your own overrides, which win. |
| **Checks** | Page count, shrunk text, orphan lines, unreadable fonts, reading order, links, banned phrases, keyword coverage. | Page limit and minimum body size. |
| **Reviewers** | Hiring manager, ATS screener and fact-checker, fresh each round. | You decide how many rounds, and which feedback to accept. |

## The skills

You mostly talk to Claude in plain language; these are the skills it uses.

| Skill | Say | What it does |
|---|---|---|
| `resume-kit-setup` | "set up my resume kit" | Creates your workspace, asks what roles you want, and guides you to gather raw material; nothing is checked or written as fact yet |
| `tailor-resume` | "tailor my resume for <link>" | Reads the posting, picks the parts of your material that fit, asks about gaps, drafts, reviews, iterates in versions, builds the PDF |
| `add-source` | "map my sources", "add this doc" | Turns raw material into approved facts, either for one job or as a skim of everything when you have no job yet |
| `apply-comments` | "apply my comments" | Turns your edits and comments into the next version, and each into a durable rule or fact |
| `record-decision` | "remember this: ..." | The only writer of your facts and style: saves an answer, correction or decision where every later draft will find it |

## Workspace layout

Where things live, and what to use each for. You can read any of it, but you rarely need to open anything except the PDFs. The folder is created from [`templates/workspace`](templates/workspace) and is yours; it is not part of this repo.

```
~/resume-workspace/               (any path you chose)
├── NEXT.md                       generated progress page: where every job stands, PDF links, your next options (never edit)
├── resume-kit.ini                layout settings: page limit, color, density (see Settings)
├── sources/                      everything Claude knows about you; nothing else counts as truth
│   ├── inventory/                  DROP YOUR MATERIAL HERE: resumes, project docs, notes, exports (+ index.md listing each)
│   ├── facts/                      what you have approved: profile.md (header, target roles, things never to claim) + one file per employer
│   ├── state/                      questions.jsonl: every question asked, its status and your answer (written only by the tool)
│   ├── history/                    audit trail: your words, dated. Open it only to ask "why does it say that?"
│   └── style/                      how things get written; your corrections accumulate here under "Your overrides"
│       ├── 00-checklist.md           the pre-review checklist and where each kind of correction belongs
│       ├── framing.md                credit, numbers, causation, redundancy, ordering
│       ├── grammar.md                tense, first person, Oxford comma, labels, numerals (each rule a switch)
│       ├── sections.md               what each section is for, its order, content and format
│       └── phrases.md                phrases you rejected; the build check flags or blocks them
└── applications/<company-role>/    one folder per job
    ├── posting/                  the job text, keywords and the lens used to read it
    ├── v1/, v2/ ...              each draft: resume.md (edit or comment here), the PDF to send, a short changes.md, findings.jsonl (what reviewers found and what happened to each); never edited once reviewed
    └── state.json                versions, scores, the posting's requirements and which version you submitted (written by the tool)
```

Everything flows in one direction. `inventory/` is your dumping ground: put anything in. `facts/` is where the agent publishes verifiable accomplishments that you have approved. Any number of resumes can draw on a fact later, and each draft adjusts tone, emphasis and word choice to its job while keeping the fact's meaning intact, and has to pass the ATS check and the simulated hiring manager's read of fit against the posting. A question you answer is edited into its fact in place, so facts hold the current truth only, and the exchange behind it is kept in `history/`. There is no separate "base resume": a new application starts from your closest submitted one, or from your facts and original resume if there is none. [`sources/README.md`](templates/workspace/sources/README.md) explains the pieces in more depth, including which file wins when two disagree.

## Settings (`resume-kit.ini`)

| Key | Default | Meaning |
|---|---|---|
| `max_pages` | 1 | Page limit. 1 is standard under about 10 years of experience; many people with more choose 2. |
| `layout` | auto | `compact` (1 page, about 450-550 words), `roomy` (2 pages), or `auto` to follow `max_pages`. |
| `accent_color` | #0a4170 | Name, headings, rules. |
| `page_size` | Letter | `Letter` or `A4`. |
| `min_body_pt` | 9.5 | The check fails if the browser shrinks body text below this. |
| `experience_type_style` | tinted | Experience type line: `tinted` (shaded bar), `plain` (bold only), `rule` (left accent bar). |
| `bullet_marker` | dot | Bullets: `dot`, `dash`, `none`. |
| `heading_rule` | yes | Line under section headings. |
| `contact_icons` | yes | Small icons in the contact line. |

## Build tools (you rarely run these by hand)

```bash
tools/.venv/bin/python tools/make_resume.py <path/to/resume.md> [pdf-name]       # build + check (Windows: tools/.venv/Scripts/python)
tools/.venv/bin/python tools/pdf_text.py <file.pdf>                             # text as a parser sees it
tools/.venv/bin/python tools/new_workspace.py <folder>                          # blank workspace
tools/.venv/bin/python tools/history_append.py <workspace> --topic ... --tag ...   # the skills use this to write history entries
tools/.venv/bin/python tools/workspace_state.py -h                              # questions, versions, findings and the progress page: the only writer of state (the skills call it)
tools/.venv/bin/python tools/facts_preflight.py <workspace>                     # which employer-file Summaries are stale (the tailoring skill runs this)
```

The check prints pass/fail lines for pages, missing text, phrase decisions, body size, links, orphans, fonts, reading order and keywords. Fonts are static local files (Source Sans 3 and Source Serif 4, SIL Open Font License; see `tools/fonts/`); variable web fonts print as Type3 in Chrome, which many applicant-tracking systems can't read.

## Privacy

Your material lives only in your workspace. The kit adds no upload step. Claude reads the files the way it reads any file in a Claude Code session, so treat them as you would anything else you share with Claude. `sources/` can hold details you may not want public (customer names, internal numbers): keep your workspace out of any public repo, and mark names that must never appear so the build blocks them.

## Status and license

Early version. Code, prompts and templates: [MIT](LICENSE). The bundled fonts (Source Sans 3 and Source Serif 4, by Adobe) keep their own SIL Open Font License; the license texts are in `tools/fonts/`.
