"""Rebuilds fonts/. Needs fonttools and brotli. SRC holds AveriaLibre-Bold.ttf, AveriaLibre-Regular.ttf and wenkai.ttf (LXGW WenKai Medium).
Run it after adding Chinese wording:  python3 tools/fonts.py SRC"""
import sys, pathlib, re
from fontTools import subset
from fontTools.ttLib import TTFont
SRC = pathlib.Path(sys.argv[1]); root = pathlib.Path(__file__).parent.parent; out = root / 'fonts'; out.mkdir(exist_ok=True)
LAT = ''.join(chr(c) for c in [*range(32, 127), *range(160, 256), 0x2013, 0x2014, 0x2018, 0x2019, 0x201c, 0x201d, 0x2026, 0x2212])
words = ''.join(p.read_text('utf8') for p in [*root.glob('js/*.js'), *root.glob('*.html')]); han = ''.join(sorted(set(re.findall(r'[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]', words)))) + '，。？！：、（）；'
def make(name, chars, to):
    f = TTFont(SRC / name); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga', 'mark', 'ccmp', 'locl', 'tnum', 'lnum']; o.notdef_outline = True; s = subset.Subsetter(o); s.populate(text=chars); s.subset(f); f.flavor = 'woff2'; f.save(out / to); print(to, (out / to).stat().st_size)
make('AveriaLibre-Bold.ttf', LAT, 'averia-bold.woff2'); make('AveriaLibre-Regular.ttf', LAT, 'averia-regular.woff2'); make('wenkai.ttf', han, 'wenkai.woff2')
