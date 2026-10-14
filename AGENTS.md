# Working guide

This project investigates Noita's nine unsolved eye-glyph messages. Start with
`README.md`; it is the compact statement of established facts, ruled-out models,
the current GAK/deck-cipher model, and live attack surfaces. Read the matching
session note in `docs/` before changing an attack.

## Data and sources

- `trigrams.json` is the canonical nine-message ciphertext (symbols 0–82).
- `docs/Noita Eye Glyphs*.md` are local copies of community reference documents.
- `eyes/*.json` is the raw Discord export. `parse_export.py` generates the
  greppable `corpus/threads/`, `corpus/manifest.*`, and `corpus/attachments.tsv`.
- Attachment bodies use `<message-id>_<original-name>` in `corpus/files/`.
  Prefer those local copies; Discord CDN links in the generated corpus are expired.
- Do not hand-edit generated corpus indexes or thread files. Update research notes
  in `docs/`, then rerun `parse_export.py` only when the raw export changes.

## Current cryptanalytic position

The live family is non-commutative GAK with hidden state, narrowed under current
assumptions to an 83-card A83/S83 deck cipher. Blind compute is not the blocker:
the base-permutation basin is too narrow and the 1,036-symbol corpus is
under-determined. Do not restart additive/affine/periodic or old 16-model searches;
the evidence against them is summarized in `README.md`.

Useful progress must add information or constraints: isomorph/alphabet chaining,
a defensible crib or plaintext-language clue, a source-code-derived construction,
or known-plaintext practice-cipher calibration. Keep observations, community
claims, hypotheses, and independently reproduced results explicitly separated.

## Checks

Run from the repository root:

```text
python isomorphs.py
python gak.py
python gak_attack.py selftest
python research_audit.py
```

Use only the checks relevant to a change; long GPU/null searches are not routine
verification. Shared data/scoring lives in `eyedata.py`.

## Compute limits

- **User's PC:** no job expected to take more than one hour. Prepare a resumable
  script and an exact command line instead.
- **GPU cluster (8× A100):** long jobs are allowed only through the gates and
  honesty rules in `docs/Cluster plan — 2026-10-14.md`. Every search needs a
  planted-key test, a matched null, and a resumable per-shard checkpoint.
  Record every step and result in `docs/Cluster log.md` (append-only), and commit
  and push it regularly.
- In both places, measure the rate with a short benchmark first and estimate the
  full job before launching it.

## Current status (2026-07-12)

- Ciphertext-only recovery is exhausted under current assumptions: power claims,
  divergence signatures, basin analysis, leak ceilings, and unicity estimates all
  find the 1,036-symbol corpus under-determined. Do not spend more blind compute.
- The zero-divergence fingerprint strongly limits pairwise letter-shuffle
  disagreement to one top swap; models with two or more disagreeing swaps are
  rejected at the measured simulation resolution.
- `solve_practice.py` solved Lymm's independent one-swap practice cipher, validating
  the GAK model and decode toolchain. Negative results on the eyes are therefore not
  explained by an untested implementation.
- Seeded stock-RNG base generation remains a bounded construction hypothesis.
  `base_family_scan_gpu.py` has exact CPU/GPU parity for `poro`, `msvc1`, and
  `msvc2`; date-shaped seeds and `msvc1`/`msvc2` seeds 0..2M were null-like.
  Large scans are resumable via `checkpoints/base_scan_gpu_*.json`; completed
  coverage and the next queue are in `docs/Cluster plan — 2026-10-14.md`.
- Geometry-derived bases are closed: `geometry_base_scan.py` tested 2,613,504
  affine maps over reflected/axis-permuted/serpentine base-5 glyph traversals;
  best 159.70 was null-like. See the 2026-07-12 geometry session note.
- Work becomes worthwhile again with a defensible crib and slot identities, new
  in-game or Nolla-side evidence, more ciphertext, or a source-derived key recipe.
  Detailed evidence and experiment records live in `README.md` and `docs/`.
