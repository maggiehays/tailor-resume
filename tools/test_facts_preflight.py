"""Check that facts_preflight flags exactly the file whose facts changed, and stops flagging it after a restamp.
usage: python tools/test_facts_preflight.py"""
import pathlib, re, shutil, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import facts_preflight as fp
src = pathlib.Path(__file__).resolve().parent.parent / 'examples' / 'jordan-ames'
with tempfile.TemporaryDirectory() as td:
    ws = pathlib.Path(td) / 'ws'; shutil.copytree(src / 'sources', ws / 'sources')
    facts = ws / 'sources' / 'facts'
    assert fp.check(ws) == [], fp.check(ws)                                  # the shipped example is fully stamped
    for f in facts.glob('*.md'): f.write_text(f.read_text() + '\n\n')   # whitespace-only change
    assert fp.check(ws) == [], 'trailing whitespace must not flag'
    t = facts / 'tallyfield.md'
    t.write_text(t.read_text().replace('Used by 3,000+', 'Used by 3,500+'))   # one real fact change
    flagged = fp.check(ws)
    assert len(flagged) == 1 and 'tallyfield.md' in flagged[0] and flagged[0].startswith('STALE'), flagged
    fp.stamp(ws, 'tallyfield.md')
    assert fp.check(ws) == [], fp.check(ws)
    (facts / '_candidates.md').write_text('# queue\n## Facts\n- x\n')           # underscore files are skipped
    (facts / 'new-co.md').write_text('# X\n**Summary (facts hash: none yet):** s\n## Facts\n- a\n')
    assert [x.split()[0] for x in fp.check(ws)] == ['STALE'] and 'new-co.md' in fp.check(ws)[0]
    # subfolders are covered, and profile.md can opt in with a Summary line
    (facts / 'acme').mkdir(); (facts / 'acme' / 'ingestion.md').write_text('# X\n**Summary (facts hash: none yet):** s\n## Facts\n- a\n')
    flagged = fp.check(ws); assert any('acme/ingestion.md' in l for l in flagged), flagged
    fp.stamp(ws, 'acme/ingestion.md'); assert not any('acme/ingestion.md' in l for l in fp.check(ws))
    pr = facts / 'profile.md'; assert not any('profile.md' in l for l in fp.check(ws))     # no Summary: not covered
    pr.write_text(pr.read_text().replace('## Positioning', '**Summary (facts hash: none yet):** p\n\n## Positioning'))
    assert any('profile.md' in l for l in fp.check(ws)); fp.stamp(ws, 'profile.md'); assert not any('profile.md' in l for l in fp.check(ws))
    pr.write_text(pr.read_text().replace('Austin, TX, USA', 'Boston, MA, USA'))
    assert any('profile.md' in l for l in fp.check(ws)), 'a profile change must flag'
print('facts_preflight tests passed')
