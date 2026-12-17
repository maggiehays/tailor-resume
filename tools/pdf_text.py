"""Print a PDF's text the way a parser extracts it (reading order, no layout).
usage: python tools/pdf_text.py <file.pdf>"""
import sys, fitz
for page in fitz.open(sys.argv[1]):
    print(page.get_text())
