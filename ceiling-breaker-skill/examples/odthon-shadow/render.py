#!/usr/bin/env python3
"""ส่งออกประติมากรรม อดทน เป็น STL และเรนเดอร์คลิปแป้นหมุน 1080x1920
ต้องมี r1.npz (สร้างจาก carve.py)"""
import numpy as np, struct, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
occ = np.load("r1.npz")["occ"]                       # [แถว(บน->ล่าง), x, y]
M, N, _ = occ.shape
DXY, DZ = 2.24 / N, 2.0 / M                          # ขนาด voxel (หน่วยเดียวกับเงา)
vol = occ[::-1].transpose(1, 2, 0)                   # [x, y, z ล่าง->บน]

# ---------- STL (กว้าง/สูงตัวอักษร 60 มม.) ----------
def write_stl(path, mm=30.0):
    pad = np.pad(vol, 1)
    size = np.array([DXY, DXY, DZ]) * mm
    org = np.array([-1.12, -1.12, 0.0]) * mm
    tris = []
    for ax in range(3):
        for sgn in (1, -1):
            exposed = pad & ~np.roll(pad, -sgn, axis=ax)
            idx = np.argwhere(exposed[1:-1, 1:-1, 1:-1])
            a, b = (ax + 1) % 3, (ax + 2) % 3
            q = np.zeros((4, 3)); q[:, ax] = 1 if sgn > 0 else 0
            q[1, a] = 1; q[2, a] = 1; q[2, b] = 1; q[3, b] = 1
            if sgn < 0: q = q[::-1]
            v = org + (idx[:, None, :] + q[None]) * size
            tris.append(v[:, [0, 1, 2]]); tris.append(v[:, [0, 2, 3]])
    t = np.concatenate(tris).astype("<f4")
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    rec["n"] = n / np.linalg.norm(n, axis=1, keepdims=True); rec["v"] = t
    with open(path, "wb") as f:
        f.write(b"odthon shadow sculpture".ljust(80, b" ")); f.write(struct.pack("<I", len(t))); f.write(rec.tobytes())
    vol6 = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    print(f"STL triangles={len(t)} volume_from_mesh={vol6:.0f} mm3 volume_from_voxels={vol.sum()*size.prod():.0f} mm3")

# ---------- เรนเดอร์ ----------
pad = np.pad(vol, 1)
inner = pad[1:-1, 1:-1, 1:-1].copy()
for ax in range(3):
    inner &= np.roll(pad, 1, ax)[1:-1, 1:-1, 1:-1] & np.roll(pad, -1, ax)[1:-1, 1:-1, 1:-1]
ix, iy, iz = np.nonzero(vol & ~inner)                 # voxel ผิว
P = np.stack([(ix + 0.5) * DXY - 1.12, (iy + 0.5) * DXY - 1.12, (iz + 0.5) * DZ - 1.0], 1)
from scipy import ndimage
sm = ndimage.gaussian_filter(np.pad(vol.astype(np.float32), 4), 1.6)
g = np.gradient(sm, DXY, DXY, DZ)
NRM = -np.stack([gi[ix + 4, iy + 4, iz + 4] for gi in g], 1)
NRM /= np.linalg.norm(NRM, axis=1, keepdims=True) + 1e-9
ax_, ay_, az_ = np.nonzero(vol)                       # ทุก voxel สำหรับเงา
AX, AY = (ax_ + 0.5) * DXY - 1.12, (ay_ + 0.5) * DXY - 1.12

W, H = 1080, 1920
F = lambda s: ImageFont.truetype(FONT, s)

def shadow_img(phi, size=520):
    c, s = np.cos(phi), np.sin(phi)
    u = AX * c + AY * s
    cols = np.clip(((u + 1.5) / 3.0 * 96).astype(int), 0, 95)
    m = np.zeros((M + 8, 96), np.uint8); m[M - 1 - az_ + 4, cols] = 255
    big = Image.fromarray(m).resize((int(size * 1.5), int(size * 1.125)), Image.BICUBIC)
    return big.point(lambda v: 255 if v > 127 else 0)

def object_layer(img, phi, cx=540, cy=1320, scale=240):
    c, s = np.cos(phi), np.sin(phi); e = np.radians(24)
    def rot(v): return np.stack([v[:, 0] * c + v[:, 1] * s, -v[:, 0] * s + v[:, 1] * c, v[:, 2]], 1)
    p, n = rot(P), rot(NRM)
    sx = (cx + p[:, 0] * scale).astype(int)
    sy = (cy - (p[:, 2] * np.cos(e) + p[:, 1] * np.sin(e)) * scale).astype(int)
    depth = p[:, 1] * np.cos(e) - p[:, 2] * np.sin(e)
    light = np.array([-0.5, -0.75, 0.45]); light /= np.linalg.norm(light)
    shade = 0.32 + 0.68 * np.clip(n @ light, 0, 1)
    col = (shade[:, None] * np.array([255, 176, 84])).astype(np.uint8)
    order = np.argsort(-depth)                        # วาดจากไกลมาใกล้
    a = np.array(img); sx, sy, col = sx[order], sy[order], col[order]
    k = int(DZ * scale) + 2
    X = (sx[:, None] + (np.arange(k) % k)[None]).ravel()
    for dy in range(k):
        a[np.repeat(sy, k) + dy, X] = np.repeat(col, k, axis=0)
    return Image.fromarray(a)

def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
HOLD, MOVE = 1.7, 1.1
def timeline(t):
    """คืนค่า (มุมเป็นองศา, จำนวนตัวอักษรที่เผยแล้ว)"""
    t -= 1.5
    if t < 0: return -45 * (1 - ease((t + 1.5) / 1.5)), 0
    k = int(t // (HOLD + MOVE)); r = t - k * (HOLD + MOVE)
    if k >= 3: return 135, 4
    return 45 * k + 45 * ease((r - HOLD) / MOVE), k + 1

def frame(t):
    deg, shown = timeline(t); phi = np.radians(deg)
    img = Image.new("RGB", (W, H), (24, 22, 40)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 260, 1020, 900], 36, fill=(255, 238, 200))
    sh = shadow_img(phi)
    img.paste((45, 36, 60), (540 - sh.width // 2, 580 - sh.height // 2), sh)
    d = ImageDraw.Draw(img)
    d.ellipse([220, 1545 - 100, 860, 1545 + 80], fill=(70, 64, 100))
    img = object_layer(img, phi)
    d = ImageDraw.Draw(img)
    d.text((540, 175), "ก้อนเดียว สี่เงา" if t > 1.5 else "ก้อนนี้คืออะไร?", font=F(92), fill=(255, 255, 255), anchor="mm")
    word = ["อ", "อด", "อดท", "อดทน"]
    if shown: d.text((540, 975), word[shown - 1], font=F(104), fill=(255, 210, 80), anchor="mm")
    if t > 10.5: d.text((540, 1690), "คำนวณและสร้างด้วย Claude", font=F(46), fill=(200, 196, 225), anchor="mm")
    return img

DUR = 13.0
if __name__ == "__main__":
    if sys.argv[1] == "stl": write_stl("odthon_shadow.stl")
    elif sys.argv[1] == "sheet":
        ims = [frame(t).resize((270, 480)) for t in (0.3, 2.2, 3.9, 5.0, 7.8, 12.5)]
        s = Image.new("RGB", (270 * 6, 480))
        for i, im in enumerate(ims): s.paste(im, (270 * i, 0))
        s.save("clip_sheet.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
            "-r", "24", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-movflags", "+faststart", "odthon_shadow.mp4"], stdin=subprocess.PIPE)
        for i in range(int(DUR * 24)): p.stdin.write(frame(i / 24).tobytes())
        p.stdin.close(); p.wait(); print("video done")
