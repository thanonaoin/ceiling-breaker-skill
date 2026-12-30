#!/usr/bin/env python3
"""ก้อนเดียว: หมุนแล้วเงาข้างสะกด อ-ด-ท-น และมองจากด้านบนเป็น QR code"""
import numpy as np, qrcode, cv2
from PIL import Image
from scipy import ndimage
from carve import glyph, WORD, ANG, M

URL = "https://github.com/thanonaoin"
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0)
q.add_data(URL); q.make(fit=True)
QR = np.array(q.get_matrix(), bool); NM = QR.shape[0]
K = 6; N = NM * K; S = 1.4                                  # voxel ต่อช่อง QR, ความกว้างจัตุรัส
XS = (np.arange(N) + 0.5) / N * S - S / 2
X, Y = np.meshgrid(XS, XS, indexing="ij")
# แกน i = x, j = y ; ภาพจากด้านบน: แถว = -y, คอลัมน์ = x
FOOT = np.kron(QR, np.ones((K, K), bool))[::-1, :].T

def width(a):                                              # ความกว้างเงาของจัตุรัสที่มุม a
    t = np.radians(a); return S * (abs(np.cos(t)) + abs(np.sin(t)))

def cols(a, ox=0.0, oy=0.0, res=M):
    t = np.radians(a); u = (X + ox) * np.cos(t) + (Y + oy) * np.sin(t)
    c = np.floor((u / width(a) + 0.5) * res).astype(int)
    return np.clip(c, 0, res - 1)

def build(d):
    masks = [glyph(ch, d) for ch in WORD]
    occ = np.repeat(FOOT[None], M, axis=0)
    for m, a in zip(masks, ANG): occ &= m[:, cols(a)]
    lab, n = ndimage.label(occ)
    base = np.unique(lab[M - 1]); base = base[base > 0]     # เก็บเฉพาะชิ้นที่แตะฐาน (แถวล่างสุด)
    occ = np.isin(lab, base)
    return masks, occ, n, len(base)

def shadow(occ, a):
    c = cols(a); r, i, j = np.nonzero(occ)
    s = np.zeros((M, M), bool); s[r, c[i, j]] = True
    return s

def top_image(occ, px=4):
    top = occ.any(axis=0).T[::-1, :]                        # กลับเป็นภาพ แถว=-y คอลัมน์=x
    img = np.where(top, 20, 255).astype(np.uint8)
    img = np.kron(img, np.ones((px, px), np.uint8))
    return cv2.copyMakeBorder(img, *[24 * px] * 4, cv2.BORDER_CONSTANT, value=255)

def decode(img):
    for det in (cv2.QRCodeDetector(), cv2.QRCodeDetectorAruco()):
        for im in (img, cv2.resize(img, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)):
            text = det.detectAndDecode(im)[0]
            if text: return text
    return ""

if __name__ == "__main__":
    for d in range(0, 6):
        masks, occ, n, kept = build(d)
        cov = [(shadow(occ, a) & m).sum() / m.sum() for m, a in zip(masks, ANG)]
        top = occ.any(axis=0); dark = (top & FOOT).sum() / FOOT.sum()
        img = top_image(occ); text = decode(img)
        ok = text == URL and min(cov) >= 0.95
        print(f"d={d} cov=" + "/".join(f"{c*100:.1f}" for c in cov) + f" qr_dark_kept={dark*100:.1f}% decode={text == URL} pieces={n}->{kept}")
        a = np.full((M, 4 * M + 36, 3), (255, 244, 214), np.uint8)
        for k, (m, ang) in enumerate(zip(masks, ANG)):
            s = shadow(occ, ang); cell = a[:, k * (M + 12):k * (M + 12) + M]
            cell[s] = (35, 30, 45); cell[m & ~s] = (235, 70, 80)
        sh = Image.fromarray(a).resize((a.shape[1] * 4, M * 4), Image.NEAREST)
        out = Image.new("RGB", (sh.width + 280, 280), (255, 244, 214))
        out.paste(sh, (8, 12)); out.paste(Image.fromarray(img).convert("RGB").resize((256, 256), Image.NEAREST), (sh.width + 16, 12))
        out.save(f"r3_d{d}.png")
        if ok:
            print("PASS at d =", d); np.savez_compressed("r3.npz", occ=occ, d=d); break
    else:
        print("FAIL")
