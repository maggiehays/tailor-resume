"""One command: resume.md -> resume.html -> named PDF (+ page previews in .preview/) -> screening check.
usage: python tools/make_resume.py <path/to/resume.md> [pdf-name]
  Typically applications/<company-role>/v2/resume.md. Everything is written next to the resume.md.
  keywords: applications/<company-role>/posting/keywords.txt (or a keywords.txt beside the resume.md), if present
  pdf-name: defaults to <First>-<Last>-Resume-<vN>.pdf (the version folder's name), else <First>-<Last>-Resume.pdf"""
import pathlib, re, subprocess, sys, shutil
T = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]).resolve()
if SRC.is_dir() or SRC.suffix != '.md':
    sys.exit('usage: make_resume.py <path/to/resume.md> [pdf-name]  (give the resume.md file, not a folder)')
D = SRC.parent
md = SRC.read_text()
m = re.search(r'\*\*Name:\*\*\s*(.+)', md)
who = re.sub(r'\s+', '-', m.group(1).strip()) if m else 'Resume'
ver = D.name if re.fullmatch(r'v\d+', D.name) else ''
name = sys.argv[2] if len(sys.argv) > 2 else f'{who}-Resume' + (f'-{ver}' if ver else '') + '.pdf'
py = sys.executable
run = lambda *a: subprocess.run([py, *map(str, a)], check=True)
html = D / 'resume.html'
run(T / 'build_resume.py', SRC, html)
run(T / 'render.py', html)
shutil.move(D / 'resume.pdf', D / name)
prev = D / '.preview'; prev.mkdir(exist_ok=True)
for f in prev.glob('resume-p*.png'): f.unlink()
for f in D.glob('resume-p*.png'): shutil.move(f, prev / f.name)
kwf = [k for k in (D.parent / 'posting' / 'keywords.txt', D / 'keywords.txt') if k.exists()][:1]
run(T / 'check_resume.py', D / name, SRC, *kwf)
# Snapshot what was just built: apply-comments diffs the user's edits against this.
shutil.copy(SRC, prev / 'resume.built.md')
print(f'-> {D / name}   (previews: {prev}/)')
