# Research audit — 2026-10-02

There is useful work available with the existing ciphertext and local corpus.
The previous experiments justify stopping blind annealing; they do not establish
that every ciphertext-only inference route is exhausted. No plaintext or key was
recovered in this audit.

Scope: README, working guide, attack implementations, saved checkpoints, research
notes, and targeted searches of the local Discord corpus. Historical files and
attack implementations were left unchanged. New artifacts are this note,
`research_audit.py`, and `checkpoints/research_audit_2026-10-02.json`.

## 1. Work to do next, in priority order

### A. Reproduce the affine exclusion, with explicit conflict certificates

The local corpus records a narrower result than the project's broad closure
language. On June 27, simplesmiler limits the exclusion to GAK with perfect
isomorphs, notes that some isomorphs could be overextended, and proposes an
automated affine chainer that identifies which correspondences cause conflicts.
See `corpus/threads/silmä-cryptography-817530812454010910.md:106308`,
`:106310`, `:106325`, and `:106327`. The July 7 discussion at `:107834` still
identifies AGLXGAK as largely unexplored. These are community claims, not proofs
independently reproduced in this audit.

Concrete implementation:

- Assign distinct field labels z[c] in F83 to ciphertext symbols. For each
  proposed context correspondence u -> v, require
  z[v] = a_context*z[u] + b_context modulo 83, with a_context != 0.
- Test repeated-symbol backbones, full proposed isomorphs, and trimmed boundaries
  separately. Preserve provenance for every equation.
- Return a satisfying assignment with exact verification, or an explicit
  conflicting subset. A deletion-minimal conflict is not necessarily the globally
  smallest one; label it correctly.
- First pass controls: synthetic affine instances under unknown relabelings,
  then a deliberately inconsistent constraint set. Compare any optimized
  deletion statistic against matched randomized correspondence graphs.
- Start with a ten-minute limit per instance. Timeout means unresolved, not
  disproof. A contradiction closes only the supplied model and correspondence
  assumptions.

This is not a repetition of `base_family_scan.py`'s 6,806 affine bases. That scan
places an affine B inside a one-top-swap GAK decoder. Affine group actions with
XGAK's separate output positions are a different model.

### B. Test the existing three-category XGAK construction

The corpus describes a mechanism with one state permutation per plaintext
category and a distinct output position per letter. Different letters in the
same category can emit different symbols but leave identical subsequent state
evolution. If digits share a category, differing numeric indicators can coexist
with a shared following prefix.

Sources: the main cryptography thread at `:97891` and `:99387`; illustration
`corpus/files/1503888153012998377_altar_alphabet_letter_categories.png`; keyed
alphabet at `:97755`. The proposed categories, transcribed from the illustration
and checked against the local glyph key, are:

| Category | Letters |
|---|---|
| Red | MGICRTK |
| Green | ABDEFHJLNOPQ |
| Blue | SUVWXYZ0123456789 |

Q can alternatively be blue (`:99380`). The altar interpretation and proposed
phrase behind it are speculative community hypotheses, not authenticated key
material. The reported ~7,400 word pairs for the first four-letter mismatch
(`:99470`) have not been independently reproduced and assume word boundaries.

First implement the precise forward/inverse model and verify round trips, then
test it in `construction_fingerprints.py`. Compare against minimal GAK,
move-top-to-k, and randomized category partitions of the same sizes using matched
plaintexts. Include both Q assignments and independent plaintext samples. Freeze
the joint fingerprint criteria before fitting. A match establishes viability,
not a key or proof of the altar interpretation. Three arbitrary permutations
still make a large search space; this is not a reason for blind optimization.

The prior move-top-to-k experiment does not cover this mechanism.

### C. Make model coverage explicit before another recovery experiment

`gak.py:55` and `gak_attack.py:25` initialize the deck as identity and emit from
position 0. For arbitrary initial deck S, normalization gives:

    q = S[0]
    B' = S B S^-1
    r' = S[r]
    P'_a = B' (q r'_a), output from position q.

Thus unrestricted B can absorb most initial-deck freedom, but normalization
moves the output/swap pivot to q. Fixing both ciphertext labels and pivot 0 is
an assumption requiring justification. Relabeling ciphertext with the swap
(0 q) permits reuse of the existing decoder for a chosen q. A constrained
construction recipe for B may not survive arbitrary conjugation.

The audit's 20 known-key controls recovered all plaintext slots in all 20 cases
with the correct transformed pivot; forcing pivot 0 with the same conjugated
base recovered the complete stream in 0/20 cases. Identity-deck controls passed
20/20. This proves the representation issue for supplied transformed keys; it
does not prove there is no alternative pivot-0 key fitting finite ciphertext.

Parameterize or justify the pivot, incorporate the conditional exclusions below,
and use hidden-key planted recovery tests before drawing new negative conclusions.

## 2. A constraint extracted now: zero divergences are not vacuous

Assume one-top-swap GAK and two messages with distinct first symbols but identical
plaintext from positions 1 through i. Their ciphertexts at i can be written as
B T_a(w) and B T_b(w), with the same w. If those ciphertexts are equal, w is
outside the differing swap positions, including the pivot. The common output
therefore cannot be B(0), or B(q) in the generalized pivot representation.

Applying this to `divergence_signature.PURE_REGIONS` gives:

- 31 distinct forbidden outputs, leaving **52/83** candidate values.
- If all initial plaintext slots are nonzero, as the current key generator
  assumes, initial ciphertext symbols are forbidden too, leaving **44/83**.
- 100 planted cases with nonzero slots: zero false exclusions.
- Another 100 planted cases allowing a zero initial slot: zero false exclusions.

The script asserts the necessary synthetic plaintext-prefix condition. For the
real messages, that condition remains a hypothesis: ciphertext equality alone
does not establish plaintext equality in arbitrary hidden states. The 52-value
bound provides only about 0.67 bits of restriction on this one base entry; it is
useful bookkeeping, not a major key-space reduction or evidence of plaintext.
Candidate lists are recorded in the JSON artifact.

## 3. Conclusions that need narrower wording

- **Practice validation is known-key decoding.** `solve_practice.py:10` supplies
  the true affine B. Running it successfully validates the reduction and derives
  a letter/slot mapping. It does not demonstrate recovery of an unknown base.
- **Zero out of 300 is not P < 1/300.** The exact one-sided 95% binomial upper
  bound is 0.009936. `divergence_signature.py:132` tests independently random
  extra swaps, not all structured or correlated multi-swap constructions.
- **The divergence fingerprint is conditional.** Its regions follow observed
  equality boundaries, and simulations plant corresponding plaintext lengths.
  To use it as general model-selection evidence, simulate the same region
  selection procedure instead of treating the selected lengths as independent.
- **Failure of a score/search is not an identifiability proof.** Wrong keys
  beating truth on noisy power-claim counts shows that this objective loses
  information. It does not prove that joint exact constraints, plaintext
  structure, and the full cipher equations cannot distinguish truth. Likewise,
  a bound for reconstructing arbitrary permutation states needs a separate
  argument before it applies to a compact shared-base construction.

The current [Lymm wiki](https://github.com/Lymm37/eye-messages/wiki), checked
2026-10-02, also describes S83 GAK as a best guess conditional on perfect
isomorphism and explicitly leaves imperfectly isomorphic constructions open.
This supports treating the deck model as a hypothesis, not an established solve.

## 4. Finished compute and a duplicate-work trap

Checkpoint contents, rather than the July status prose, establish these completed
half-open seed ranges:

| Family | Range | Best stored score |
|---|---|---:|
| msvc1 | [0, 100000000) | 167.6816 |
| msvc2 | [0, 100000000) | 169.4077 |
| poro | [0, 100000000) | 166.4516 |
| msvc1 | [1483228800, 1640995200) | 166.4516 |
| msvc2 | [1483228800, 1640995200) | 168.5446 |

Poro clamps seed 0 to 1, so its first two entries represent the same seed. These
scores are inventory, not a newly calibrated significance claim.

`remote_seed_scan.py:31-32` names new `_100m.json` checkpoints for msvc2 and poro,
although completed results exist as `base_scan_gpu_msvc2.json` and
`base_scan_gpu_poro.json`. Its poro start also differs (1 versus 0), while the
scanner requires exact range endpoints to resume. Running the queue as written
would repeat those completed intervals. No completed poro epoch checkpoint was
found. Do not run the queue without reconciling existing coverage first.

## Reproduction and limits

Run from `D:\Noita_eyes`:

    python research_audit.py

It performs short deterministic validation and reads checkpoints. It does not
search for a key, change existing results, or claim a statistical signal. The
saved JSON is its output from this audit. `python gak.py` and
`python solve_practice.py` were also run successfully. No long CPU/GPU jobs were
launched. The affine chainer and category-XGAK experiments above are proposed
next work, not implemented or completed experiments.
