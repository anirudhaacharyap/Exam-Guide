# Joins cns/draft/parts/unit-1-*.html into cns/draft/unit-1.html, replacing @@fig:name@@ with the SVG from fig-name.svg.
import glob, os, re
base = os.path.join(os.path.dirname(__file__), '..', 'draft')
parts = sorted(glob.glob(os.path.join(base, 'parts', 'unit-1-*.html')))
out = ''.join(open(p, encoding='utf-8').read() + '\n' for p in parts)
out = re.sub(r'@@fig:([a-z-]+)@@', lambda m: open(os.path.join(base, 'parts', f'u1fig-{m.group(1)}.svg'), encoding='utf-8').read(), out)
open(os.path.join(base, 'unit-1.html'), 'w', encoding='utf-8').write(out)
print('joined', len(parts), 'parts,', len(out), 'bytes')
