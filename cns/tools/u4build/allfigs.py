import figs1, figs2, figs3
REG = {}
for m in (figs1, figs2, figs3):
    for n in dir(m):
        f = getattr(m, n)
        if callable(f) and n not in ('Svg', 'seq') and not n.startswith('_'):
            REG[n] = f
if __name__ == '__main__':
    import sys
    names = sys.argv[1:] or list(REG)
    html = '<html><body style="font-family:Arial;background:#fff">' + ''.join(f'<h4>{n}</h4><div style="width:900px;border:1px solid #ccc">{REG[n]()}</div>' for n in names) + '</body></html>'
    open('C:/Users/aniru/AppData/Local/Temp/claude/s/192529876437/scratchpad/figs.html', 'w', encoding='utf8').write(html)
