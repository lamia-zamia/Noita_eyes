# Noita eye-message solver

Cryptanalysis workbench for the (unsolved, 2020–) Noita eye glyph messages.
Source data: the community doc ("Noita Eye Glyph Messages", Xkeeper et al.);
`trigrams.json` holds the 9 messages as sequences of 83-symbol values, decoded
via the validated triangle-trigram reading (down-triangle = top-left, top-right,
bottom; up-triangle = bottom-right, bottom-left, top; alternating, rows paired).

## Established facts (session 2026-07-08, verified statistically)

- Alphabet: exactly 83 symbols (0–82), all used, near-uniform after dedup (IoC×83 ≈ 1.03).
- No repeated n-gram anywhere except *same position, different message* → position-keyed,
  no usable period. Kasiski dead.
- Additive (mod 83), multiplicative, and affine per-position keying: **ruled out**
  (pairwise difference / ratio / cross-ratio invariants all uniform, pooled IoC ≈ 1.0).
- Equality is preserved across messages at equal positions → consistent with
  `c_i = F_i(p_i)` (per-position permutations) *or* feedback ciphers whose state
  re-syncs (autokey family). The autokey family is the solvable one → that is what
  the solver attacks.
- Plaintext structure leaked by equality patterns: position 0 = unique per-message ID;
  positions 1–2 identical in all 9; group prefixes {0,1,2}:1–24, {3..8}:1–5,
  {4,6,7,8}:1–9, {6,7,8}:1–20; sibling islands 0-1: 29–32, 37–49; 6-8: 25–27, 29–31,
  38–40. Cross-message coincidence away from shared text ≈ 1.7% (random = 1.2%) →
  plaintext symbol stream is near-uniform (NOT letter-per-symbol natural language).

## Ruled out — don't reinvestigate

- Digram/Polybius/Playfair readings (odd counts; doc), non-triangle trigram orders.
- Vigenère-type additive keystream mod 83 (any fixed alphabet numbering) — see above.
- Single-table models A–E (definitions in solver.py header) with language-like
  plaintext: the annealer provably recovers such keys in seconds (selftest = 100%
  recovery at real corpus size) and finds nothing above the null floor on real data.
- **Community algebra (Discord eye-research, relayed 2026-07-08) kills the whole
  16-model set more strongly:** isomorph-chaining conflicts prove the state updates
  are NON-commutative with hidden state. Every commutative (mod-83) chaining —
  models A, B, C under any alphabet relabeling (covers Beaufort/Quagmire autokeys) —
  is dead. "No true periodicity" + Alberti ruled out kills D/E and all k-table
  variants. AGL (affine, x→ax+b) is near-dead (posted proof for affine trigram
  substitutions + message-start evidence). The solver grind is worth at most ONE
  overnight full-speed pass as independent cross-method confirmation. Live
  hypothesis there: non-commutative GAK (generalized plaintext autokey — a
  permutation per plaintext symbol from an unknown group); their blocker is data
  (~1036 symbols too few to build the full Cayley graph from isomorphs), not compute.

## Usage

The old 16-model `solver.py` grind was removed on 2026-10-14. The shared loader and
scoring corpus are now in `eyedata.py`. For the GPU cluster work queue, see
`docs/Cluster plan — 2026-10-14.md`.

    python gak_attack.py selftest          # GAK reduction + planted recovery
    python base_family_scan_gpu.py selftest  # CPU/GPU parity (CUDA torch)

Interpretation: a real crack scores far above the null, approaches ~1600, and
decodes to readable text. A score a few sigma above the null that decodes to
gibberish is overfit noise. Calibrate nulls at matched search effort.

## Community formalization (docs/, added 2026-07-10)

Local copies: `docs/Noita Eye Glyphs _Progress_.md` (Toboter's community log) and
`docs/Noita Eye Glyphs_ Analytical Overview.md` (codewarrior0). Full formalization:
https://github.com/Lymm37/eye-messages/wiki/ (Lymm). trigrams.json verified
symbol-for-symbol against codewarrior0's published ciphertexts (2026-07-10).

- **GAK, precisely**: state group G, hidden subgroup H (non-normal), |C|=|G|/|H|=83;
  plaintext map p: P→G injective; update g_{i+1} = p(a_i)∘g_i; output = right coset
  of new state. Transitivity forces G ∈ {C83, D166, C83:C41, C83:C82, A83, S83};
  C83 (commutative), D166 (element orders) ruled out, AGL near-dead → **A83/S83
  only**: a deck cipher — 83 cards, each plaintext letter = a fixed shuffle,
  ciphertext = top card.
- **Key size constraint**: to keep 24-symbol shared sections aligned, all plaintext
  shuffles must be within ~5 transpositions of one another (Lymm). This is what
  makes the family anneal-able at all.
- Isomorph sets are printed in the Analytical Overview (A/B/C/D + E–H extensions),
  no Discord access needed. Chaining of the first three messages' isomorphs
  SUCCEEDED (Progress doc update) — partial alphabet exists to seed/score against.
- New alignment constraint: messages 1/4/8 superimpose with shifts 41/10 (long
  shared plaintext at *different* positions — a GAK re-sync signature). Extra
  scoring signals: no doubles ever; all 9 first symbols > 26; first symbol is
  likely an indicator, not text.

## GAK attack — built and run (2026-07-10; details: docs/GAK attack — session 2026-07-10.md)

- `isomorphs.py` extracts isomorphs/shared-sections/superimpositions (rediscovers
  every published anchor). `gak.py` is the deck-cipher forward model + fingerprint
  battery (reproduces no-doubles, 83/83, IoC≈1.03, shared-section diverge/reconverge).
  `gak_attack.py` anneals the base shuffle B; decode reduces to a plaintext-slot
  stream scored by dup-aware bigram entropy.
- **Verified:** the score peaks sharply at the true key (~1600 vs ~400 random,
  ~1000 gap) even at real corpus size — the objective is sound.
- **Verified wall:** the key's basin is narrow (greedy recovers from ≤8 swaps
  with strong repeats, ~5–6 at realistic entropy; random B is ~45 swaps out), so
  blind search cannot reach it. Real-data run plateaus at the overfit floor:
  best 185 vs null 147, r-stream = noise (82/83 values). Not cracked — **data-
  starved, matching the community's assessment (too few symbols to pin B via
  isomorph chaining), not a compute limit.** `checkpoints/gak_real.json`.
- This supersedes the old 16-model grind as the correct-model cross-check; no
  reason to keep that overnight pass running.

## Discord export corpus (added 2026-07-11; details: docs/Discord export — corpus.md)

Full research-channel export in `eyes/*.json` (96 files, ~59.7k msgs), parsed by
`parse_export.py` into `corpus/`: `threads/*.md` (11 MB greppable text, start from
`corpus/manifest.md`), `attachments.tsv`, and `corpus/files/` (downloaded attachment
bodies — all 169 text/code/data files + ~2k images, fetched before the CDN urls
expired). This is the "new information" surface: cribs, plaintext-language guesses,
and solved practice ciphers usable as known-plaintext calibration. No reply graph
in the export; attachment urls in the tsv are now expired — re-export to refresh.

## Next attack surfaces (only these could move the needle — all need MORE than compute)

- ~~Constraint-seed B from isomorph algebra~~ **closed 2026-07-11b**: generic-form
  claim reliability at the shallowest real anchors (39%) ≈ spurious-satisfiability
  floor of a free permutation (~35%) — no usable margin at any available depth
  (`gak_power_attack.py`, docs/Divergence signature — session 2026-07-11b.md).
- ~~Exact equations from divergence signatures~~ **vacuous 2026-07-11b**: real pure
  shared regions contain zero divergences to read (`divergence_signature.py`);
  as a fingerprint, one-swap GAK gives zero events with p≈0.10 — soft tension.
  Same statistic bounds swaps-per-letter: P(zero events) < 1/300 for k≥2 →
  pairwise letter-shuffle disagreement is at the one-top-swap minimum, or the
  family is wrong (sharpens Lymm's tentative ≤4-swap allomorph bound).
- External cross-check: `github.com/hansborr/noita-eye-puzzle-scratchpad` (found
  via the practice-cipher thread, reviewed 2026-07-11b) independently quantifies
  the same information wall (G3 leak ceiling: ~13× short to pin one S83 element,
  ~7× under the near-identity prior, 98.6–99.9% undecidable) and reports 0 robust
  isomorph violations (G2). Practice known-plaintext challenges (Lymm's
  generator, 1/2/3 swaps) are local in `corpus/files/1522526192400470056_*`.
- External leverage: crib / plaintext language (Finnish?) / Nolla-side PRNG
  keystream (needs exact generator + seed; 2^32) — i.e. new information, not search.

## Construction search (2026-07-11; details: docs/Construction search — session 2026-07-11.md)

- A null-calibrated fingerprint harness rejects the proposed move-top-to-k XGAK
  as a combined explanation; arbitrary-base one-top-swap GAK remains the best
  tested structural fit. Lag 4 is compatible with it but not identifying.
- Exhaustive scans close all 6,806 affine bases and exact `poro` Fisher-Yates
  seeds 1..100,000 (best scores 144.2/149.8: null-like, not ~1,600 crack-like).
- A new 119-anchor shifted-repeat objective is strong at the true synthetic key,
  but loses signal beyond ~8–12 swaps. Real 41/119 vs isomorph-preserving null
  39/119 is overfit-scale. It is a local polisher, not a random-start bridge.
- Independent audit of all 29 public `gummikana` repos finds no cipher/key: the
  card link is thematic; MemoBinTester is static 52-card bit-offset search and
  `VectorShuffle` is an unused generic utility.

## Geometry construction search (2026-07-12; details: docs/Geometry construction search — session 2026-07-12.md)

- `geometry_base_scan.py` exactly tested 2,613,504 base permutations obtained by
  affine steps along every reflected, axis-permuted, and serpentine traversal of
  the glyphs' native three-digit base-5 geometry.
- Best score was **159.70**, null-like versus ~1,600 for a correct synthetic base
  and below the prior 185.43 blind overfit. Its 266/266 aligned score is common
  cancellation (13.5% of random bases); shifted repeats were only 35/119.
- This closes the direct grid-ordering construction prior. It does not exclude an
  arbitrary hand permutation or a more elaborate geometry algorithm.
