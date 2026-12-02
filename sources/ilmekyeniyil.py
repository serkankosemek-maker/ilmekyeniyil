"""İlmek Yeni Yıl — yılbaşı için Textura (gotik) kanaviçe ve örgü yazısı, Anadolu ve yeni yıl motifleriyle.
Kullanım: python ilmekyeniyil.py ../fonts   (fonts/ttf ve fonts/woff2 yazılır; motif listesi documentation/MOTIFLER.txt)"""
import math, os, sys, unicodedata
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.agl import UV2AGL
from glifler import B, ACC, BELOW
from motifler import YENIYIL, ANADOLU

VERSION = '1.000'                 # fontun herkese açık adı sürümsüz: "Ilmek Yeni Yil"
FAMILY = 'Ilmek Yeni Yil'
REPO = 'https://github.com/serkankosemek-maker/ilmekyeniyil'
PX = 128; UPM = 2048              # 16 piksel em, 1 piksel = 128 birim
ASC, DESC = 15 * PX, -5 * PX      # satır aralığı 1,25 em (1920 / −640)
XH, CAP = 8, 12                   # x-yüksekliği ve büyük harf (piksel)
BAND_H, BAND_W = 15, 12           # bant karosu: satır -2..12
HERE = os.path.dirname(os.path.abspath(__file__))
DESCRIPTION = ('Ilmek Yeni Yil: a blackletter cross-stitch and knit typeface for the new year, '
               'with Anatolian and new-year motifs and seamless border tiles.')

def gname(ch):
    cp = ord(ch); return UV2AGL.get(cp, 'uni%04X' % cp)

def pixels(top, rows):
    out = []
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == '#': out.append((i, top - j - 1))
    return out, len(rows[0])

def cross(p, px):
    """Kanaviçe: her piksel bir çarpı işi."""
    a, t = PX * 0.66, PX * 0.135
    local = [(-t, a), (t, a), (t, t), (a, t), (a, -t), (t, -t), (t, -a), (-t, -a), (-t, -t), (-a, -t), (-a, t), (-t, t)]
    c45 = math.cos(math.pi / 4)
    for (x, y) in px:
        cx, cy = (x + 0.5) * PX, (y + 0.5) * PX
        pts = [(round(cx + (u - v) * c45), round(cy + (u + v) * c45)) for (u, v) in local]
        area = sum(pts[i][0] * pts[(i + 1) % 12][1] - pts[(i + 1) % 12][0] * pts[i][1] for i in range(12))
        if area > 0: pts.reverse()
        p.moveTo(pts[0]); [p.lineTo(q) for q in pts[1:]]; p.closePath()

def knit(p, px):
    """Örgü: her piksel bir V ilmek."""
    t, g, drop = PX * 0.30, PX * 0.03, PX * 0.30
    for (x, y) in px:
        x0, x1, y0, y1 = x * PX, (x + 1) * PX, y * PX - drop, (y + 1) * PX
        cx = (x + 0.5) * PX
        for L in ([(x0, y1), (x0 + t, y1), (cx - g, y0 + t * 0.9), (cx - g, y0), (cx - g - t * 0.5, y0)],
                  [(x1 - t, y1), (x1, y1), (cx + g + t * 0.5, y0), (cx + g, y0), (cx + g, y0 + t * 0.9)]):
            pts = [(round(a), round(b)) for a, b in L]; n = len(pts)
            if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0: pts.reverse()
            p.moveTo(pts[0]); [p.lineTo(q) for q in pts[1:]]; p.closePath()

def pad(rows, w):
    out = []
    for r in rows:
        l = (w - len(r)) // 2; out.append('.' * l + r + '.' * (w - len(r) - l))
    return out

def acc_rows(accent, W):
    """Aksanın W genişliğe yerleşmiş satırları (ogonek sağa yaslı)."""
    if accent == '0328':
        aw = len(BELOW['0328'][0])
        return [('.' * (W - aw) + r.strip('.').ljust(aw, '.'))[-W:] for r in BELOW['0328']]
    return pad(ACC.get(accent) or BELOW.get(accent), W)

def compose(base, accent, below=False):
    top, rows = base; w = len(rows[0])
    aw = len((ACC.get(accent) or BELOW.get(accent))[0]); W = max(w, aw)
    rows = pad(rows, W); acc = acc_rows(accent, W)
    if not below:
        return (top + 1 + len(acc), acc + ['.' * W] + rows)
    bottom = top - len(rows)
    rows = list(rows)
    if bottom > 0: rows += ['.' * W] * bottom
    return (top, rows + acc)

def acc_offset(w, accent):
    """Birleşen aksanın, w genişlikteki harfe göre piksel kayması (compose ile aynı yerleşim)."""
    aw = len((ACC.get(accent) or BELOW.get(accent))[0]); W = max(w, aw)
    a0 = (W - aw) if accent == '0328' else (W - aw) // 2
    return a0 - (W - w) // 2

def charset():
    G = dict(B)
    base_for = {'i': 'ı', 'j': 'ȷ'}
    rng = list(range(0xC0, 0x180)) + [0x218, 0x219, 0x21A, 0x21B] + list(range(0x1E80, 0x1E86)) + [0x1EF2, 0x1EF3]
    for cp in rng:
        ch = chr(cp)
        if ch in G: continue
        dec = unicodedata.decomposition(ch).split()
        if len(dec) != 2 or dec[0].startswith('<'): continue
        b, m = chr(int(dec[0], 16)), dec[1]
        if m not in ACC and m not in BELOW: continue
        b2 = base_for.get(b, b) if m in ACC else b
        if b2 not in G: continue
        G[ch] = compose(G[b2], m, m in BELOW)
    G['İ'] = compose(G['I'], '0307')
    G['Ł'] = (12, [r if k != 6 else '#' + r[1:] for k, r in enumerate(G['L'][1])])
    G['ł'] = (12, [(('.###' if k == 5 else '###.') if k in (5, 6) else '.' + r + '.').ljust(5, '.')[:5]
                   for k, r in enumerate(G['l'][1])])
    G['Ø'] = (12, [''.join('#' if (i == len(r) - 1 - j * len(r) // 12) else c for i, c in enumerate(r)) for j, r in enumerate(G['O'][1])])
    G['ø'] = (8, [''.join('#' if (i == len(r) - 1 - j * len(r) // 8) else c for i, c in enumerate(r)) for j, r in enumerate(G['o'][1])])
    G['Đ'] = G['Ð'] = (12, [r if k != 6 else '###' + r[3:] for k, r in enumerate(G['D'][1])])
    G['đ'] = (12, [r if k != 2 else '..####'[-len(r):] for k, r in enumerate(G['d'][1])])
    # ď ľ ť Ľ: Orta Avrupa geleneğinde caron, harfin sağında kesme işareti biçiminde
    ap = ['##', '##', '.#', '#.']
    def yan(rows): return [r + ('.' + ap[k] if k < 4 else '...') for k, r in enumerate(rows)]
    G['ď'] = (12, yan(G['d'][1])); G['ľ'] = (12, yan(G['l'][1]))
    G['ť'] = (12, yan(['.' * 5] * 2 + G['t'][1]))
    G['Ľ'] = (12, [(r[:5] + ap[k] if k < 4 else r) for k, r in enumerate(G['L'][1])])
    G['◌'] = (9, ['..#.#..', '.......', '#.....#', '.......', '#.....#', '.......', '..#.#..'])
    return G

MOT = dict(YENIYIL); MOT.update(ANADOLU)
TOP_MARKS = ['0300', '0301', '0302', '0303', '0304', '0306', '0307', '0308', '030A', '030B', '030C']
LOW_MARKS = ['0326', '0327', '0328']

def band_tile(rows):
    """12 genişlikte, alt-üst rayları olan, yan yana kesintisiz bant karosu (satır -2 .. 12)."""
    H = BAND_H; W = BAND_W
    grid = [['.'] * W for _ in range(H)]
    for x in range(W): grid[0][x] = '#'; grid[H - 1][x] = '#'
    for x in range(W):
        if x % 4 == 1: grid[2][x] = '#'; grid[H - 3][x] = '#'
    if rows:
        h, w = len(rows), len(rows[0]); r0 = 3 + (H - 6 - h) // 2; c0 = (W - w) // 2
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == '#' and 0 <= r0 + j < H: grid[r0 + j][c0 + i] = '#'
    return (12 + 1, [''.join(r) for r in grid])     # üst satır y=12, alt satır y=-2

def features(G, names, geom, marks, liga):
    fea = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
    # ccmp: harf + birleşen aksan → hazır aksanlı harf
    ligs = []
    for c in G:
        d = unicodedata.decomposition(c).split()
        if len(d) != 2 or d[0].startswith('<'): continue
        b, m = chr(int(d[0], 16)), d[1]
        if b in names and m in marks and c in names: ligs.append(f"  sub {names[b]} {marks[m]} by {names[c]};")
    # i ve j üstüne aksan alınca noktasını bırakır (soft dotted)
    top = ' '.join(marks[m] for m in TOP_MARKS)
    low = ' '.join(marks[m] for m in LOW_MARKS)
    ligs.append(f"  sub [{names['i']} {names['j']}]' [{top}] by [{names['ı']} {names['ȷ']}];")
    ligs.append(f"  sub [{names['i']} {names['j']}]' [{low}] [{top}] by [{names['ı']} {names['ȷ']}];")
    ligs.append(f"  sub {names['į']}' [{top}] by iogonek.dotless;")
    ligs.append(f"  sub {names['į']}' [{low}] [{top}] by iogonek.dotless;")
    fea += "feature ccmp {\n" + "\n".join(ligs) + "\n} ccmp;\n"
    # liga: :ad: → motif
    rules = [f"  sub colon {' '.join({':': 'colon'}.get(c, c) for c in key)} colon by {n};"
             for key, n in sorted(liga, key=lambda x: -len(x[0]))]
    fea += "feature liga {\n" + "\n".join(rules) + "\n} liga;\n"
    # mark / mkmk: her aksanın kendi sınıfı, yerleşim hazır aksanlı harflerle aynı
    for m, n in marks.items(): fea += f"markClass {n} <anchor 0 {XH * PX if m in TOP_MARKS else 0}> @M{m};\n"
    fea += "feature mark {\n"
    for ch, n in names.items():
        if n not in geom: continue
        w, top, bottom = geom[n]
        parts = []
        for m in marks:
            x = (1 + acc_offset(w, m)) * PX
            y = top * PX if m in TOP_MARKS else min(0, bottom) * PX
            parts.append(f"<anchor {x} {y}> mark @M{m}")
        fea += f"  pos base {n} " + " ".join(parts) + ";\n"
    fea += "} mark;\nfeature mkmk {\n"
    for m1, n1 in marks.items():
        aw1 = len((ACC.get(m1) or BELOW.get(m1))[0]); h1 = len((ACC.get(m1) or BELOW.get(m1)))
        same = TOP_MARKS if m1 in TOP_MARKS else LOW_MARKS
        parts = []
        for m2 in same:
            aw2 = len((ACC.get(m2) or BELOW.get(m2))[0])
            y = (XH + 1 + h1) * PX if m1 in TOP_MARKS else -h1 * PX
            parts.append(f"<anchor {(aw1 - aw2) // 2 * PX} {y}> mark @M{m2}")
        fea += f"  pos mark {n1} " + " ".join(parts) + ";\n"
    fea += "} mkmk;\n"
    bases = [n for n in names.values() if n not in marks.values()]
    ligcls = [n for _, n in liga]
    fea += ("table GDEF {\n  GlyphClassDef [" + " ".join(bases) + "], [" + " ".join(ligcls) + "], ["
            + " ".join(marks.values()) + "], ;\n} GDEF;\n")
    return fea

def build(family, drawer, path):
    G = charset()
    order = ['.notdef', 'space']; cmap = {32: 'space', 0xA0: 'space'}; glyphs = {}; adv = {}
    p = TTGlyphPen(None)
    p.moveTo((PX, 0)); p.lineTo((PX, 12 * PX)); p.lineTo((6 * PX, 12 * PX)); p.lineTo((6 * PX, 0)); p.closePath()
    p.moveTo((2 * PX, PX)); p.lineTo((5 * PX, PX)); p.lineTo((5 * PX, 11 * PX)); p.lineTo((2 * PX, 11 * PX)); p.closePath()
    glyphs['.notdef'] = p.glyph(); adv['.notdef'] = 7 * PX
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = 4 * PX
    geom = {}
    def add(name, top, rows, advance=None, shift=1):
        px, w = pixels(top, rows); px = [(x + shift, y) for x, y in px]
        pen = TTGlyphPen(None); drawer(pen, px); glyphs[name] = pen.glyph(); order.append(name)
        adv[name] = (w + 2) * PX if advance is None else advance
    names = {}
    for ch, (top, rows) in G.items():
        n = gname(ch)
        if n in glyphs: cmap[ord(ch)] = n; continue
        add(n, top, rows); cmap[ord(ch)] = n; names[ch] = n
        if unicodedata.category(ch)[0] == 'L' or ch == '◌': geom[n] = (len(rows[0]), top, top - len(rows))
    cmap[0x2010] = cmap[0x2011] = 'hyphen'
    top, rows = compose(G['ı'], '0328', True)        # į + üst aksan: noktasız
    add('iogonek.dotless', top, rows); names['iogonek.dotless'] = 'iogonek.dotless'
    geom['iogonek.dotless'] = (len(rows[0]), top, top - len(rows))
    # birleşen aksanlar: sıfır genişlik, x-yüksekliğinin üstünde (alt aksanlar taban çizgisinin altında)
    marks = {}
    for m in TOP_MARKS + LOW_MARKS:
        ch = chr(int(m, 16)); n = gname(ch); rows = acc_rows(m, len((ACC.get(m) or BELOW.get(m))[0]))
        add(n, XH + 1 + len(rows) if m in TOP_MARKS else 0, rows, advance=0, shift=0)
        cmap[ord(ch)] = n; marks[m] = n
    # motifler (PUA E000-) ve bant karoları (E100-)
    liga = []; pua = []
    for k, (key, rows) in enumerate(MOT.items()):
        n = f'motif.{key}'; add(n, 11 if len(rows) >= 11 else 10, rows); cmap[0xE000 + k] = n; liga.append((key, n)); pua.append((0xE000 + k, key))
        top, br = band_tile(rows); bn = f'bant.{key}'; add(bn, top, br, advance=BAND_W * PX, shift=0); cmap[0xE100 + k] = bn
        liga.append(('b' + key, bn)); pua.append((0xE100 + k, 'b' + key))
    top, br = band_tile(None); add('bant', top, br, advance=BAND_W * PX, shift=0); cmap[0xE1FF] = 'bant'
    liga.append(('bant', 'bant')); pua.append((0xE1FF, 'bant'))

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']; hm = {}
    for n in order:
        gg = glyf[n]; gg.recalcBounds(glyf); hm[n] = (adv[n], gg.xMin if gg.numberOfContours else 0)
    fb.setupHorizontalMetrics(hm); fb.setupHorizontalHeader(ascent=ASC, descent=DESC, lineGap=0)
    gl = [glyf[n] for n in order if glyf[n].numberOfContours]
    ymax = max(g_.yMax for g_ in gl); ymin = min(g_.yMin for g_ in gl)
    ps = family.replace(' ', '') + '-Regular'
    fb.setupNameTable({'copyright': f'Copyright 2026 The {FAMILY} Project Authors ({REPO})',
                       'familyName': family, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{VERSION};BKYP;{ps}',
                       'fullName': f'{family} Regular', 'version': f'Version {VERSION}', 'psName': ps,
                       'manufacturer': 'barkodyap.com', 'designer': 'Serkan KÖSEMEK', 'description': DESCRIPTION,
                       'vendorURL': REPO, 'designerURL': 'https://barkodyap.com',
                       'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. '
                                             'This license is available with a FAQ at: https://openfontlicense.org',
                       'licenseInfoURL': 'https://openfontlicense.org'}, mac=False)
    fb.setupOS2(version=4, usWeightClass=400, usWidthClass=5, fsType=0, achVendID='BKYP', fsSelection=0x40 | 0x80,
                sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0,
                usWinAscent=max(ASC, ymax), usWinDescent=max(-DESC, -ymin),
                sxHeight=XH * PX, sCapHeight=CAP * PX, usDefaultChar=0, usBreakChar=32)
    fb.setupPost(isFixedPitch=0, underlinePosition=-2 * PX, underlineThickness=PX)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION))
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); fb.font['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; fb.font['gasp'] = gasp
    addOpenTypeFeaturesFromString(fb.font, features(G, names, geom, marks, liga))
    os2 = fb.font['OS/2']; os2.recalcUnicodeRanges(fb.font); os2.recalcCodePageRanges(fb.font)
    os2.usFirstCharIndex = min(cmap); os2.usLastCharIndex = min(max(cmap), 0xFFFF)
    fb.font['head'].created = fb.font['head'].modified = 0xE3C25A80
    fb.save(path); f = TTFont(path); f.flavor = 'woff2'
    f.save(path.replace('/ttf/', '/woff2/').replace('.ttf', '.woff2'))
    print(path, len(order), 'glif;', len(cmap), 'karakter')
    return pua

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'fonts')
    os.makedirs(out + '/ttf', exist_ok=True); os.makedirs(out + '/woff2', exist_ok=True)
    pua = build('Ilmek Yeni Yil Kanavice', cross, f'{out}/ttf/IlmekYeniYilKanavice-Regular.ttf')
    build('Ilmek Yeni Yil Orgu', knit, f'{out}/ttf/IlmekYeniYilOrgu-Regular.ttf')
    with open(os.path.join(HERE, '..', 'documentation', 'MOTIFLER.txt'), 'w', encoding='utf-8') as f:
        f.write('İLMEK YENİ YIL — MOTİFLER / MOTIFS\n\n'
                'Yazarak: iki nokta arasına adını yaz, motif çıkar (ör. :cam: :nar: :kar:).\n'
                'Bant karoları: başına b ekle (ör. :bcam:), yan yana yaz, kesintisiz bordür olur. Düz bant: :bant:\n'
                'Type a name between two colons (e.g. :cam:); add b for a seamless border tile (:bcam:); :bant: is a plain border.\n'
                'Kopyala-yapıştır için karakterler de aşağıda. / The characters below can also be copied and pasted.\n\n')
        for cp, key in pua: f.write(f':{key}:\t{chr(cp)}\tU+{cp:04X}\n')
