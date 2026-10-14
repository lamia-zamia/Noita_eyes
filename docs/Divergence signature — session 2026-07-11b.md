# Divergence signature & claim-channel closure — session 2026-07-11 (evening)

Goal: extract exact key equations from ciphertext structure instead of search.
Outcome: two new validated tools, two closed surfaces, one new soft fingerprint.
No plaintext recovered.

## 1. Power-constraint attack (`gak_power_attack.py`) — built, validated, closed

Generic form `c_i = B^(i+1)(r_a)` (unhit) turns every shifted repeated-phrase
pair into a claim `B^d(c_a[i]) = c_b[j]`. New `recover` command added.

- Selftest: true key satisfies 36/108 claims, random mean 1.2 — sound signal.
- Basin: the first objective with *long-range* gradient (mean 2.95 at 40 swaps
  vs 1.22 random; monotone all the way in).
- **Recovery fails**: annealing from random reaches power 23–38 at Cayley
  distance 73–78 from truth; one spurious key scored 38 > truth's 36. The claim
  system is under-determined; worse, the true key's *neighbourhood* (basin data:
  mean 12 at 8 swaps) scores below the spurious plateau, so the gradient
  actively steers away from truth.

### Why no weighting/pool-enlargement can fix it

Reliability probe (30 synthetic seeds, all-pairs pool of 250 claims):
hold rate at the true key by depth bucket (i+j): 39% at 30–59, 33% at 60–89,
15% at 90–119, 7–12% deeper. The spurious-satisfiability floor for a free
permutation is ~35% of any pool. The isomorph inventory shows the real corpus
has **no shifted anchors shallower than i+j≈63** (earliest: m1@29~m2@34,
shift 5). So even the most reliable available claims sit at ≈ the overfit
floor: the claim channel carries ~zero net key information. This closes
attack surface 1 (algebraic seeding from generic-form claims) quantitatively —
same wall the community's delta-chaining hit, now with numbers.

## 2. Divergence signature (`divergence_signature.py`) — new exact-equation test

Inside a shared-plaintext region where earlier plaintext differs only at
position 0, `c_i = P_{a0}(w_i)` with `w_i` shared between the two messages.
One-swap GAK (`P_a = B∘(0 r_a)`) forces any divergence there into one of three
cases: both messages show their own first symbol (w=0), or one shows the
*other's* first symbol while the other shows the global constant **B(0)**.
Each event is an exact equation on B, immune to the aligned-anchor cancellation.

- Synthetic validation: 9/17 divergences tagged, both cross-first events agree
  on B(0)=57 (correct), chance expectation 0.8.
- **Real data: vacuous.** The pure regions ({0,1,2}:1–24, {3..8}:1–5,
  {4,6,7,8}:6–9, {6,7,8}:10–20) contain zero divergences. The 18 divergences in
  bridged gap regions produce 2 tags ≈ chance (0.9), with mutually inconsistent
  B(0) candidates (29 vs 80) — noise, not signal.

## 3. Hit-event fingerprint — new, soft tension with one-swap GAK

`python divergence_signature.py fingerprint`: count divergences inside the pure
regions. Real = **0**. One-swap GAK synthetics with real-shaped plaintext:
mean 7.3, P(count = 0) ≈ **0.10** (500 trials). The model survives but the real
corpus again lands on the suspiciously-clean tail (compare: shared-run-mass
fingerprint where only 35% of trials reach the real total from the other side).
Interpretation options: (a) lucky key (trajectories/first-letter swap slots
miss each other), (b) the true construction has an even smaller per-letter
disagreement set than one swap — but one swap is already the minimum for an
injective letter→shuffle map in this family, or (c) wrong family after all.

## 4. Swap-count bound (new, community-grade)

`python divergence_signature.py swapcount`: extend the fingerprint to keys with
k transpositions per letter (first = the family's (0 r_a), rest free random).
Real corpus has 0 hit events; synthetic P(0 events):

| k | mean events | P(0) |
|---|---:|---:|
| 1 | 7.2 | 0.093 |
| 2 | 17.1 | < 1/300 |
| 3 | 25.4 | < 1/300 |
| 4+ | 34–43 | < 1/300 |

Likelihood reading: the observed cleanliness favors k=1 over k=2 by ≥ ~10:1
(conservative binomial bound; realistically ≫). Correct general statement: what
is bounded is the **pairwise disagreement** of the per-letter permutations —
extra transpositions shared by all letters fold into the base and cancel. This
sharpens Lymm's tentative allomorph bound (≤~4 swaps/letter) to: the letter
shuffles differ pairwise by the minimum possible (~3-point disagreement sets,
one top-swap from a common base), or the family is wrong. Even k=1 is mildly
strained (p≈0.09).

## 5. External cross-confirmation (hansborr/noita-eye-puzzle-scratchpad)

The practice-cipher thread (corpus, 2026-07-03..07) surfaced a public AI-driven
research repo `github.com/hansborr/noita-eye-puzzle-scratchpad` (cloned and
reviewed). Its G3 "leak ceiling" analysis independently derives the same wall
this session hit: the isomorph leak supplies ~26 occurrences of the richest
signature vs ~332 coset observations needed to pin one S83 element (~13× short);
under the ≤4-swap near-identity prior the ciphertext still leaks ~7× too little
information for the per-position keystream; 98.6–99.9% of transitions
undecidable for any geometry constant. Their G2 falsifier scan found 0 robust
isomorph violations (eyes consistent with perfect isomorphism — GAK not
falsified). Their base-5 first-trigram note answers the wiki's open Message-
Starts question negatively (only regularity is inherited from shared content).
Local practice-cipher material (Lymm's generator + 1/2/3-swap known-plaintext
challenges) is in `corpus/files/1522526192400470056_*`.

## 6. Practice-cipher validation (`solve_practice.py`) — external ground truth

Lymm's practice generator (`corpus/files/1522526192400470056_test_cipher.py`)
is byte-for-byte our minimal family: `P_a = B∘(0 r_a)`, identical composition
and output conventions, with a *known* base `B[i] = ((i+26)·3) mod 83`. Running
our `gak_attack.decode` on the 1-swap challenge with that base recovered the
full letter→slot key on the first message with zero search (23/23 letters
consistent, all slots distinct) and decoded all 8 messages to clean English.
This validates the whole toolchain (`gak.py` model, `decode` reduction) against
an independent implementation — our negative results on the eyes are not
artifacts of a model bug. The 2/3-swap challenges need a k-swap decode
extension (Tuska already solved 3-swap with known PT; not repeated here).

## 7. Seeded-shuffle scans, extended (`base_family_scan_gpu.py`)

The one dev-plausible key-generation story not yet systematically tested:
B = seeded stock-RNG shuffle. Added `msvc1`/`msvc2` families to
`base_family_scan.py` (MSVC rand() LCG, verified against the canonical
srand(1) → 41, 18467, … sequence; Dinkumware std::random_shuffle uses one
rand() per element at n=83; double-shuffle variant because CardCreator
shuffles its deck twice) and a torch GPU port with exact CPU parity
(generation identical, score diff 0.0) at ~20k seeds/s.

Negative so far: date-shaped seeds (YYYYMMDD, DDMMYYYY, MMDDYYYY, unix
midnights 2015–2026; all three families; best 147.4) and msvc1/msvc2 0..2M
(best 163 — consistent with the extreme-value tail of the ~147 null at 2M
draws). Overnight chain running: msvc1 + poro over 0..100M and the
srand(time(NULL)) epoch window 2017–2022, then msvc2 0..100M
(`checkpoints/base_scan_gpu_*.json`, resumable). Full 2^32 ≈ 2.5 GPU-days per
family if total closure is wanted.

## Consequences

Every ciphertext-only surface is now closed or vacuous:

- blind/annealed search over B — closed (07-10: narrow basin);
- exact base families (affine, poro seeds) — closed (07-11 construction scan);
- algebraic claim seeding — closed (this session, §1);
- exact-equation extraction from divergences — vacuous (this session, §2:
  real data has no readable events).

The exact-decode repeat objective plausibly still has the truth as its global
optimum (119/119 on synthetic truth vs ≤41 anneal-reachable), but avalanche in
the stateful decode makes its landscape a golf course; no local method applies.
Remaining live surfaces are external information only: a crib / plaintext
language, the Nolla-side PRNG seed scheme, or a construction source outside the
exhausted public repositories. The Discord corpus is the primary mining ground.

## Removed — don't reintroduce

- Weighted/enlarged claim pools for the power attack (§1: no reliability margin
  exists at any available depth).
- Reading key equations from real divergences (§2: no eligible events exist).
