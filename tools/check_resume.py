"""ATS / AI-screening check for a rendered resume PDF.

usage: python check_resume.py <resume.pdf> <resume.md> [keywords.txt] [--max-pages N]
Reports: page count, content lines missing from the extracted text (in order), letter-spaced
words (e.g. "S K I L L S", which screeners can't read), links, and keyword coverage
(one keyword or phrase per line in keywords.txt; '#' comments allowed).
"""
import os, re, sys, logging, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitconfig
logging.disable(logging.WARNING)
from pdfminer.high_level import extract_text
from pdfminer.pdfpage import PDFPage

args = sys.argv[1:]
cfg = kitconfig.load(os.path.dirname(os.path.abspath(args[1])))
max_pages = cfg['max_pages']
if '--max-pages' in args:
    i = args.index('--max-pages'); max_pages = int(args[i + 1]); del args[i:i + 2]
pdf, content = args[0], args[1]
kwfile = args[2] if len(args) > 2 else None
norm = lambda s: re.sub(r'\s+', ' ', s).replace('­', '').strip()
text = norm(extract_text(pdf))
flat = text.replace('- ', '-')  # words that wrap at their own hyphen

with open(pdf, 'rb') as f:
    pages = sum(1 for _ in PDFPage.get_pages(f))
print(f'pages: {pages}' + (f'  ✗ over the {max_pages}-page limit' if pages > max_pages else '  ✓'))
if pages < max_pages: print(f'   note: {pages} of {max_pages} pages used')

md = re.sub(r'(?m)^>.*\n?', '', re.sub(r'\A---\n.*?\n---\n', '', open(content).read(), flags=re.S))
missing = []
for line in md.splitlines():
    line = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', line)  # [text](url) → text
    l = re.sub(r'^[-#]+\s*|\*\*|^\s+', '', line).strip()
    l = re.sub(r'\*([^*]+)\*', r'\1', l)  # *italic* is styling, not text
    if not l or l.startswith('Resume content') or l == 'Header' or re.match(r'^(Name|Tagline|Contact):', l): continue
    for part in re.split(r' · |: ', l):
        p = norm(part.strip(' .'))
        lo = p.lower()
        if len(p) > 3 and lo not in text.lower() and lo not in flat.lower(): missing.append(p[:80])
print(f'content fragments missing from extracted text: {len(missing)}' + ('  ✓' if not missing else ''))
# Bullet labels: catch broken or truncated bold headers (e.g. "**re:**").
bad = [m.group(1) for m in re.finditer(r'(?m)^- \*\*([^*\[]+?):\*\*', md)
       ]
bad = [b for b in bad if b not in ('Name', 'Tagline', 'Contact') and (len(b.strip()) < 2 or not b.strip()[0].isupper())]
print(f'suspicious bullet labels: {len(bad)}' + ('  ✓' if not bad else ''))
for b in bad: print('   ✗', b)
# Phrase decisions: phrases you rejected or your sources don't support (sources/style/phrases.md).
# block = must fix; warn = re-read the row's context, then rewrite or note why it's kept in this version's changes.md.
# Scope column: "all", or comma-separated tags matched against the application folder name and the
# role-type tag in resume.md's front matter (e.g. "role-type: product").
ws = cfg['workspace']
pd = ws / 'sources' / 'style' / 'phrases.md' if ws else None
if pd and pd.exists():
    _d = pathlib.Path(os.path.abspath(content)).parent   # applications/<app>/vN/resume.md -> scope by <app>
    folder = (_d.parent.name if re.fullmatch(r'v\d+', _d.name) else _d.name).lower()
    fm = re.match(r'\A---\n(.*?)\n---\n', open(content).read(), flags=re.S)
    rt = re.search(r'(?m)^role-type:\s*(.+)$', fm.group(1)).group(1).strip().lower() if fm and re.search(r'(?m)^role-type:', fm.group(1)) else ''
    block, warn = [], []
    for ln in open(pd):
        if not ln.startswith('| `'): continue
        cells = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', ln.strip())[1:-1]]
        pat, level, scope, why = cells[0].strip('`'), cells[1], cells[2].lower(), cells[4]
        tags = [t.strip() for t in scope.split(',')]
        if 'all' not in tags and not any(t and (t in folder or t == rt) for t in tags): continue
        if re.fullmatch(pat, '', flags=re.I) or re.search(pat, '', flags=re.I):
            print(f'   ⚠ phrases.md pattern matches an empty string, skipped (fix the row): {pat}'); continue
        for m in re.finditer(pat, md, flags=re.I | re.M):
            (block if level == 'block' else warn).append(f'   "{m.group(0)}": {why[:110]}…')
    print(f'phrase decisions: {len(block)} block, {len(warn)} warn' + ('  ✓' if not block and not warn else ''))
    for h in block: print('   ✗' + h[2:])
    for h in warn: print('   ⚠' + h[2:])

# Redundancy. HARD-ish inside one employer entry (the same accomplishment, number or outcome in two experience
# bullets); informational across the document (summary/tagline/skills may overlap experience, but should rephrase).
# Similar work at different employers is fine and never flagged.
def _words(x): return re.findall(r"[a-z0-9%$.+-]+", x.lower())
def _shingles(x, n): w = _words(x); return {' '.join(w[i:i+n]) for i in range(len(w) - n + 1)}
_STOP = set('and the for with that from this into over than then their they were was has have had who all new per'.split())
exp = re.search(r'(?ms)^## Experience\s*$(.*?)(?=^## |\Z)', md)
red_warn = []
if exp:
    for entry in re.split(r'(?m)^### ', exp.group(1))[1:]:
        who = entry.splitlines()[0].strip()
        bl = [(re.match(r'^- \*\*(.+?):\*\*', ln).group(1) if re.match(r'^- \*\*(.+?):\*\*', ln) else ln[:30], ln) for ln in entry.splitlines() if ln.startswith('- ')]
        nums = {}
        for lab, ln in bl:
            for n in set(re.findall(r'[$~]?\d[\d,.]*[%KMBx+]*', re.sub(r'\*\*.+?:\*\*', '', ln))):
                if len(n) >= 3 and not re.fullmatch(r'(19|20)\d\d', n): nums.setdefault(n, []).append(lab)
        for n, labs in nums.items():
            if len(labs) > 1: red_warn.append(f'{who}: "{n}" appears in {len(labs)} bullets ({"; ".join(labs)}): the same outcome twice?')
        seen = {}
        for lab, ln in bl:
            body = re.sub(r'\*\*.+?:\*\*', '', ln)
            for sh in _shingles(body, 5):
                if len({w for w in sh.split() if w not in _STOP and not re.fullmatch(r'(19|20)\d\d', w)}) >= 4: seen.setdefault(sh, set()).add(lab)
        pairs = {}
        for sh, labs in seen.items():
            if len(labs) > 1: pairs.setdefault(tuple(sorted(labs)), sh)
        for labs, sh in pairs.items(): red_warn.append(f'{who}: bullets "{labs[0]}" and "{labs[1]}" share the phrase "{sh}"')
print(f'redundancy within employer entries: {len(red_warn)} warn' + ('  ✓' if not red_warn else ''))
for r in red_warn: print('   ⚠', r)
top = re.search(r'\*\*Tagline:\*\*\s*(.+)', md); summ = re.search(r'(?ms)^## Summary\s*$(.*?)(?=^## |\Z)', md); skl = re.search(r'(?ms)^## Skills\s*$(.*?)(?=^## |\Z)', md)
front = ' '.join(x.group(1) if x.lastindex else '' for x in (top, summ, skl) if x)
if exp and front:
    ov = sorted(_shingles(front, 7) & _shingles(exp.group(1), 7))
    print(f'text copied between tagline/summary/skills and experience: {len(ov)}' + ('  ✓' if not ov else '  (info: fine to overlap in meaning; rephrase rather than copy)'))
    for o in ov[:3]: print('   -', o)

# Body type size: Chrome silently shrinks the whole page if any line can't wrap. Flag it.
from collections import Counter
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTTextContainer, LTChar
sizes = Counter(round(ch.size, 1) for pg in extract_pages(pdf, page_numbers=[0]) for el in pg if isinstance(el, LTTextContainer)
                for ln in el for ch in ln if isinstance(ch, LTChar))
body = sizes.most_common(1)[0][0] if sizes else 0
print(f'body text size: {body}pt' + ('  ✓' if body >= cfg['min_body_pt'] else '  ✗ page was shrunk to fit; look for a line that cannot wrap (a long URL or unbroken string)'))

# Clickable links: every [text](url) in resume.md should be a live link annotation in the PDF.
want = set(re.findall(r'\]\((https?://[^)\s]+)\)', md))
got = set()
from pdfminer.pdftypes import resolve1
with open(pdf, 'rb') as f:
    for pg in PDFPage.get_pages(f):
        for a in resolve1(pg.annots) or []:
            act = resolve1(resolve1(a).get('A')) or {}
            uri = resolve1(act.get('URI')) if act else None
            if uri: got.add(uri.decode() if isinstance(uri, bytes) else uri)
lost = sorted(want - got)
print(f'links: {len(want & got)}/{len(want)} content links clickable in PDF' + ('  ✓' if not lost else ''))
for u in lost: print('   ✗', u)
for m in missing[:15]: print('   -', m)

spaced = re.findall(r'\b(?:[A-Za-z] ){3,}[A-Za-z]\b', text)
print('letter-spaced words:', spaced[:5] or 'none ✓')

# Orphans: a wrapped line holding only 1–2 words (e.g. "sources.", "dbt PRs.") wastes a line and looks
# unfinished. Skips headings (ALL CAPS), the name, date lines and contact/title lines.
from pdfminer.layout import LTTextLine
orphans, bottoms, fills = [], [], []
for pno, pg in enumerate(extract_pages(pdf), 1):
    lines = [ln for el in pg if isinstance(el, LTTextContainer) for ln in el if isinstance(ln, LTTextLine)]
    if lines:
        bottoms.append((pno, round(min(ln.y0 for ln in lines) - pg.y0)))
        fills.append((pno, round(100 * (max(ln.y1 for ln in lines) - min(ln.y0 for ln in lines)) / (pg.y1 - pg.y0 - 72))))
    for ln in lines:
        t = ln.get_text().strip()
        if (t and len(t.split()) <= 2 and not t.isupper() and not re.search(r'[·–@]|\d{4}|linkedin|\.com', t)
                and not (pno == 1 and ln.y0 > pg.y1 - 120)):
            orphans.append(f'p{pno}: "{t}"')
print(f'orphan lines: {len(orphans)}' + ('  ✓' if not orphans else ''))
def _where(o):  # name the resume.md line whose text ends with the orphaned words
    t = norm(o.split('"')[1]).rstrip('.').lower()
    for ln in md.splitlines():
        flat_ln = norm(re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', re.sub(r'\*\*', '', ln))).rstrip('.').lower()
        if flat_ln.endswith(t) and len(flat_ln) > len(t) + 20:
            lab = re.sub(r'^[-#\s]+', '', ln)[:40]
            return f'   (in: {lab.strip()}...; shorten that line by a word or two, or reword so the last line fills out)'
    return ''
for o in orphans: print('   ✗', o + _where(o))
# ATS readability (2026-10-29): Type3 fonts (Chrome's output for variable web fonts) and out-of-order text
# streams made a job-application form import jumble every role. Check font types, then read the PDF the way simple
# ATS extractors do (pypdf, content-stream order) and confirm labels/headers come out in resume.md order.
try:
    import pymupdf, pypdf
    doc = pymupdf.open(pdf)
    ftypes = sorted({f[2] for p in doc for f in p.get_fonts(full=True)})
    print('fonts: ' + ', '.join(ftypes) + ('  ✗ Type3 text is unreadable to many ATS parsers (use the local static fonts)' if 'Type3' in ftypes else '  ✓'))
    stream = '\n'.join(pg.extract_text() for pg in pypdf.PdfReader(pdf).pages)
    keys = []
    for ln in md.splitlines():
        m = (re.match(r'^### (.+?) · ', ln) or re.match(r'^#### ([^:]+):', ln) or re.match(r'^- \*\*([^*\[]+?):\*\*', ln))
        if m and m.group(1) not in ('Name', 'Tagline', 'Contact'): keys.append(norm(m.group(1)))
    last, bad_order = -1, []
    for k in keys:
        pos = stream.find(k, last + 1)
        if pos < 0:
            if stream.find(k) >= 0: bad_order.append(k)
            continue
        last = pos
    lig = sorted({c for c in stream if 0xFB00 <= ord(c) <= 0xFB06})
    print('ligature glyphs: ' + ('none ✓' if not lig else ' '.join(lig) + '  ✗ ATS reads these as odd characters ("Staﬀ"); keep ligatures off in the template'))
    print(f'reading order (ATS-style extract): {len(keys) - len(bad_order)}/{len(keys)} in order' + ('  ✓' if not bad_order else ''))
    for k in bad_order: print('   ✗ out of order:', k)
except ImportError:
    print('fonts / reading order: skipped (pip install pymupdf pypdf into tools/.venv)')
# Page fill: distance from the last text line to the page bottom. Pages before the last should end near the
# bottom margin; a much larger value means a bullet jumped to the next page and left a gap.
tag = re.search(r'\*\*Tagline:\*\*\s*(.+)', md)
if tag and pages:
    tg = norm(tag.group(1)); one = False
    for el in next(extract_pages(pdf, page_numbers=[0])):
        for ln in (el if isinstance(el, LTTextContainer) else []):
            if isinstance(ln, LTTextLine):
                lt = norm(ln.get_text())
                if tg[:20] in lt and tg[-15:] in lt: one = True
    print('tagline on one line: ' + ('✓' if one else '✗ it wraps; shorten it'))
print('page fill: ' + ', '.join(f'p{p} ~{f}%' for p, f in fills) + ('  (last page is light: room for one more strong bullet, or leave it)' if fills and fills[-1][1] < 65 and len(fills) == 1 else ''))
print('page bottoms (pt above page edge): ' + ', '.join(f'p{p} {b}' for p, b in bottoms))

if kwfile:
    kws = [k.strip() for k in open(kwfile) if k.strip() and not k.startswith('#')]
    low = text.lower()
    hit = [k for k in kws if k.lower() in low]
    print(f'keywords: {len(hit)}/{len(kws)} present  (a miss is fine when no source supports the term; never add one just to raise this)')
    print('   present: ' + ', '.join(hit))
    for k in kws:
        if k not in hit: print('   ✗', k)
