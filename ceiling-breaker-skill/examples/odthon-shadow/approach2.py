import numpy as np, time
from carve import *
def heart_p(size, rot):
    t = np.radians(rot); a = X*np.cos(t) + Y*np.sin(t); b = -X*np.sin(t) + Y*np.cos(t)
    x, y = a/size*1.2, (b/size + 0.08)*1.2
    return (x**2 + y**2 - 1)**3 - x**2 * y**3 <= 0
best = None; t0 = time.time()
for size in (0.95, 1.05, 1.15, 1.25):
    for rot in np.arange(0, 360, 22.5):
        for d in (3, 4):
            if time.time() - t0 > 240: break
            r = run(d, heart_p(size, rot))
            key = min(min(r["cov"]) / 0.95, r["topcov"] / 0.90, 1.0) - 0.001*d
            if r["pieces"] == 1 and (best is None or key > best[0]):
                best = (key, size, rot, d, r)
key, size, rot, d, r = best
print(f"best size={size} rot={rot} d={d}"); report(r)
ok = min(r["cov"]) >= 0.95 and r["topcov"] >= 0.90 and r["pieces"] == 1 and r["spill"] == 0
print("PASS" if ok else "FAIL")
sheet(r["occ"], r["masks"], "r2_best.png", heart_p(size, rot))
np.savez_compressed("r2.npz", occ=r["occ"], d=d, size=size, rot=rot)
