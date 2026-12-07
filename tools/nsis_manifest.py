"""Generate an exact-file NSIS uninstall list from a built runtime.
Unknown files added after install are left alone, never recursively deleted.
"""
import argparse
from pathlib import Path
parser = argparse.ArgumentParser()
parser.add_argument('--source-root', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
a = parser.parse_args()
assert (a.source_root / 'blender.exe').is_file(), 'Full runtime not found'
def literal(p):
    s = str(p).replace('\\','/').replace('/', '\\')
    assert '\n' not in s and '\r' not in s
    return s.replace('$', '$$').replace('"', '$\\"')
files = sorted(p.relative_to(a.source_root) for p in a.source_root.rglob('*') if p.is_file())
directories = sorted((p.relative_to(a.source_root) for p in a.source_root.rglob('*') if p.is_dir()), key=lambda p: len(p.parts), reverse=True)
lines = ['; Generated from package contents, do not hand-edit']
lines += ['Delete "$INSTDIR\\' + literal(p) + '"' for p in files]
lines += ['RMDir "$INSTDIR\\' + literal(p) + '"' for p in directories]
a.output.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('NSIS exact-file manifest:', len(files), 'files,', len(directories), 'directories')
