#!/usr/bin/env python3
"""Generate supplementary Japanese bitmap-font pages for the JMF mod.

Vanilla HoI4 1.20 Japanese fonts (gfx/fonts/japanese/*.fnt) carry 3,325 glyphs.
This script renders the extra characters listed in extra_chars.txt from Noto Sans
CJK JP (SIL OFL 1.1) into one small BMFont page per vanilla font, calibrated to
the vanilla font's size, baseline, weight and glow/shadow effect, and writes
patched copies of interface/core.gfx and interface/load_screen_font.gfx in which
every l_japanese bitmapfont_override lists the supplement after the vanilla file.

See hoi4mod/docs/fonts.md.

Usage:
  python3 -I gen_fonts.py scan                       # list chars missing from vanilla
  python3 -I gen_fonts.py build --noto DIR [--preview DIR]

Requires Pillow (>= 10.1) and numpy-free pure Python.
"""
import argparse
import glob
import math
import os
import re
import sys
import collections

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MOD = os.path.join(REPO, "hoi4mod", "mod")
GAME = os.environ.get(
    "HOI4_GAME", "/Volumes/Transcend/SteamLibrary/steamapps/common/Hearts of Iron IV")
JP = os.path.join(GAME, "gfx", "fonts", "japanese")
OUT_REL = "gfx/fonts/jmf"           # game-relative directory of our pages
SUFFIX = "_jmf"                     # supplement name = <vanilla name>_jmf
REF_CHARS = "国日東田口"            # calibration glyphs (present in vanilla)
WEIGHTS = ["Regular", "Medium", "Bold"]
PAD = 8                             # render padding for effects


# ---------------------------------------------------------------- .fnt I/O
def parse_fnt(path):
    txt = open(path, encoding="utf-8").read()
    def kv(line):
        return {k: v.strip('"') for k, v in re.findall(r'(\w+)=("[^"]*"|\S+)', line)}
    info = kv(re.search(r"^info .*$", txt, re.M).group(0))
    common = kv(re.search(r"^common .*$", txt, re.M).group(0))
    pages = {int(m.group(1)): m.group(2) for m in re.finditer(r'^page id=(\d+) file="([^"]+)"', txt, re.M)}
    chars = {}
    for m in re.finditer(r"^char .*$", txt, re.M):
        d = {k: int(v) for k, v in kv(m.group(0)).items()}
        chars[d["id"]] = d
    return info, common, pages, chars


def vanilla_charset():
    return set(parse_fnt(os.path.join(JP, "hoi_18.fnt"))[3])


# ---------------------------------------------------------------- scan
def cmd_scan(_args):
    base = vanilla_charset()
    files = glob.glob(os.path.join(REPO, "wiki", "**", "*.md"), recursive=True)
    files += glob.glob(os.path.join(MOD, "**", "*.yml"), recursive=True)
    files += glob.glob(os.path.join(MOD, "**", "*.txt"), recursive=True)
    cnt = collections.Counter()
    for f in files:
        try:
            t = open(f, encoding="utf-8-sig").read()
        except (UnicodeDecodeError, OSError):
            continue
        cnt.update(c for c in t if ord(c) > 126 and ord(c) not in base)
    have = set(open(os.path.join(HERE, "extra_chars.txt"), encoding="utf-8").read().strip("\n"))
    for c, n in cnt.most_common():
        print("U+%04X\t%s\t%d\t%s" % (ord(c), c if c.isprintable() else "", n,
                                     "ok" if c in have else "MISSING"))


# ---------------------------------------------------------------- image helpers
def channel(im, i):
    return im.split()[i]


def to_list(img):
    w, h = img.size
    d = list(img.getdata())
    return [d[y * w:(y + 1) * w] for y in range(h)]


def bbox_thr(mask, thr):
    """bbox of pixels > thr in an 'L' image -> (l, t, r, b) or None."""
    return mask.point(lambda v: 255 if v > thr else 0).getbbox()


def dilate(img, r):
    for _ in range(r):
        img = img.filter(ImageFilter.MaxFilter(3))
    return img


def shift(img, dx, dy):
    return ImageChops.offset(img, dx, dy)


# ---------------------------------------------------------------- vanilla analysis
class Vanilla:
    def __init__(self, name):
        self.name = name
        self.info, self.common, self.pages, self.chars = parse_fnt(os.path.join(JP, name + ".fnt"))
        self.page_imgs = {}
        self.map = name.startswith("hoi_mapfont4")

    def page(self, i):
        if i not in self.page_imgs:
            im = Image.open(os.path.join(JP, self.pages[i]))
            self.page_imgs[i] = im.convert("RGBA")
        return self.page_imgs[i]

    def glyph(self, ch):
        d = self.chars[ord(ch)]
        im = self.page(d["page"]).crop((d["x"], d["y"], d["x"] + d["width"], d["y"] + d["height"]))
        return d, im

    def fill_mask(self, im):
        """Approximate the glyph body (no shadow/halo) as an L image."""
        r, g, b, a = im.split()
        lum = Image.merge("RGB", (r, g, b)).convert("L")
        if self.map:                 # dark ink on white, alpha = halo
            inv = lum.point(lambda v: 255 - v)
            return ImageChops.multiply(inv, a.point(lambda v: 255 if v > 0 else 0))
        if self.kind == "inverted":
            return a
        return ImageChops.multiply(a, lum.point(lambda v: min(255, int(v * 255 / max(1, self.lum_max)))))

    def classify(self):
        refs = [self.glyph(c)[1] for c in REF_CHARS if ord(c) in self.chars]
        lums = []
        for im in refs:
            for p in im.getdata():
                if p[3] > 200:
                    lums.append((p[0] + p[1] + p[2]) // 3)
        lums.sort()
        self.lum_max = lums[int(len(lums) * 0.97)] if lums else 255
        if self.map:
            self.kind = "map"
        elif lums and lums[-1] < 40:
            self.kind = "inverted"
        elif lums and lums[0] >= 250:
            self.kind = "plain"
        else:
            self.kind = "effect"


# ---------------------------------------------------------------- Noto rendering
class Noto:
    def __init__(self, d):
        self.paths = {w: os.path.join(d, "NotoSansCJKjp-%s.otf" % w) for w in WEIGHTS}
        for p in self.paths.values():
            if not os.path.exists(p):
                sys.exit("missing font: " + p)
        self.cache = {}

    def font(self, w, size):
        k = (w, round(size, 3))
        if k not in self.cache:
            self.cache[k] = ImageFont.truetype(self.paths[w], size)
        return self.cache[k]

    def coverage(self, w, size, ch, pad=PAD):
        """Render ch; returns (L image, origin_x, baseline_y, advance)."""
        f = self.font(w, size)
        asc, desc = f.getmetrics()
        adv = f.getlength(ch)
        W = int(math.ceil(max(adv, size))) + 2 * pad + 4
        H = asc + desc + 2 * pad
        im = Image.new("L", (W, H), 0)
        ox, by = pad, pad + asc
        ImageDraw.Draw(im).text((ox, by), ch, font=f, fill=255, anchor="ls")
        return im, ox, by, adv


# ---------------------------------------------------------------- calibration
def calibrate(v, noto):
    """Find size, weight, baseline and x shift so Noto matches the vanilla glyph body."""
    v.classify()
    refs = [c for c in REF_CHARS if ord(c) in v.chars]
    vb = {}
    for c in refs:
        d, im = v.glyph(c)
        bb = bbox_thr(v.fill_mask(im), 110)
        vb[c] = (d, bb, v.fill_mask(im))
    # size: match ink height of reference glyphs (Regular)
    probe = 100.0
    ratios = []
    for c in refs:
        cov, ox, by, _ = noto.coverage("Regular", probe, c)
        nb = bbox_thr(cov, 110)
        vh = vb[c][1][3] - vb[c][1][1]
        ratios.append(vh / (nb[3] - nb[1]))
    size = probe * sorted(ratios)[len(ratios) // 2]
    # weight: compare ink area of the body
    best = None
    for w in WEIGHTS:
        err = 0
        for c in refs:
            cov, *_ = noto.coverage(w, size, c)
            err += sum(cov.getdata()) - sum(vb[c][2].getdata())
        if best is None or abs(err) < abs(best[1]):
            best = (w, err)
    weight = best[0]
    # baseline (in line coordinates, from line top) and x shift
    bys, dxs = [], []
    for c in refs:
        d, bb, _ = vb[c]
        cov, ox, by, _ = noto.coverage(weight, size, c)
        nb = bbox_thr(cov, 110)
        bys.append((d["yoffset"] + bb[1]) - (nb[1] - by))
        dxs.append((d["xoffset"] + bb[0]) - (nb[0] - ox))
    baseline = round(sum(bys) / len(bys))
    dx = round(sum(dxs) / len(dxs))
    ref_adv = v.chars[ord("国")]["xadvance"]
    ref_noto_adv = noto.font(weight, size).getlength("国")
    return dict(size=size, weight=weight, baseline=baseline, dx=dx,
                adv_scale=ref_adv / ref_noto_adv, ref_adv=ref_adv)


def effect_render(cov, p, fill_lum=None):
    """Apply an effect to a coverage image. Returns RGBA."""
    kind = p["kind"]
    W, H = cov.size
    if kind == "map":
        halo = dilate(cov, p["r"])
        if p["sigma"]:
            halo = halo.filter(ImageFilter.GaussianBlur(p["sigma"]))
        a = halo.point(lambda v: min(255, int(v * 2)) * p["a0"] // 255)
        rgb = cov.point(lambda v: 255 - v)
        return Image.merge("RGBA", (rgb, rgb, rgb, a))
    if kind in ("plain", "inverted"):
        lum = 255 if kind == "plain" else 0
        c = Image.new("L", (W, H), lum)
        return Image.merge("RGBA", (c, c, c, cov))
    # effect: glyph (lum gradient) over dark halo
    halo = dilate(cov, p["r"])
    halo = shift(halo, p["sx"], p["sy"])
    if p["sigma"]:
        halo = halo.filter(ImageFilter.GaussianBlur(p["sigma"]))
    halo = halo.point(lambda v: int(min(255, v * p["op"])))
    a = ImageChops.add(cov, ImageChops.multiply(halo, ImageChops.invert(cov)))
    # straight rgb = L * cov / a
    bb = cov.getbbox() or (0, 0, W, H)
    t0, t1 = bb[1], max(bb[1] + 1, bb[3] - 1)
    lt, lb = p["lt"], p["lb"]
    grad = Image.new("L", (W, H))
    gd = grad.load()
    for y in range(H):
        t = min(1.0, max(0.0, (y - t0) / (t1 - t0)))
        val = int(lt + (lb - lt) * t)
        for x in range(W):
            gd[x, y] = val
    prem = ImageChops.multiply(grad, cov)
    ad, pd = a.load(), prem.load()
    rgb = Image.new("L", (W, H))
    rd = rgb.load()
    for y in range(H):
        for x in range(W):
            av = ad[x, y]
            rd[x, y] = min(255, pd[x, y] * 255 // av) if av else 0
    return Image.merge("RGBA", (rgb, rgb, rgb, a))


def place_vanilla(v, c, W, H, ox, by, cal):
    """Paste vanilla glyph into a canvas aligned to our render origin."""
    d, im = v.glyph(c)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = ox + d["xoffset"] - cal["dx"]
    y = by - cal["baseline"] + d["yoffset"]
    canvas.paste(im, (x, y))
    return canvas


def fit_effect(v, noto, cal):
    if v.kind in ("plain", "inverted"):
        return {"kind": v.kind}
    refs = [c for c in REF_CHARS if ord(c) in v.chars]
    samples = []
    for c in refs:
        cov, ox, by, _ = noto.coverage(cal["weight"], cal["size"], c)
        tgt = place_vanilla(v, c, cov.size[0], cov.size[1], ox, by, cal)
        samples.append((cov, tgt))
    if v.kind == "map":
        grid = [dict(kind="map", r=r, sigma=s, a0=0x81) for r in range(2, 9) for s in (0, 1, 2)]
    else:
        grid = [dict(kind="effect", r=r, sigma=s, sx=sx, sy=sy, op=op, lt=255, lb=255)
                for r in (0, 1, 2) for s in (0, 0.7, 1.4, 2.2) for sx in (0, 1, 2)
                for sy in (0, 1, 2) for op in (0.6, 0.9, 1.2, 1.6)]
    best = None
    for p in grid:
        err = 0
        for cov, tgt in samples:
            out = effect_render(cov, p) if v.kind == "map" else _alpha_only(cov, p)
            ta = channel(tgt, 3)
            oa = channel(out, 3) if v.kind == "map" else out
            diff = ImageChops.difference(oa, ta)
            err += sum(x * x for x in diff.getdata())
        if best is None or err < best[0]:
            best = (err, p)
    p = dict(best[1])
    if v.kind == "effect":
        # body luminance gradient: mean lum of opaque body pixels, top vs bottom third
        tops, bots = [], []
        for cov, tgt in samples:
            bb = cov.getbbox()
            h = bb[3] - bb[1]
            tp, cp = tgt.load(), cov.load()
            for y in range(bb[1], bb[3]):
                for x in range(bb[0], bb[2]):
                    if cp[x, y] > 200 and tp[x, y][3] > 200:
                        l = sum(tp[x, y][:3]) // 3
                        if y < bb[1] + h / 3:
                            tops.append(l)
                        elif y >= bb[1] + 2 * h / 3:
                            bots.append(l)
        def q(a):
            a.sort()
            return a[int(len(a) * 0.75)] if a else 255
        p["lt"], p["lb"] = q(tops), q(bots)
    return p


def _alpha_only(cov, p):
    halo = dilate(cov, p["r"])
    halo = shift(halo, p["sx"], p["sy"])
    if p["sigma"]:
        halo = halo.filter(ImageFilter.GaussianBlur(p["sigma"]))
    halo = halo.point(lambda v: int(min(255, v * p["op"])))
    return ImageChops.add(cov, ImageChops.multiply(halo, ImageChops.invert(cov)))


# ---------------------------------------------------------------- page building
def build_font(name, noto, chars, outdir, fmt):
    v = Vanilla(name)
    cal = calibrate(v, noto)
    eff = fit_effect(v, noto, cal)
    glyphs = []
    for c in chars:
        if c == "　":
            glyphs.append((ord(c), None, 0, 0, cal["ref_adv"]))
            continue
        cov, ox, by, adv = noto.coverage(cal["weight"], cal["size"], c)
        rgba = effect_render(cov, eff)
        bb = channel(rgba, 3).getbbox()
        xadv = max(1, round(adv * cal["adv_scale"]))
        if bb is None:
            glyphs.append((ord(c), None, 0, 0, xadv))
            continue
        crop = rgba.crop(bb)
        xoff = bb[0] - ox + cal["dx"]
        yoff = bb[1] - by + cal["baseline"]
        glyphs.append((ord(c), crop, xoff, yoff, xadv))
    # shelf packing into a power-of-two page
    imgs = [g for g in glyphs if g[1] is not None]
    hmax = max(g[1].size[1] for g in imgs)
    area = sum((g[1].size[0] + 1) * (hmax + 1) for g in imgs)
    W = 64
    while W * W < area * 1.1:
        W *= 2
    while True:
        x = y = 0
        pos = {}
        for g in imgs:
            w, h = g[1].size
            if x + w > W:
                x, y = 0, y + hmax + 1
            pos[g[0]] = (x, y)
            x += w + 1
        Hneed = y + hmax + 1
        H = 64
        while H < Hneed:
            H *= 2
        if H <= W:
            break
        W *= 2
    page = Image.new("RGBA", (W, H), (255, 255, 255, 0) if v.kind != "inverted" else (0, 0, 0, 0))
    for g in imgs:
        page.paste(g[1], pos[g[0]])
    sup = name + SUFFIX
    if name.startswith("hoi_mapfont4"):
        sup = "hoi_mapfont4" + SUFFIX
    dds = sup + ".dds"
    if fmt == "dxt5":
        page.save(os.path.join(outdir, dds), pixel_format="DXT5")
    else:
        page.save(os.path.join(outdir, dds))
    # .fnt: mirror vanilla info/common header (size, lineHeight, base, channels)
    info, common = v.info, v.common
    sp = v.chars[32]
    lines = [
        'info face="%s" size=%s bold=%s italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 '
        'padding=0,0,0,0 spacing=1,1' % (sup, info.get("size"), info.get("bold", "0")),
        "common lineHeight=%s base=%s scaleW=%d scaleH=%d pages=1 packed=0 alphaChnl=%s redChnl=%s "
        "greenChnl=%s blueChnl=%s" % (common["lineHeight"], common["base"], W, H,
                                      common.get("alphaChnl", "0"), common.get("redChnl", "4"),
                                      common.get("greenChnl", "4"), common.get("blueChnl", "4")),
        'page id=0 file="%s"' % dds,
        "chars count=%d" % (len(glyphs) + 1),
        "char id=32 x=0 y=0 width=0 height=0 xoffset=%d yoffset=%d xadvance=%d page=0 chnl=15"
        % (sp["xoffset"], sp["yoffset"], sp["xadvance"]),
    ]
    for cid, img, xo, yo, xa in sorted(glyphs, key=lambda g: g[0]):
        if img is None:
            lines.append("char id=%d x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance=%d page=0 chnl=15"
                         % (cid, xa))
        else:
            px, py = pos[cid]
            lines.append("char id=%d x=%d y=%d width=%d height=%d xoffset=%d yoffset=%d xadvance=%d page=0 chnl=15"
                         % (cid, px, py, img.size[0], img.size[1], xo, yo, xa))
    lines.append("kernings count=0")
    with open(os.path.join(outdir, sup + ".fnt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return v, cal, eff, sup, (W, H)


# ---------------------------------------------------------------- gfx patching
GFX_FILES = ["interface/core.gfx", "interface/load_screen_font.gfx"]


def patch_gfx(rel, supmap):
    src = open(os.path.join(GAME, rel), encoding="utf-8-sig").read()
    out, n = [], 0
    pos = 0
    for m in re.finditer(r"bitmapfont_override\s*=\s*\{", src):
        start = m.start()
        # find block end by brace matching
        depth, i = 0, m.end() - 1
        while True:
            ch = src[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        block = src[start:i + 1]
        if '"l_japanese"' in block:
            files = re.findall(r'"gfx/fonts/japanese/([^"]+)"', block)
            sups = []
            for f in files:
                s = supmap.get(f)
                if s and s not in sups:
                    sups.append(s)
            fm = re.search(r"fontfiles\s*=\s*\{([^}]*)\}", block)
            last = list(re.finditer(r'"gfx/fonts/japanese/[^"]+"', fm.group(0)))[-1]
            indent = re.search(r"\n([ \t]*)\"gfx/fonts/japanese/", fm.group(0))
            ind = indent.group(1) if indent else "\t\t\t"
            ins = "".join('\n%s"%s/%s"  # JMF: extra glyphs (hoi4mod/docs/fonts.md)' % (ind, OUT_REL, s)
                          for s in sups)
            a = fm.start() + last.end()
            block = block[:a] + ins + block[a:]
            n += 1
        out.append(src[pos:start])
        out.append(block)
        pos = i + 1
    out.append(src[pos:])
    header = ("# JMF: copy of vanilla HoI4 %s, generated by hoi4mod/tools/fonts/gen_fonts.py.\n"
              "# Only change: each l_japanese bitmapfont_override also lists the JMF extra-glyph page.\n"
              "# Do not edit by hand; re-run the generator after a game patch.\n" % rel)
    dst = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="") as f:
        f.write(header + "".join(out))
    return n


# ---------------------------------------------------------------- preview
def preview(results, chars, outpath):
    text_v = "大日本帝国の那"
    text_s = "珂川・大湊・臺灣・粵・ゅ［＋］"
    rows = []
    for v, cal, eff, sup, _ in results:
        _, _, _, schars = parse_fnt(os.path.join(MOD, OUT_REL, sup + ".fnt"))
        simg = Image.open(os.path.join(MOD, OUT_REL, sup + ".dds")).convert("RGBA")
        lh = int(v.common["lineHeight"])
        segs = []
        for c in text_v:
            if ord(c) in v.chars:
                d, im = v.glyph(c)
                segs.append((d, im))
        for c in text_s:
            d = schars.get(ord(c))
            if d:
                segs.append((d, simg.crop((d["x"], d["y"], d["x"] + d["width"], d["y"] + d["height"]))))
        W = sum(d["xadvance"] for d, _ in segs) + 20
        row = Image.new("RGBA", (W + 260, lh + 24), (90, 90, 90, 255) if v.kind != "map" else (150, 170, 120, 255))
        x = 10
        for d, im in segs:
            if d["width"]:
                row.alpha_composite(im, (max(0, x + d["xoffset"]), max(0, 10 + d["yoffset"])))
            x += d["xadvance"]
        ImageDraw.Draw(row).text((W + 5, 5), "%s %s %.1f %s" % (v.name, cal["weight"], cal["size"], eff.get("kind")),
                                 fill=(255, 255, 0, 255))
        s = 3 if lh < 40 else 1
        rows.append(row.resize((row.width * s, row.height * s), Image.NEAREST))
    W = max(r.width for r in rows)
    out = Image.new("RGBA", (W, sum(r.height for r in rows)), (0, 0, 0, 255))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.save(outpath)


def jp_font_names():
    names = []
    for rel in GFX_FILES:
        t = open(os.path.join(GAME, rel), encoding="utf-8-sig").read()
        for n in re.findall(r'"gfx/fonts/japanese/([^"]+)"', t):
            if n not in names:
                names.append(n)
    return names


def cmd_build(args):
    chars = [c for c in open(os.path.join(HERE, "extra_chars.txt"), encoding="utf-8").read() if c not in "\r\n"]
    base = vanilla_charset()
    chars = [c for c in dict.fromkeys(chars) if ord(c) not in base]
    noto = Noto(args.noto)
    outdir = os.path.join(MOD, OUT_REL)
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(os.path.join(outdir, "*" + SUFFIX + ".*")):
        os.remove(f)
    names = jp_font_names()
    if args.only:
        names = [n for n in names if n in args.only.split(",")]
    supmap, results = {}, []
    for n in names:
        if n == "hoi_mapfont4_1":
            supmap[n] = "hoi_mapfont4" + SUFFIX
            continue
        r = build_font(n, noto, chars, outdir, args.format)
        v, cal, eff, sup, wh = r
        supmap[n] = sup
        results.append(r)
        print("%-28s %-8s size=%5.2f base=%3d dx=%2d kind=%-8s page=%dx%d %s" % (
            n, cal["weight"], cal["size"], cal["baseline"], cal["dx"], eff["kind"], wh[0], wh[1],
            {k: v_ for k, v_ in eff.items() if k != "kind"}))
    if not args.only:
        for rel in GFX_FILES:
            print(rel, "patched overrides:", patch_gfx(rel, supmap))
    lic = os.path.join(args.noto, "LICENSE")
    if os.path.exists(lic):
        with open(os.path.join(outdir, "OFL-NotoSansCJK.txt"), "w", encoding="utf-8") as f:
            f.write("The glyph bitmaps in gfx/fonts/jmf/*_jmf.dds were rendered from Noto Sans CJK JP\n"
                    "(Copyright 2014-2021 Adobe, https://github.com/notofonts/noto-cjk),\n"
                    "licensed under the SIL Open Font License 1.1 reproduced below.\n\n")
            f.write(open(lic, encoding="utf-8").read())
    if args.preview:
        preview(results, chars, os.path.join(args.preview, "jmf_font_preview.png"))
        print("preview:", os.path.join(args.preview, "jmf_font_preview.png"))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan")
    b = sub.add_parser("build")
    b.add_argument("--noto", required=True, help="dir with NotoSansCJKjp-{Regular,Medium,Bold}.otf and LICENSE")
    b.add_argument("--preview", help="dir to write a preview PNG")
    b.add_argument("--format", choices=["dxt5", "rgba"], default="dxt5")
    b.add_argument("--only", help="comma-separated vanilla font names (no gfx patch)")
    a = ap.parse_args()
    {"scan": cmd_scan, "build": cmd_build}[a.cmd](a)


if __name__ == "__main__":
    main()
