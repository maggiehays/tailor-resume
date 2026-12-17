"""Build a one-page cover letter in the resume's locked layout.

usage: python3 build_cover_letter.py <cover-letter.md> <out.html> [--header <resume.md>]   (then: python3 render.py <out.html>)
Name and contact line come from the resume's Header (default: the resume.md in the same version folder).
The .md is plain paragraphs separated by blank lines. Lines starting with '>' are notes and are ignored.
The header (name, tagline-free contact line with icons) is reused from the resume builder.
"""
import html, pathlib, re, sys, importlib.util
here = pathlib.Path(__file__).parent
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
sys.path.insert(0, str(here))
import kitconfig
args = sys.argv[3:]
cfg = kitconfig.load(src.parent)
hdr_src = pathlib.Path(args[args.index('--header') + 1]) if '--header' in args else src.parent / 'resume.md'
if not hdr_src.exists(): sys.exit(f'no resume to take the name and contact line from: {hdr_src} (put the cover letter beside a resume.md, or pass --header)')
md = re.sub(r'(?m)^>.*\n?', '', re.sub(r'\A---\n.*?\n---\n', '', src.read_text(), flags=re.S)).strip()
paras = [p.strip() for p in re.split(r'\n\s*\n', md) if p.strip()]
def inline(t): return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html.escape(t, quote=False)).replace('\n', '<br>')
# Contact line: same items and icons as the resume header.
contact_src = hdr_src.read_text()
contact = re.search(r'\*\*Contact:\*\*\s*(.+)', contact_src).group(1).strip()
name = re.search(r'\*\*Name:\*\*\s*(.+)', contact_src).group(1).strip()
sys.argv = ['build_resume.py', str(hdr_src), '/dev/null']
ns = {'__file__': str(here / 'build_resume.py')}
code = (here / 'build_resume.py').read_text().split("contact = '<span")[0]
exec(compile(code, 'build_resume', 'exec'), ns)
contact_html = '<span class="sep"> · </span>'.join(f'<span class="ci">{ns["contact_item"](x.strip())}</span>' for x in contact.split(' · '))
head = (here / 'template-head.html').read_text().replace('__FONT_DIR__', (here / 'fonts').resolve().as_uri())
for k, val in kitconfig.tokens(cfg, name + ' · Cover Letter').items():
    head = head.replace(f'__{k}__', val)
head = head.replace('</head>', '<style>.letter p { margin: 0 0 9pt; line-height: 1.45; } .letter { margin-top: 18pt; font-size: 10.5pt; }</style>\n</head>')
body = f'''<header class="name-block">
  <h1>{html.escape(name)}</h1>
  <div class="contact">{contact_html}</div>
</header>
<section class="letter">
''' + '\n'.join(f'  <p>{inline(p)}</p>' for p in paras) + '\n</section>\n'
out.write_text(head + '<body>\n' + body + '</body>\n</html>\n')
print('built', out)
