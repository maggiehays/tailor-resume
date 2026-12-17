# Grammar: tense, person, punctuation

Rules G1-G9. Each is a switch: **on** by default unless marked otherwise. To change one, add an override at the bottom
naming its id, e.g. `G3 off: no Oxford comma`, and mark the default rule `[OFF]` in place. A switch applies to every resume and letter
unless the override says otherwise.

**G1. Tense** `[switch]`. Past tense for finished work. Present tense only for ongoing duties in the current role ("Owns the
dashboard"), what a product does, and current metrics. Future: "set for Q4". No "-ing" openers. Never mix tenses in one bullet.
BAD: "Leading the migration to dbt". GOOD: "Led the migration to dbt".

**G2. No first person on the resume** `[switch]`. No "I", "my" or "our"; letters and long-form answers stay first person.
BAD: "Grew my team's dashboard usage". GOOD: "Grew dashboard usage across the growth team".

**G3. Oxford comma** `[switch]`. In every list of 3 or more, including "&" lists ("SQL, Python, & dbt"); not in pairs.

**G4. One sentence per bullet; outcome as a trailing clause** `[switch]`. Pattern: **Label:** past-tense action, outcome
as a trailing clause (", cutting...", "; live at..."). No standalone outcome sentence.
BAD: "Shipped retries. Recovered $1.4M." GOOD: "Shipped smart retries with two engineers, recovering $1.4M a year."

**G5. Numbers.** Numerals for all counts ("3 weeks", "40 interviews"); "~" for approximations; $, %, K, M as in the
source; ranges with an en dash ("33–36%"); one format for the same kind of number everywhere.

**G6. One term per thing.** Pick one name for each product, team, metric and tool and use it on every line (tagline,
summary, bullets, skills). BAD: "chatbot" in one bullet and "assistant" in the next for the same thing.

**G7. Labels** (the bold lead-in of an bullet). Title Case, 2-5 words, name the initiative or outcome, tell
the story when skimmed alone, and don't echo the bullet's own wording. BAD: "Pricing:" GOOD: "Usage-Based Pricing:".

**G8. Verbs.** A strong, plain verb that says what you did (ran, built, found, moved, cut, shipped). Avoid vague
verbs ("helped", "assisted", "worked on", "leveraged", "spearheaded") unless your sources say exactly that.

**G9. Dates.** "Month YYYY – Present" (or "Mon YYYY") in one format; en dash between dates; only dates on the dates line.

## Your overrides
(Newest first. Example: `2026-01-05 G3 off: "I never use the Oxford comma."`)
