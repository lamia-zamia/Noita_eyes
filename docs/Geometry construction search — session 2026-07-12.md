# Geometry construction search — session 2026-07-12

Goal: test the source-motivated possibility that the unknown minimal-GAK base
comes from the glyphs' physical/base-5 arrangement rather than a random shuffle.
No plaintext was recovered; the tested family is closed exactly.

## Construction

The 83 ciphertext symbols are the continuous base-5 values 0..82, viewed as
points in a truncated 5x5x5 cube. `geometry_base_scan.py` enumerates:

- all six orders of the three trigram axes;
- unconditional reflection of each axis;
- row- and plane-alternating boustrophedon (serpentine) directions; and
- every affine permutation `k -> a*k+b mod 83` of each traversal's ranks,
  conjugated back to the published symbol values as the candidate base `B`.

This gives 384 traversals and 2,613,504 exact candidate bases. The identity
traversal contains the prior numeric affine scan as an internal cross-check.

Run with a CUDA PyTorch environment:

```text
python geometry_base_scan.py --gpu --batch-size 2048
```

## Result

The scan took 512.9 seconds on the local GPU. The identity traversal reproduced
the previous affine best score exactly (**144.18**). Across the full family:

- best entropy score: **159.70**;
- correct synthetic minimal-GAK base: about **1,600**;
- prior blind real-data overfit result: **185.43**;
- best candidate's aligned constraints: **266/266**;
- best candidate's shifted-repeat constraints: **35/119** (`[23,4,8]`).

The aligned result is not evidence for the candidate: a separate 2,000-random-base
probe found 270/2,000 (13.5%) also satisfy all 266 aligned anchors, because most
of those constraints cancel algebraically when the ciphertext is identical. The
entropy and shifted-repeat scores remain null-like.

## Conclusion

The minimal-GAK base is not an affine step along any ordinary reflected,
axis-permuted, or serpentine traversal of the native base-5 glyph geometry.
This closes the most direct version of the public-code/grid-ordering prior. It
does not rule out an arbitrary hand-built permutation or a more elaborate
geometry algorithm.

Checkpoint: `checkpoints/base_scan_geometry.json`.

## Seed-scan housekeeping

The earlier overnight seeded scan was not still running. It stopped at MSVC1
seed 31,014,912/100,000,000 with best 167.16 (null-like); MSVC2 0..2,000,000
finished with best 163.25. `base_family_scan_gpu.py` now accepts an explicit
`--checkpoint` path so long remote runs resume the intended file reliably.
`remote_seed_scan.py` chains the remaining focused 0..100M and 2017..2022 Unix-
second ranges for all three families. Run it from the repository root on the
remote CUDA/PyTorch PC with `python remote_seed_scan.py`; rerunning resumes every
partial job.
