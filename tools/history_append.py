"""Append one entry to sources/history/<YYYY-MM>.md in the standard format (so agents don't hand-format it).

usage: history_append.py <workspace> --topic <slug> --tag <tag> [--words "<their words>" | --source <inventory/file>] [--date YYYY-MM-DD]
         [--changed "<file>|<was>|<now>"]... [--changed-json '{"file":..,"was":..,"now":..}']... [--note "<one line>"]
tag is one of: "answers <question-id>", "application:<name>/v<N>", correction, decision, new-fact.
For a fact read from a document instead of said by the user (new-fact), give --source <inventory/file> instead of --words. For an "answers" tag, leave out --words: the question's record (sources/state/questions.jsonl) already holds the question and the
user's words, and the entry just points to it. Every other tag needs --words.
--changed may repeat (one per file edited); use "(none)" for was when the fact is new. If the old or new text contains a pipe
(a phrase-table regex like `a\\|b`), use --changed-json instead: the text is taken as is, never split. Never put a confidential name in --changed or
--words: write "the vendor" instead. Creates the month file if needed. Prints the heading it wrote."""
import argparse, datetime, pathlib, re, sys
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('ws'); a.add_argument('--topic', required=True); a.add_argument('--tag', required=True)
a.add_argument('--words'); a.add_argument('--source'); a.add_argument('--date'); a.add_argument('--changed', action='append', default=[]); a.add_argument('--note')
a.add_argument('--changed-json', action='append', default=[], dest='changed_json')
x = a.parse_args()
if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', x.topic): sys.exit('topic must be a lowercase-hyphen slug, e.g. ab-tests')
if not re.fullmatch(r'answers q-[\w-]+|application:[\w./-]+|correction|decision|new-fact', x.tag): sys.exit('bad tag: ' + x.tag)
is_answer = x.tag.startswith('answers ')
if not is_answer and not x.words and not (x.source and x.tag == 'new-fact'): sys.exit('--words is required (or --source <inventory/file> for a new-fact read from a document), unless the tag is "answers <question-id>"')
date = x.date or datetime.date.today().isoformat()
d = pathlib.Path(x.ws).expanduser().resolve() / 'sources' / 'history'
if not d.exists(): sys.exit(f'{d} not found: is {x.ws} a resume workspace?')
f = d / f'{date[:7]}.md'
lines = [f'## {date} · {x.topic} · {x.tag}']
lines.append('Their words and the question: ' + x.tag.split()[1] + ' in sources/state/questions.jsonl' if is_answer else ('"' + x.words.strip().strip('"') + '"' if x.words else 'From the document: ' + x.source))
for c in x.changed:
    parts = (c.split('|') + ['', ''])[:3]
    lines.append(f'Changed: {parts[0]}   was: {parts[1] or "(none)"}   now: {parts[2]}')
import json
for c in x.changed_json:
    rec = json.loads(c)
    lines.append(f'Changed: {rec["file"]}   was: {rec.get("was") or "(none)"}   now: {rec["now"]}')
if x.note: lines.append(x.note)
old = f.read_text().rstrip('\n') + '\n\n' if f.exists() else ''
f.write_text(old + '\n'.join(lines) + '\n')
print(lines[0], '->', f.relative_to(d.parent.parent))
