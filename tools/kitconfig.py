"""Shared settings for every tool. Reads resume-kit.ini from the workspace (the folder holding sources/ and
applications/), found by walking up from the file you're building. Missing file or key = the default below."""
import pathlib, re

DEFAULTS = {
    'max_pages': '1',          # page limit for resumes: 1 (default) or 2
    'layout': 'auto',          # auto = compact for 1 page, roomy for 2; or force compact / roomy
    'accent_color': '#0a4170', # headings, name, links underline
    'page_size': 'Letter',     # Letter or A4
    'min_body_pt': '9.5',      # the check fails if the browser shrinks body text below this
    'experience_type_style': 'tinted',   # experience type line: tinted (shaded bar), plain (bold only) or rule (left accent bar)
    'bullet_marker': 'dot',    # dot, dash or none
    'heading_rule': 'yes',     # yes = line under section headings
    'contact_icons': 'yes',    # yes = small icons in the contact line
}

# Spacing presets. compact fits ~1 page of 450-550 words; roomy suits 2 pages.
LAYOUTS = {
    'compact': dict(margin='0.5in 0.6in 0.5in 0.6in', line_height='1.3', section_gap='9pt', role_gap='9pt',
                    ul_top='3pt', li_gap='2.5pt', type_gap='6pt', body_pt='10pt'),
    'roomy':   dict(margin='0.55in 0.7in 0.55in 0.7in', line_height='1.36', section_gap='11pt', role_gap='13pt',
                    ul_top='5pt', li_gap='4pt', type_gap='10pt', body_pt='10pt'),
}

def find_workspace(start):
    p = pathlib.Path(start).resolve()
    for d in [p, *p.parents]:
        if (d / 'resume-kit.ini').exists() or (d / 'sources').is_dir():
            return d
    return None

def load(start='.'):
    cfg = dict(DEFAULTS)
    ws = find_workspace(start)
    ini = ws / 'resume-kit.ini' if ws else None
    if ini and ini.exists():
        for ln in ini.read_text().splitlines():
            m = re.match(r'\s*([a-z_]+)\s*=\s*(.*)$', ln)
            if m:  # a trailing "  # comment" is dropped; a colour like #0a4170 is kept
                cfg[m.group(1)] = re.sub(r'\s+#(\s.*)?$', '', m.group(2)).strip()
    cfg['max_pages'] = int(cfg['max_pages'])
    cfg['min_body_pt'] = float(cfg['min_body_pt'])
    if cfg['layout'] == 'auto':
        cfg['layout'] = 'compact' if cfg['max_pages'] == 1 else 'roomy'
    cfg['workspace'] = ws
    return cfg

TYPE_STYLES = {
    'tinted': '.exp-type { position: relative; isolation: isolate; padding: 2pt 6pt; }\n'
              '  .exp-type::before { content: ""; position: absolute; inset: 0; background: #edf1f5; border-radius: 2pt; z-index: -1; }',
    'plain':  '.exp-type { padding: 2pt 0; }',
    'rule':   '.exp-type { padding: 1pt 0 1pt 6pt; border-left: 2.5pt solid var(--accent); }',
}
BULLETS = {
    'dot':  ('13pt', 'li::before { content: ""; position: absolute; left: 3pt; top: 0.58em; width: 3.2pt; height: 3.2pt; border-radius: 50%; background: var(--muted); }'),
    'dash': ('13pt', 'li::before { content: "\u2013"; position: absolute; left: 2pt; top: 0; color: var(--muted); }'),
    'none': ('0pt', 'li::before { content: none; }'),
}

def tokens(cfg, title):
    """Every __TOKEN__ in template-head.html, from the settings (layout preset + levers)."""
    lay = LAYOUTS[cfg['layout']]
    indent, bullet_css = BULLETS.get(cfg['bullet_marker'], BULLETS['dot'])
    tok = {'TITLE': title, 'ACCENT': cfg['accent_color'], 'PAGE_SIZE': cfg['page_size'],
           'TYPE_STYLE': TYPE_STYLES.get(cfg['experience_type_style'], TYPE_STYLES['tinted']),
           'BULLET_STYLE': bullet_css, 'LI_INDENT': indent,
           'H2_RULE': '0.75pt solid var(--accent)' if cfg['heading_rule'] != 'no' else 'none'}
    tok.update({k.upper(): v for k, v in lay.items()})
    return tok
