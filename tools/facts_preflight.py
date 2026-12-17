"""Find employer-file Summaries that are stale, and stamp them once refreshed.

usage: python facts_preflight.py <workspace>             list facts/*.md whose Summary hash is missing or differs
       python facts_preflight.py <workspace> --stamp <file>   write the current hash into <file>'s Summary line

Each facts/<employer>.md has a Summary line stamped with a short hash of its "## Facts" section:
    **Summary (facts hash 3fa9c1):** three lines an agent can skim ...
The hash is a content hash of the Facts section with whitespace normalized (not a modification time, so sync tools that touch
timestamps cause no false alarms). Only record-decision edits facts, and it never touches the Summary; this script finds the
Summaries that no longer match their facts, the agent rewrites them from the fact lines only, then runs --stamp.
Covers every .md file anywhere under sources/facts/ (subfolders included, e.g. facts/acme/ingestion.md), except any path with a part
starting with "_". A file is covered if it has a "## Facts" section or already has a Summary line (so profile.md can opt in by
adding one); for the latter, the hash is of the whole file minus its Summary line. Always exits 0; the output is the list."""
import hashlib, pathlib, re, sys

SUMMARY = re.compile(r'\*\*Summary(?: \(facts hash:? ([^)]*)\))?:\*\*')

def facts_hash(text):
    m = re.search(r'(?ms)^## Facts\s*\n(.*?)(?=^## |\Z)', text)
    body = m.group(1) if m else (None if not SUMMARY.search(text) else re.sub(r'(?m)^.*\*\*Summary[^\n]*\n?', '', text))
    if body is None: return None
    return hashlib.sha1(re.sub(r'\s+', ' ', body).strip().encode()).hexdigest()[:6]

def facts_dir(ws): return pathlib.Path(ws).expanduser().resolve() / 'sources' / 'facts'

def employer_files(ws):
    d = facts_dir(ws)
    return sorted(f for f in d.rglob('*.md')
                  if not any(part.startswith('_') for part in f.relative_to(d).parts) and facts_hash(f.read_text()) is not None)

def check(ws):
    out = []
    for f in employer_files(ws):
        t = f.read_text(); cur = facts_hash(t); m = SUMMARY.search(t)
        if not m: out.append(f'NO SUMMARY   {f.relative_to(facts_dir(ws))}: add a Summary line, then run --stamp (current hash {cur})')
        elif (m.group(1) or '').strip() != cur:
            stored = (m.group(1) or '').strip() or 'none'
            out.append(f'STALE        {f.relative_to(facts_dir(ws))}: stored hash {stored}, facts hash {cur}')
    return out

def stamp(ws, name):
    d = facts_dir(ws); f = d / name
    if not f.exists():   # accept a bare file name when it is unique under facts/
        hits = [x for x in d.rglob(pathlib.Path(name).name) if not any(p.startswith('_') for p in x.relative_to(d).parts)]
        if len(hits) != 1: sys.exit(f'{name}: {len(hits)} matches under facts/; give the path relative to facts/')
        f = hits[0]
    t = f.read_text(); cur = facts_hash(t)
    if cur is None: sys.exit(f'{f.name} has no "## Facts" section or Summary line')
    if not SUMMARY.search(t): sys.exit(f'{f.name} has no **Summary:** line to stamp')
    f.write_text(SUMMARY.sub(f'**Summary (facts hash {cur}):**', t, count=1))
    print(f'stamped {f.relative_to(d)} with facts hash {cur}')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    if '--stamp' in a:
        stamp(a[0], a[a.index('--stamp') + 1])
    else:
        res = check(a[0])
        print('\n'.join(res) if res else 'all Summaries match their facts')
