#!/usr/bin/env python3
"""ประติมากรรมเงา: ก้อนเดียว หมุนบนแป้น เงาสะกดคำทีละตัว (voxel carving + ทดสอบ)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

FONT = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
WORD = "อดทน"
ANG = [0, 45, 90, 135]
M, NXY, HALF = 64, 128, 1.12          # ความละเอียดเงา, ความละเอียด voxel, ครึ่งความกว้างก้อน
XS = np.linspace(-HALF, HALF, NXY)
X, Y = np.meshgrid(XS, XS, indexing="ij")

def glyph(ch, d):
    im = Image.new("L", (800, 800), 0)
    ImageDraw.Draw(im).text((400, 400), ch, font=ImageFont.truetype(FONT, 420), fill=255, anchor="mm")
    g = im.crop(im.getbbox()).resize((M - 2 * d, M - 2 * d), Image.LANCZOS)
    c = Image.new("L", (M, M), 0); c.paste(g, (d, d))
    if d: c = c.filter(ImageFilter.MaxFilter(2 * d + 1))
    return np.array(c) > 127

def cols(theta, depth_light=None):
    """คอลัมน์เงาของทุกแท่ง voxel (แสงขนาน)"""
    t = np.radians(theta)
    u = X * np.cos(t) + Y * np.sin(t)
    c = np.floor((u + 1) / 2 * M).astype(int)
    return np.clip(c, 0, M - 1), (c >= 0) & (c < M)

def carve(masks, top=None):
    occ = np.ones((M, NXY, NXY), bool)
    for m, a in zip(masks, ANG):
        c, ok = cols(a)
        occ &= m[:, c] & ok[None]
    if top is not None: occ &= top[None]
    lab, n = ndimage.label(occ)                      # 6-connectivity
    if n == 0: return occ, 0, 0.0
    size = np.bincount(lab.ravel()); size[0] = 0
    keep = lab == size.argmax()
    return keep, n, keep.sum() / occ.sum()

def shadow(occ, theta):
    c, _ = cols(theta)
    r, i, j = np.nonzero(occ)
    s = np.zeros((M, M), bool); s[r, c[i, j]] = True
    return s

def score(occ, masks):
    cov, spill = [], 0
    for m, a in zip(masks, ANG):
        s = shadow(occ, a)
        cov.append((s & m).sum() / m.sum()); spill += int((s & ~m).sum())
    return cov, spill

def pieces(occ):
    return ndimage.label(occ)[1]

def heart():
    x, y = X / 0.92, Y / 0.92 + 0.08
    x, y = x * 1.2, y * 1.2
    return (x**2 + y**2 - 1) ** 3 - x**2 * y**3 <= 0

def sheet(occ, masks, path, extra=None):
    cells = [shadow(occ, a) for a in ANG]
    miss = [m & ~s for m, s in zip(masks, cells)]
    n = 4 + (extra is not None)
    im = Image.new("RGB", (n * 280, 280), (255, 244, 214))
    for k in range(4):
        a = np.full((M, M, 3), (255, 244, 214), np.uint8)
        a[cells[k]] = (35, 30, 45); a[miss[k]] = (235, 70, 80)      # แดง = ส่วนที่หาย
        im.paste(Image.fromarray(a).resize((256, 256), Image.NEAREST), (k * 280 + 12, 12))
    if extra is not None:
        top = occ.any(axis=0)
        a = np.full((NXY, NXY, 3), (255, 244, 214), np.uint8)
        a[top] = (35, 30, 45); a[extra & ~top] = (235, 70, 80)
        im.paste(Image.fromarray(a.transpose(1, 0, 2)[::-1]).resize((256, 256), Image.NEAREST), (4 * 280 + 12, 12))
    im.save(path)

def run(d, top=None):
    masks = [glyph(ch, d) for ch in WORD]
    occ, n, kept = carve(masks, top)
    cov, spill = score(occ, masks)
    topcov = None if top is None else (occ.any(axis=0) & top).sum() / top.sum()
    return dict(d=d, masks=masks, occ=occ, raw_pieces=n, kept=kept, cov=cov, spill=spill, topcov=topcov, pieces=pieces(occ))

def report(r):
    t = "" if r["topcov"] is None else f" top={r['topcov']*100:.1f}%"
    print(f"d={r['d']} cov=" + "/".join(f"{c*100:.1f}" for c in r["cov"]) + f"{t} spill={r['spill']} raw_pieces={r['raw_pieces']} kept={r['kept']*100:.1f}% final_pieces={r['pieces']}")

if __name__ == "__main__":
    import sys
    top = heart() if "heart" in sys.argv else None
    tag = "r2" if top is not None else "r1"
    for d in range(0, 7):
        r = run(d, top); report(r)
        ok = min(r["cov"]) >= 0.95 and r["spill"] == 0 and r["pieces"] == 1 and (top is None or r["topcov"] >= 0.90)
        sheet(r["occ"], r["masks"], f"{tag}_d{d}.png", top)
        if ok:
            print("PASS at d =", d); np.savez_compressed(f"{tag}.npz", occ=r["occ"], d=d); break
    else:
        print("FAIL: no dilation level met the criteria")
