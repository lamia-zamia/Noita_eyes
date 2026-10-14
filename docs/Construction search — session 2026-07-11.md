# Construction search — session 2026-07-11

Goal: turn the Discord/source-code corpus into a concrete cipher construction or
a seed close enough for the existing minimal-GAK local attack. No plaintext was
recovered. This session closes several tempting leads and adds two reusable,
null-calibrated attack tools.

## 1. Construction fingerprint harness

`construction_fingerprints.py` compares the real ciphertext with synthetic
corpora under matched message lengths and three plaintext regimes. It measures
the full lag-1..50 profile, doubles, alphabet coverage, IoC, aligned equality,
and shared-run mass. Reproduce with:

```text
python construction_fingerprints.py --trials 500 --output checkpoints/construction_fingerprints.json
```

### Results

- **Move-top-to-k XGAK is a poor fit.** Across 500 structured-English trials it
  averaged 219 aligned equalities versus 338 real, and 133 shared-run characters
  versus 266 real; no trial reached either real total. It also produced zero
  doubles in only 3.8% of trials. Lag 4 >= 26 occurred in 2.4%, so lag 4 is not
  a structural consequence strong enough to offset the other failures.
- Shared-base GAK with 3 or 5 top swaps increasingly loses the real shared-run
  mass. Three swaps averaged 231 characters and never reached 266; five swaps
  averaged 210 and never reached 266 in this run.
- **The arbitrary-base one-top-swap minimal GAK remains the best tested fit.**
  It averaged 260 shared-run characters and reached/exceeded the real total in
  35.4% of trials. Its lag-4 distribution is heavy-tailed, so the real count of
  26 is compatible but not identifying.

This does not prove one-swap GAK. It says the Discord move-top-to-k proposal does
not explain the combined fingerprints, while the family attacked by `gak_attack.py`
still does.

## 2. Exact base-family scans

`base_family_scan.py` vectorizes the exact `gak_attack.decode` operation and
scores small candidate base-permutation families. The vectorized score was
checked candidate-for-candidate against the original decoder (maximum difference
0.0). Reproduce:

```text
python base_family_scan.py affine
python base_family_scan.py poro 1 100001 --batch-size 512
```

Results:

- all 6,806 affine bases `B[x] = ax+b mod 83`: best **144.18**;
- exact `poro` `CLGMRandom` + Fisher-Yates seeds 1..100,000: best **149.82**;
- calibrated shuffled-corpus overfit ceiling from the earlier attack: **147.16**;
- best blind-annealed real overfit result: **185.43**;
- true synthetic minimal-GAK base: roughly **1,600**.

The affine family is closed. The first 100,000 `poro` seeds are null-like, with
no candidate remotely crack-like. Searching arbitrary 31-bit seeds is not
justified by the source: an independent audit found `VectorShuffle` has no call
sites in the public `poro` repository.

## 3. Shifted-repeat constraint attack

`gak_repeat_attack.py` adds 119 plaintext-slot equality constraints from the
published repeated-phrase groups. For a correct minimal-GAK base, decoding must
give the same slot sequence at every occurrence.

```text
python gak_repeat_attack.py selftest
python gak_repeat_attack.py basin
python gak_repeat_attack.py real 2000 3
```

Synthetic ground truth scores 119/119 versus a random-base mean of 25.9. This is
a strong near-key discriminator, but the basin remains narrow: after about
8–12 random swaps from truth, almost all signal is gone. It is useful as a local
polisher, not a random-start bridge.

The first real/null comparison was invalid because it included 266 exact aligned
constraints; those mostly cancel algebraically for every hypothesized key. They
were removed from the objective. The corrected null independently relabels all
83 ciphertext symbols in each message, preserving frequency, lag counts, and
every within-message isomorph pattern while destroying a shared deck key.

Corrected result:

| corpus | best shifted equalities | group split | objective |
|---|---:|---|---:|
| relabeled null | 39/119 | `[22, 6, 11]` | 451.3 |
| real | 41/119 | `[26, 4, 11]` | 476.3 |

The difference is overfit-scale, not a recovery signal. The best repeat key and
the previous entropy key agree at only 1/83 base positions.

## 4. Independent developer-repository audit

All 29 public `gummikana` repositories were shallow-cloned outside the workspace
and searched directly, excluding generated project files and binary assets.

- `MemoBinTester` is exactly a static 52-card Mnemonica red/black experiment. It
  searches triples of circular offsets whose eight successive bit triples cover
  0..7 without duplicates. It has no dynamic deck update, cipher, or 83-symbol
  construction.
- `poro`'s `VectorShuffle` is ordinary Fisher-Yates driven by Park-Miller
  `CLGMRandom`; there are no call sites in that repository.
- `CardCreator` shuffles its display deck twice with `std::random_shuffle`.
- No source contains a meaningful eye/Noita cipher, 83-card permutation, or
  bespoke shuffle construction. Hits for 83 elsewhere are ASCII/font/image-code
  constants.

The public code supports “Petri likes cards and positional experiments” as theme,
but supplies no cryptographic mechanism or key.

## 5. False plaintext attachment

`corpus/files/1504900262534451313_eye_cipher_proof.py` prints polished English and
claims a conflict-free 83-key block substitution. It fails the known repeated
plaintext structure:

- repeated group A/B: 11/55 equal characters;
- group C: 3/28;
- group D: 4/36.

The script chooses 83 independent per-position/block substitution keys and then
demonstrates that those tables reproduce the plaintext they were built from. It
is not a decryption and should not be used as a crib.

## Current decision

The only tested construction still matching the combined hard fingerprints is
minimal GAK with an arbitrary unknown base permutation. Neither ciphertext-only
entropy nor known repeat constraints has a basin wide enough to find that base
from random initialization. Simple affine bases, small `poro` seeds, move-top-to-k,
and the public-repository construction lead are now negative.

The next attack must provide one of:

1. a substantially stronger algebraic seed for the base permutation from GAK
   chaining/Schreier constraints;
2. a defensible plaintext crib that supplies slot identities, not just word shape;
3. a new construction/key source outside the exhausted public repositories; or
4. a fourth ciphertext signal not subject to the blind-key cancellation proved
   in the two-swap analysis.
