# GAK deck-cipher attack — session 2026-07-10

Work done after the community docs (Toboter Progress, codewarrior0 Overview) and
the Lymm wiki were added. Goal: act on the wiki's formalization, which narrows the
cipher to a **Group Autokey (GAK) over A83/S83** — concretely an 83-card deck
cipher (each plaintext letter = a fixed shuffle; ciphertext = top card).

## Data integrity
`trigrams.json` verified symbol-for-symbol against the full ciphertexts printed in
codewarrior0's Analytical Overview (all 9 messages, exact match).

## Tooling built
- `isomorphs.py` — extracts isomorph/identical windows, same-position shared runs,
  and shifted superimpositions from `trigrams.json`; writes `isomorphs_out.json`.
  Independently rediscovers every published isomorph anchor (doc's A/B/C/D sets,
  e.g. W1@33~W1@63, E4@68~W4@71, W1@29~E2@34) plus the full shared-prefix tree
  (E1/W1/E2 share 1–24; E4/W4/E5 share 1–20; islands at 29–32/37–49 and 25–40).
- `gak.py` — GAK forward simulator (minimal family P_a = B∘(0 r_a), optional fuzz
  swaps) + a feature battery. Reproduces the real fingerprint: **no doubles,
  83/83 symbols used, IoC×83 ≈ 1.03, and the shared-section diverge/reconverge**
  pattern between messages. Confirms GAK is a faithful model of the eyes.
- `gak_attack.py` — key-recovery attack. Reduction: given the base shuffle B,
  decoding is deterministic (each ciphertext symbol forces which deck slot was
  pulled), producing a plaintext-slot stream. Score = dup-aware bigram entropy
  (relabel-invariant), reused from solver.py. Anneals B (one 83-permutation).

## Decisive findings

1. **The attack objective is valid.** At the true key, the score peaks sharply:
   ~1600 vs a random-B draw of ~400 and null ~ a ~1000-point gap, even with
   plain natural-language plaintext at the real corpus size (1036 symbols) and
   *no* artificially planted repeats. So IF we reach the right B, we will know.

2. **The basin is narrow → blind search cannot reach it.** Greedy full-data
   hill-climbing snaps back to the exact key (83/83) from up to ~8 random swaps
   when plaintext has strong repeats, but only ~50/83 (and stalls far below
   truth) once repeats are at realistic levels. A random B is ~45 swaps from
   truth. No feasible number of random restarts (CPU or 1536-chain GPU) bridges
   that gap. Progressive-K ladders fail too: below K≈30 the true key does *not*
   score highest, so early stages lock into wrong basins.

3. **Recovery therefore requires seeding B near truth from isomorph algebra**
   (alphabet chaining / Schreier-graph constraints) — exactly the community's
   route. The simple delta-property (seg2 = B^Δ(seg1) on an isomorph pair) is
   **disrupted**: it holds only ~1/18 on deep isomorphs because the deck's
   evaluation trajectory keeps colliding with intervening letters' swap points
   ("hits"). This is the same phenomenon the community sees as non-commutative
   chaining contradictions. Their stated blocker — too few symbols (~1036) to
   complete the Cayley graph — is real and reproduced here, not a compute limit.

## Bottom line
The GAK model is almost certainly correct and our scoring would recognize the
solution, but the cipher is **data-starved**: blind search can't reach the key's
(narrow) basin, and the constraint-based seed the community relies on is
under-determined at this ciphertext volume. More compute does not help; more
ciphertext (or an external crib / the plaintext language / Nolla-side PRNG seed)
would. The overnight GPU grind on the old 16 models is not worth continuing —
every one is commutative/positional and dead; the GAK annealer here is the
correct-model replacement, and it plateaus at the overfit floor on real data
(see `checkpoints/gak_real.json`).

## Removed — don't reintroduce
- Progressive-K annealing ladder below K≈30 (misleads the search; true key isn't
  dominant there).
- Blind random-restart search over B as a primary attack (basin unreachable from
  random init — only useful as a local polish once seeded).
