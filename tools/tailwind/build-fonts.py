"""Rebuild local text and icon fonts from pinned npm packages (fonttools + brotli)."""
from pathlib import Path
from html.parser import HTMLParser
from shutil import copyfile
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
MODS = HERE / "node_modules"
INTER = MODS / "@fontsource-variable" / "inter"
SYMBOLS = MODS / "material-symbols"

class Icons(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.names = set()
    def handle_starttag(self, tag, attrs):
        if "material-symbols-outlined" in dict(attrs).get("class", "").split():
            self.active = True
    def handle_data(self, data):
        if self.active and data.strip():
            self.names.add(data.strip())
    def handle_endtag(self, tag):
        self.active = False

parser = Icons()
for page in ("index.html", "about.html", "calisma-profili.html"):
    parser.feed((ROOT / page).read_text("utf-8-sig"))
names = sorted(parser.names)
font = TTFont(SYMBOLS / "material-symbols-outlined.woff2")
cmap = font.getBestCmap()
mapping = {}
for lookup in font["GSUB"].table.LookupList.Lookup:
    for table in lookup.SubTable:
        table = getattr(table, "ExtSubTable", table)
        for first, ligatures in getattr(table, "ligatures", {}).items():
            for name in names:
                if first != cmap[ord(name[0])]:
                    continue
                for ligature in ligatures:
                    if ligature.Component == [cmap[ord(c)] for c in name[1:]]:
                        mapping[name] = ligature.LigGlyph
assert set(names) == set(mapping), (names, mapping)
# Every icon is rendered at the default fill, grade, optical size and weight.
font = instantiateVariableFont(font, {axis.axisTag: axis.defaultValue for axis in font["fvar"].axes}, inplace=True)
options = subset.Options()
options.layout_closure = False
options.layout_features = ["rlig", "rclt", "liga"]
options.flavor = "woff2"
subsetter = subset.Subsetter(options=options)
subsetter.populate(text=" ".join(names), glyphs=list(mapping.values()))
subsetter.subset(font)
font.flavor = "woff2"
font.save(OUT / "material-symbols.woff2")
# Keep Latin and extended Latin A/B coverage (including Turkish).
for subset_name in ("latin", "latin-ext"):
    source = INTER / "files" / f"inter-{subset_name}-wght-normal.woff2"
    font = TTFont(source)
    font = instantiateVariableFont(font, {"wght": (400, 700)}, inplace=True)
    if subset_name == "latin-ext":
        opts = subset.Options()
        opts.flavor = "woff2"
        sub = subset.Subsetter(options=opts)
        sub.populate(unicodes=list(range(0x100, 0x250)) + [0x0304, 0x0308, 0x0329])
        sub.subset(font)
    font.flavor = "woff2"
    font.save(OUT / f"inter-{subset_name}.woff2")
copyfile(INTER / "LICENSE", OUT / "INTER-LICENSE.txt")
copyfile(SYMBOLS / "LICENSE", OUT / "MATERIAL-SYMBOLS-LICENSE.txt")
print("Generated", len(names), "icons:", ", ".join(names))
