"""Create a new resume workspace from the blank template.
usage: python tools/new_workspace.py <destination-folder>
Refuses to touch a folder that already holds sources/."""
import os, pathlib, shutil, sys

dest = pathlib.Path(sys.argv[1]).expanduser().resolve()
src = pathlib.Path(__file__).resolve().parent.parent / 'templates' / 'workspace'
if (dest / 'sources').exists():
    sys.exit(f'{dest} already has a workspace; pick an empty folder.')
shutil.copytree(src, dest, dirs_exist_ok=True)
(dest / 'sources' / 'inventory').mkdir(exist_ok=True)

color = (sys.stdout.isatty() or os.environ.get('FORCE_COLOR')) and not os.environ.get('NO_COLOR')
def style(code, text): return f'\033[{code}m{text}\033[0m' if color else text
bold_green = lambda t: style('1;32', t)
bold = lambda t: style('1', t)

print()
print(bold_green('  ✔ WORKSPACE CREATED'))
print(f'    {dest}')
print()
print(bold('  NEXT STEPS'))
print(f'    1. Open Claude Code in that folder:  cd "{dest}" && claude')
print('       (or tell your running session to work in that folder)')
print('    2. Say:  ' + bold('set up my resume kit'))
print()
