# Sections: names, purpose, content, format

One vocabulary for the whole project: docs, templates, prompts and the build tool all use these names.

## Vocabulary

| Name | What it is | In `resume.md` |
|---|---|---|
| **Header** | Name, tagline, contact line | `## Header` with `- **Name:**`, `- **Tagline:**`, `- **Contact:**` |
| **Summary** | 2-3 sentences under the header | `## Summary` |
| **Skills** | The skills section | `## Skills` |
| **Skill group** | A bold name, a colon, then skills | `- **Group name:** skill \| skill \| skill` |
| **Skill** | One competency or tool inside a skill group | between the `\|` separators |
| **Experience** | The work-history section | `## Experience` |
| **Employer entry** | One employer: its role line plus everything under it | `### Job Title · Employer` |
| **Role line** | Title, employer, and dates (a promotion goes in the title) | the `###` line plus the dates line `**Mon YYYY – Present**` |
| **Experience type** | An optional themed cluster inside an employer entry: type name, colon, one-line description | `#### Type name: one-line description` |
| **Bullet** | One accomplishment: a bold label plus a bullet point | `- **Label:** copy` |
| **Bullet label** | The bold lead-in that names the initiative or outcome | `**Label:**` |
| **Bullet point** | The one sentence after the label: what you did, with whom, the outcome last | text after the label |
| **Education** | Degrees and schools | `## Education` |
| **Extra section** | Optional: Speaking & Writing, Projects, Open Source, Certifications | `## <Name>` with `- **Title** · meta` lines |

A complete employer entry, in the exact syntax (the scope line is plain text on its own line under the dates; `*italic*` and `**bold**` work inline):

```
### Senior Analyst · Acme Corp
**Jun 2020 – Present**
E-commerce retailer with about 2M customers; owns reporting for the email program.
#### Email program: reporting and tests
- **Weekly dashboard:** Built a Looker dashboard that six marketers use each week to pick the next send.
- **Subject-line tests:** Ran six A/B tests, lifting open rate from 21% to 25% on the best one.
```
(No `####` line means the bullets sit directly under the scope line. `examples/jordan-ames/applications/*/v3/resume.md` is a full one-page resume.)

Lines starting with `>` are notes and never reach the PDF. Optional front matter (`role-type: product`) scopes phrase rules.

## Header
**Purpose:** in ten seconds, who you are, what you do, and how to reach you.
**Content:** Name; a tagline that says what you build or run (not a category like "data infrastructure"), mirrors the target
role's meaning, and fits on one line; a contact line (email, site, LinkedIn or GitHub, city).
**Format (fixed):** name in the accent color; tagline bold on one line (the check fails if it wraps); contact line with small icons.
**Configurable:** `accent_color`, `contact_icons`. Write the tagline last.

## Summary
**Purpose:** frame the experience below for this reader: who you are, how you work, what you are known for.
**Content:** 2-3 sentences; no first person; lead with scope and years; one sentence on how you work; optionally a short,
human closing line. It may overlap the bullets in meaning, but rephrase instead of copying exact strings. Don't list employers.
**Format (fixed):** plain paragraph(s) under the heading.

## Skills
**Purpose:** let a screener and a skimmer confirm the match in five seconds.
**Content:** 3-5 skill groups named for what you do (Product, Analytics, Tools), not tool categories nobody searches.
2-8 skills per group, only hands-on ones (F8). Mirror the posting's terms where true.
**Order:** groups and skills most relevant to this posting first, least relevant last.
**Format (fixed):** group name bold, then a colon; skills separated by a pipe (`|`); one skill group per line; a long line wraps
with a hanging indent, and never starts a wrapped line with a pipe.

## Experience
**Purpose:** prove the claims above with specific work. Everything on the page traces to a source.
**Order:** employer entries newest first. Inside an entry, the strongest evidence for *this posting* first. That is why the same
resume can legitimately look different from one application to the next: relevance changes the order of experience types and bullets,
and which bullets are included, never the facts.

**Employer entry** (role line, then optional scope line, then bullets or experience types).
- *Role line:* title · employer on the left, dates right-aligned; the title stays as in `facts/<employer>.md`.
- *Scope line* (optional, italic): one line of context when the employer isn't obvious, or the team and its customers.

**How to organize the bullets inside an employer entry** (judgment, not a rule enforced by the build):
- *Few bullets, or one role with unrelated accomplishments:* a flat list of bullets. Any length is fine, up to a
  page's worth, when the work doesn't cluster into themes. Don't invent experience types to fill a template.
- *Work that clusters:* use experience types. Cluster by whatever is truest for you: product area, role in sequence, major
  initiative, customer type. Pick one organizing principle per employer entry and use it for every experience type.
- *Order of experience types:* strongest for this posting first. *Bullet order within an experience type:* tell the story (F12).
- *Experience type content:* a type name, a colon, and a one-line description of the theme (not a claim): "Self-Serve Growth: Get small
  businesses from signup to a paid, active account".

**Bullet:** `**Label:** copy` (G4, G7). One accomplishment, one sentence, the outcome as a trailing clause. No two
bullets in the same employer entry tell the same story (F5).
**Length:** a full one-page resume holds about 450-550 words (9-11 two-line bullets plus skills); two pages, about double.
If your sources run out, leave the page light; never pad (F10).
**Format (fixed):** bold label, then copy; hanging indent; dates right-aligned in the role line.
**Configurable:** `experience_type_style` (tinted | plain | rule), `bullet_marker` (dot | dash | none), `layout` (compact | roomy), `max_pages`.

## Education
**Purpose:** credentials, briefly.
**Content:** degree, school, year; add honors only if sourced. Newest first.
**Format (fixed):** `- **Degree** · School · Year`, slightly smaller type.

## Extra sections (Speaking & Writing, Projects, Open Source, Certifications)
**Purpose:** proof of range or craft that doesn't fit an employer entry; include only if it helps this posting.
**Content:** one line each: `- **Title** · venue · year`. Links as `[text](https://...)` so the PDF has working URLs.
**Format (fixed):** same style as Education; links underlined in the accent color.

## Cover letter (when asked for or required)
**Purpose:** say why this role and you, in your own voice. Not the resume restated.
**Content:** one page, first person; open with fit, then one or two stories from approved facts, then a warm close; no
claims the sources lack; reuse your own phrases (quoted in `facts/` and your style overrides).
**Format (fixed):** one page, header matches the resume.

## Your overrides
(Newest first: date, your words, and what changed; format in `00-checklist.md`. These win over everything above. Visual overrides that are settings go in
`resume-kit.ini`; one-application layout tweaks go in that application's `style.css`.)
