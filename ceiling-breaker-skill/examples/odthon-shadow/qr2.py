import numpy as np
from scipy import ndimage
from PIL import Image
from qrshadow import *
BAR = 3
for d in range(1, 5):
    masks = [glyph(ch, d) for ch in WORD]
    occ = np.repeat(FOOT[None], M, axis=0)
    for m, a in zip(masks, ANG):
        mm = m.copy(); mm[-BAR:] = True            # เส้นฐานใต้ตัวอักษร
        occ &= mm[:, cols(a)]
    lab, n = ndimage.label(occ)
    base = np.unique(lab[M - 1]); occ = np.isin(lab, base[base > 0])
    cov = [(shadow(occ, a)[:-BAR] & m[:-BAR]).sum() / m[:-BAR].sum() for m, a in zip(masks, ANG)]
    img = top_image(occ)
    print(f"d={d} cov=" + "/".join(f"{c*100:.1f}" for c in cov) + f" decode={decode(img)==URL}")
    a = np.full((M, 4 * M + 36, 3), (255, 244, 214), np.uint8)
    for k, (m, ang) in enumerate(zip(masks, ANG)):
        s = shadow(occ, ang); cell = a[:, k * (M + 12):k * (M + 12) + M]
        cell[s] = (35, 30, 45); cell[m & ~s] = (235, 70, 80)
    sh = Image.fromarray(a).resize((a.shape[1] * 4, M * 4), Image.NEAREST)
    out = Image.new("RGB", (sh.width + 280, 280), (255, 244, 214))
    out.paste(sh, (8, 12)); out.paste(Image.fromarray(img).convert("RGB").resize((256, 256), Image.NEAREST), (sh.width + 16, 12))
    out.save(f"r3b_d{d}.png")
    if decode(img) == URL and min(cov) >= 0.95:
        print("numeric PASS d =", d); break
