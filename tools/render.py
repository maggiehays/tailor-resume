"""Render an HTML file to PDF (Chromium via Playwright) plus one PNG preview per page (PyMuPDF).
usage: python render.py <file.html>   -> <file>.pdf and <file>-p1.png, -p2.png ...   (prints the page count)
Needs: pip install playwright pymupdf && playwright install chromium   (tools/setup.sh does this)."""
import pathlib, sys
from playwright.sync_api import sync_playwright
import fitz

src = pathlib.Path(sys.argv[1]).resolve()
base = src.with_suffix('')
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto(src.as_uri(), wait_until='networkidle')
    pg.pdf(path=str(base) + '.pdf', format='Letter' if 'Letter' in src.read_text()[:4000] else 'A4',
           print_background=True, prefer_css_page_size=True)
    b.close()
doc = fitz.open(str(base) + '.pdf')
for i, page in enumerate(doc, 1):
    page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4)).save(f'{base}-p{i}.png')
print(f'{base.name}.pdf pages: {len(doc)}')
