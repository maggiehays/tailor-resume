"""Build a resume (Option A layout: classic single column) from a content .md file.

usage: python3 build_resume.py <resume.md> <out.html>
Then render: node render.mjs <out.html>  → PDF + page PNGs; check with check_resume.py.

Content format (see sources/style/sections.md):
  ## Header      - **Tagline:** …   - **Contact:** a · b · c   (emails / domains become links)
  Inline links anywhere: [text](https://…). Use them for talks, writing and PRs so the PDF has working URLs.
  ## Summary     one paragraph
  ## Skills      - **Group:** item | item
  ## Experience  ### Title · Company / **Dates** / optional scope paragraph / - bullets (optional **Label:**)
                 optional experience types inside an employer entry: #### Type name: one-line description, then its bullets
  any other ## section (e.g. Speaking & Writing, Education): - **Title** · meta · meta
Lines starting with '>' are notes and are ignored.
"""
import html, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import kitconfig

here = pathlib.Path(__file__).parent
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
md = re.sub(r'(?m)^>.*\n?', '', re.sub(r'\A---\n.*?\n---\n', '', src.read_text(), flags=re.S))

def esc(t): return html.escape(t, quote=False)
def links(t): return re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a class="lnk" href="\2">\1</a>', t)
def inline(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(t))
    return links(re.sub(r'(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])', r'<em>\1</em>', t))
def sections():
    out = {}
    for m in re.finditer(r'(?ms)^## (.+?)\n(.*?)(?=^## |\Z)', md):
        out[m.group(1).strip()] = m.group(2).strip()
    return out
def bullets(block): return [l[2:].strip() for l in block.splitlines() if l.startswith('- ')]

cfg = kitconfig.load(src.parent)
S = sections()
hdr = {re.match(r'\*\*(.+?):\*\*', b).group(1): b.split(':**', 1)[1].strip() for b in bullets(S['Header'])}

# Inline SVG icons (no text, aria-hidden), so screeners still read plain contact text.
_SVG = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{}</svg>'
ICONS = {
    'email': _SVG.format('<rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 7l9 6 9-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'),
    'web': _SVG.format('<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z" fill="none" stroke="currentColor" stroke-width="2"/>'),
    'linkedin': _SVG.format('<rect x="2" y="2" width="20" height="20" rx="3" fill="currentColor"/><path d="M7 10v7M7 7v.01M11 17v-4.2c0-1.6 1-2.8 2.5-2.8S16 11.2 16 12.8V17M11 10v7" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/>'),
    'github': _SVG.format('<path d="M12 2a10 10 0 00-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.5-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.6 2.4 1.1 3 .9.1-.7.4-1.1.6-1.4-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.3.1-2.7 0 0 .8-.3 2.8 1a9.6 9.6 0 015 0c1.9-1.3 2.8-1 2.8-1 .5 1.4.2 2.4.1 2.7.6.7 1 1.6 1 2.7 0 3.9-2.3 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0012 2z" fill="currentColor"/>'),
    'location': _SVG.format('<path d="M12 22s7-6.2 7-12a7 7 0 10-14 0c0 5.8 7 12 7 12z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="12" cy="10" r="2.5" fill="none" stroke="currentColor" stroke-width="2"/>'),
}
ICONS_ = {k: '' for k in ICONS} if cfg['contact_icons'] == 'no' else ICONS
def contact_item(x):
    if '@' in x: return f'{ICONS_["email"]}<a href="mailto:{x}">{esc(x)}</a>'
    if x.startswith('linkedin.com'): return f'{ICONS_["linkedin"]}<a href="https://{x}">{esc(x)}</a>'
    if x.startswith('github.com'): return f'{ICONS_["github"]}<a href="https://{x}">{esc(x)}</a>'
    if re.match(r'^[\w-]+(\.[\w-]+)+(/\S*)?$', x):
        return f'{ICONS_["web"]}<a href="https://{x}">{esc(x)}</a>'
    return f'{ICONS_["location"]}{esc(x)}'
contact = '<span class="sep"> · </span>'.join(f'<span class="ci">{contact_item(x.strip())}</span>' for x in hdr['Contact'].split(' · '))

body = [f'''<header class="name-block">
  <h1>{esc(hdr["Name"])}</h1>
  <div class="tagline">{esc(hdr["Tagline"])}</div>
  <div class="contact">{contact}</div>
</header>
''']

if 'Summary' in S:
    paras = ''.join(f'\n  <p>{inline(p)}</p>' for p in re.split(r'\n\s*\n', S['Summary']) if p.strip())
    body.append(f'<section class="sec-summary">\n  <h2>Summary</h2>{paras}\n</section>\n')

if 'Skills' in S:
    rows = []
    for b in bullets(S['Skills']):
        k, v = b.split(':**', 1)
        items = ' | '.join(f'<span class="kw">{links(esc(i.strip()))}</span>' for i in v.split('|'))
        rows.append(f'    <p class="group"><strong class="label">{esc(k.strip("*"))}:</strong> <span class="items">{items}</span></p>')
    body.append('<section>\n  <h2>Skills</h2>\n  <div class="skills">\n' + '\n'.join(rows) + '\n  </div>\n</section>\n')

if 'Experience' in S:
    roles = re.split(r'(?m)^### ', S['Experience'])[1:]
    arts = []
    for r in roles:
        lines = r.strip('\n').split('\n')
        title, company = [x.strip() for x in lines[0].split(' · ', 1)]
        dates = lines[1].strip().strip('*')
        rest = '\n'.join(lines[2:]).strip()
        # Optional experience types: "#### Type name: one-line description" followed by bullets
        parts = re.split(r'(?m)^#### ', rest)
        head, groups = parts[0], parts[1:]
        hl = head.split('\n'); k = next((i for i, l in enumerate(hl) if l.startswith('- ')), len(hl))   # text before the first bullet is the scope line, with or without a blank line
        scope = [c.strip() for c in re.split(r'\n\s*\n', '\n'.join(hl[:k])) if c.strip()]
        sc = ''.join(f'\n    <p class="scope">{inline(p)}</p>' for p in scope)
        def ul(block): return '\n    <ul>' + ''.join(f'\n      <li>{inline(b)}</li>' for b in bullets(block)) + '\n    </ul>'
        body_html = ul(head) if bullets(head) else ''
        for g in groups:
            gl = g.split('\n', 1)
            t, _, d = gl[0].partition(':')
            desc = f' <span class="exp-type-desc">{inline(d.strip())}</span>' if d.strip() else ''
            colon = ':' if desc else ''
            body_html += f'\n    <p class="exp-type"><strong>{inline(t.strip())}{colon}</strong>{desc}</p>' + ul(gl[1] if len(gl) > 1 else '')
        arts.append(f'''  <article class="employer-entry">
    <div class="role-line">
      <h3>{esc(title)}<span class="sep"> · </span><span class="company">{esc(company)}</span></h3>
      <span class="dates">{esc(dates)}</span>
    </div>{sc}{body_html}
  </article>''')
    body.append('<section>\n  <h2>Experience</h2>\n\n' + '\n\n'.join(arts) + '\n</section>\n')

back = []
for name, block in S.items():
    if name in ('Header', 'Summary', 'Skills', 'Experience'): continue
    ents = []
    for b in bullets(block):
        m = re.match(r'\*\*(.+?)\*\*\s*(.*)', b)
        t, meta = (m.group(1), m.group(2)) if m else (b, '')
        meta = f' <span class="meta">{inline(meta)}</span>' if meta else ''
        ents.append(f'      <p class="entry"><strong>{links(esc(t))}</strong>{meta}</p>')
    slug = re.sub(r'[^a-z]+', '-', name.lower()).strip('-')
    back.append(f'  <section class="sec-{slug}">\n    <h2>{esc(name)}</h2>\n    <div class="entries">\n' + '\n'.join(ents) + '\n    </div>\n  </section>')
if back:
    body.append('<div class="back">\n' + '\n'.join(back) + '\n</div>\n')

head = (here / 'template-head.html').read_text().replace('__FONT_DIR__', (here / 'fonts').resolve().as_uri())
for k, val in kitconfig.tokens(cfg, esc(hdr['Name']) + ' · ' + os.environ.get('DOC_TITLE', 'Resume')).items():
    head = head.replace(f'__{k}__', val)
# Optional per-resume layout overrides: style.css next to resume.md (or in its application folder), or RESUME_STYLE=<path.css>.
style = pathlib.Path(os.environ['RESUME_STYLE']) if os.environ.get('RESUME_STYLE') else next((c for c in (src.parent / 'style.css', src.parent.parent / 'style.css') if c.exists()), src.parent / 'style.css')
if style.exists():
    head = head.replace('</head>', f'<style>/* {style.name} */\n{style.read_text()}</style>\n</head>')
out.write_text(head + '<body>\n\n' + '\n'.join(body) + '\n</body>\n</html>\n')
print('built', out)
