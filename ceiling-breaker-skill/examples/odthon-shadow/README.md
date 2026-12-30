# อดทน shadow sculpture

![preview](preview.gif)

One connected voxel object. Rotate it in 45° steps and its shadow spells อ, ด, ท, น.

- Coverage of each letter: 97.7–99.7% (carving test). An independent check using cube footprints gave the same coverage, with 1.1–4.0% spill past the letter edges.
- `odthon_shadow.stl`: letters about 60 mm tall. **Not physically printed yet**; expect to need supports.
- The shadow assumes near-parallel light: keep the lamp far away, shine along the model's Y axis, wall behind, turn clockwise seen from above.

![shadows](r1_d2.png)

Round 2 failed on readability even though the numbers passed:

![failed round 2](r2_best.png)

## Run

```bash
pip install -r requirements.txt    # plus ffmpeg and a Thai bold font (edit FONT in carve.py and render.py)
python carve.py                    # builds r1.npz and tests it
python verify.py r1                # independent check
python render.py stl               # odthon_shadow.stl
python render.py video             # odthon_shadow.mp4
```

Full prediction log: [predictions.md](predictions.md) (Thai).
