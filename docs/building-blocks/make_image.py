"""Render docs/building-blocks.png from `example-resume.md` (a Jordan Ames resume; every fact is invented), with fade-outs over the last
lines of cropped sections to show "more of the same goes here". No annotations.
usage: tools/.venv/bin/python docs/building-blocks/make_image.py"""
import pathlib, subprocess, sys
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
repo = here.parent.parent
html = here / 'resume.html'
subprocess.run([sys.executable, str(repo / 'tools' / 'build_resume.py'),
                str(here / 'example-resume.md'), str(html)], check=True)

JS = """
() => {
  const q = (s, r=document) => [...r.querySelectorAll(s)];
  const style = document.createElement('style');
  style.textContent = `
    html, body { background: #eef1f4; margin: 0; }
    body { padding: 28px; }
    .page { position: relative; width: 816px; background: #fff; padding: 52px 62px 30px; box-sizing: border-box;
            box-shadow: 0 1px 6px rgba(0,0,0,.18); font-size: 13.3px; line-height: 1.34; }
    .page h1 { font-size: 32px; } .page header .tagline { font-size: 14px; } .page header .contact { font-size: 12.6px; }
    .page h2 { font-size: 13.3px; } .page .role-line h3 { font-size: 14.6px; } .page .dates { font-size: 12.6px; }
    .page .exp-type { font-size: 12.6px; }
    .fade { -webkit-mask-image: linear-gradient(to bottom, #000 0%, rgba(0,0,0,.1) 100%);
            mask-image: linear-gradient(to bottom, #000 0%, rgba(0,0,0,.1) 100%); }
  `;
  document.head.appendChild(style);
  const page = document.createElement('div'); page.className = 'page';
  [...document.body.childNodes].forEach(n => { if (n.tagName !== 'STYLE' && n.tagName !== 'SCRIPT') page.appendChild(n); });
  document.body.appendChild(page);
  const crop = el => el.classList.add('fade');

  // Skills: first two groups.
  const groups = q('.skills .group'); groups.slice(2).forEach(g => g.remove()); crop(groups[1]);
  // Experience: Tallyfield keeps both experience types, the last bullet of each fading out over its two lines; Kestrel Labs keeps two ungrouped bullets, the second fading; Paperlane is cut.
  const entries = q('.employer-entry');
  const tl = q('li', entries[0]); tl.slice(3).forEach(l => l.remove()); crop(tl[2]); crop(tl[1]);
  const kl = q('li', entries[1]); kl.slice(2).forEach(l => l.remove()); crop(kl[1]);
  entries.slice(2).forEach(e => e.remove());
  return true;
}
"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 900, 'height': 900}, device_scale_factor=2)
    pg.goto(html.as_uri(), wait_until='networkidle')
    pg.emulate_media(media='screen')
    pg.evaluate(JS)
    pg.locator('.page').screenshot(path=str(here.parent / 'building-blocks.png'))
    b.close()
html.unlink()
print('wrote', here.parent / 'building-blocks.png')
