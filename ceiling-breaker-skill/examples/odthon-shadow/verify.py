# ตรวจอิสระ: มองแต่ละ voxel เป็น "ก้อนลูกบาศก์จริง" (สุ่มจุด 5x5 ในหน้าตัด) แล้วฉายที่ความละเอียดสองเท่า
import numpy as np, sys
from PIL import Image
from carve import *
tag = sys.argv[1]; z = np.load(f"{tag}.npz"); occ = z["occ"]; d = int(z["d"])
step = XS[1] - XS[0]; off = (np.arange(5) / 4 - 0.5) * step
r, i, j = np.nonzero(occ)
for ch, a in zip(WORD, ANG):
    m2 = np.array(Image.fromarray(glyph(ch, d).astype(np.uint8) * 255).resize((2 * M, 2 * M), Image.NEAREST)) > 127
    s = np.zeros_like(m2); t = np.radians(a)
    for ox in off:
        for oy in off:
            u = (XS[i] + ox) * np.cos(t) + (XS[j] + oy) * np.sin(t)
            c = np.floor((u + 1) * M).astype(int); ok = (c >= 0) & (c < 2 * M)
            s[2 * r[ok], c[ok]] = True; s[2 * r[ok] + 1, c[ok]] = True
    print(f"{a:>3} deg: covered {(s & m2).sum()/m2.sum()*100:.1f}%  outside-letter {(s & ~m2).sum()/m2.sum()*100:.1f}%")
