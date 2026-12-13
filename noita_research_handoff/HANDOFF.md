# Noita eyes — developer-code search handoff

13 December 2026. **No real ciphertext search was launched.** This package is a source-backed candidate catalog and tested reference implementation, intended to be dropped into `lamia-zamia/Noita_eyes`. It does not establish that the minimal GAK model, a seeded construction, or Petri's authorship is correct.

## Findings and provenance

| Evidence | Source | Consequence |
|---|---|---|
| `VectorShuffle` is descending Fisher–Yates using a locally seeded `CLGMRandom`. | [Introduced 2017-12-01](https://github.com/gummikana/poro/commit/1036cad24e0dc84908af09de5f3b12a3aec0eb59); [2020 branch vector_utils.h](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/vector_utils/vector_utils.h) | The existing poro scanner is the correct construction for this branch. |
| Local RNG warm-up introduced 2016-02-10; halving large seed introduced 2019-10-04. | [warm-up](https://github.com/gummikana/poro/commit/d6b5388e04315451c55bb0ef60e26d9ecc39757a); [halving](https://github.com/gummikana/poro/commit/873a488ae71b73e70cf8aab06c30526b9ca92bb7); [2020 random.cpp](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/random/random.cpp) | The older default master branch is not authoritative. No-warm floor is redundant across the complete ordinary PM state domain. |
| Integer sampling changed from nearest to floor in September 2014. | [2012 source](https://github.com/gummikana/poro/blob/b18bd50168b969c642ff1b338bbc592cca535aa3/source/utils/random/random.h); [2014 bugfix](https://github.com/gummikana/poro/commit/fd625d355b9be4932ddfa5464d0b16aa5c36d97d) | A new finite family, but low prior: predates the shared shuffle function. |
| Global RNG uses no warm-up; `VectorRandomElement` samples using global `Random`; `VectorRemove` swaps with last then pops. | [2020 random.cpp](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/random/random.cpp); [2020 vector_utils.h](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/vector_utils/vector_utils.h) | A plausible draw-without-replacement construction, equivalent to reversing a no-warm Fisher–Yates result. The composition is hypothetical, not observed in the cipher. |
| `SetRandomSeeds` seeds C rand, global PM and FastRandom; automatic initializer uses `time(NULL)`. FastRandom XORs seed with 12. | [2020 random.cpp](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/random/random.cpp); [2013 change](https://github.com/gummikana/poro/commit/d8290a6b95ffae729b41512a7da6cd2def098af9) | Timestamp prior is grounded in a developer coding habit, not evidence of the actual puzzle seed. XOR12 is a seed relabeling, not a new whole-space family. |
| CardCreator calls `std::random_shuffle` twice, using the same vector. It was built with VC9 (VS2008). | [deckviewer_app.cpp](https://github.com/gummikana/CardCreator/blob/master/Source/deckviewer_app.cpp#L176-L177); [deck_viewer.vcproj](https://github.com/gummikana/CardCreator/blob/master/Build/VC9/deck_viewer.vcproj) | Validate native STL algorithm before extending legacy `msvc1`/`msvc2` scans. The specific modulo mapping is not proven merely by seeing these calls. |
| Noita 1.0 released 2020-10-15; public mention of the eyes on 2020-10-19. | [Nolla presskit](https://www.noitagame.com/press/index.html); [contemporary post](https://www.reddit.com/r/noita/comments/je0udh/) | A rational end to an initial timestamp window, not proof of when the generator was written. |

## Coverage and mathematical reductions

Existing completed ranges in `Noita_eyes/docs/Cluster plan — 2026-10-14.md` and the checkpoint files: `poro`, `msvc1`, `msvc2` [0,100000000); MSVC families also [1483228800,1640995200). Date-shaped seeds were separately tested; full membership of that date list is not reconstructed here, so small duplicate work may remain. The ranges below apply **only** to the old identity-initial-deck, pivot-0 objective and exactly the old generators, not to inverse, changed initial deck, or altered range sampling.

* MSVC state recurrence is mod 2^32; output `(state >> 16) & 32767` ignores bit 31. Two seeds differing by 2^31 remain so after each step because 214013 is odd. This is true even with rejection sampling based on that output. Canonical domain [0,2^31), not [0,2^32). XOR12 merely changes the seed label; use `seed ^ 12` and the coverage ledger if testing a semantic timestamp.
* PM ordinary states: [1,2147483647). Warm-up is the bijection `s -> 16807*s mod 2147483647`. No-warm state s corresponds to warm raw seed `1407677000*s mod 2147483647`. Do not scan both entire domains with identical sampling/order. For raw seeds >= M the 2020 local RNG halves and truncates on first Next(); all map into ordinary states except raw 4294967294 and 4294967295, which both map to state M (test one). Seed zero asserts; the prior scanner clamped it to 1. This is about state equivalence, not proof each state gives a unique permutation.
* Remaining canonical old MSVC ranges, **if** native parity confirms them: [100000000,1483228800), [1640995200,2147483648). No need to search the upper half of uint32.
* Remaining canonical old poro: [100000000,2147483647) and raw seed 4294967294. Initial prioritized epoch window [1512086400,1603152000) is inside that range; subtract it when proceeding to the full complement.
* `poro_global_draw_remove` is reverse of the no-warm floor descending shuffle, not a duplicate of the original base ordering. `B^-1` and `B[B]` also generally change the model candidate. Do not equate different constructions solely because seed IDs coincide. Dedup identical actual B,S within each small candidate batch if desired.

## What the files do

* `developer_candidates.py`: PyTorch batched generators (CPU/CUDA) plus `score_initial_decks` for nonidentity initial deck. `generate(family, seeds)` returns `(B,S)` tensors; `S=None` means identity. No bulk search runner is invoked by this package.
* `search_queue.json`: ordered finite test hypotheses, with half-open ranges, status, and reasons. Tier 0 is the only full-range search I recommend starting with; tier 1 is exploratory and low budget; tier 2 conditional. All are hypotheses, except source facts and coverage statements.
* `reference.cpp` and `reference_vectors.json`: 158 scalar C++ reference permutation fixtures for the 13 candidate types, including boundary seeds. The C++ reference is a separate transcription of the relevant formulas, not compiled original poro or a native MSVC STL. Includes direct draw-and-remove implementation for cross-checking reverse-shuffle equivalence.
* `native_msvc_probe.cpp`: build with actual native VC9 or VC12, if available, to independently resolve `std::random_shuffle`. A historical VS2013 C++/CLI report suggests a different generator; it is not evidence of native compiler behavior. See https://stackoverflow.com/questions/26320612/c-random-shuffle-how-does-it-work. Do not treat `msvc_reject*` as actual MSVC without probe results.

## Run the validation, then plug into your GPU scanner

Copy the Python module and JSON fixtures into the repository root (or add their directory to PYTHONPATH). From that directory:

```sh
python developer_candidates.py selftest
python developer_candidates.py selftest --device cuda
python developer_candidates.py poro_2020_inverse 42 1603065600 --device cuda
```

In `base_family_scan_gpu.py`, add `from developer_candidates import generate, score_initial_decks`. Replace the generator dispatch and scoring call in the scan loop:

```python
bases, initial = generate(family, seeds)
scores = (gpu_score_batch(bases, gc) if initial is None
          else score_initial_decks(bases, initial, gc))
```

Update argparse family choices, preserve half-open seed ranges and use fresh checkpoint IDs including family, scoring objective, initial-deck mode, generator revision and shard. Do not resume a legacy checkpoint under a new family. For baseline `poro_2020`, the existing generator and scanner can already run the prioritized range; use new reference only to validate. For native MSVC probe, compare each line's array to the fixture with matching seed/pass, not just its score.

`B` is slot-to-slot gather order, `S` is slot-to-card initial deck. In the generalized decoder, reset to `S` for every message, not identity, with `pos[S[p]]=p`. Do not confuse inverse B with reversing its array. `poro_2020_shared_initial` and `msvc1_shared_initial` model two separately created copies of the same seeded permutation. `poro_2020_reseed_twice` applies the same deterministic shuffle twice to one vector, yielding B[B], not a continued stream. These are inexpensive constructions to test, not verified historical cipher code.

## Gate before costly work

For each candidate family, plant a key inside a tiny known range on synthetic messages generated with the *same* B,S mechanism and real message lengths/shared structure. Confirm the search finds it; use the existing `gak_attack`/`gak` tooling or extend forward encryption for S. Benchmark the actual scan throughput, not generation alone. Run a matched null with the same candidate count, pruning and scoring. If pruning is used, demonstrate planted-key survival at the chosen cutoff. Only then run the real ciphertext. CPU-rescore hits, use all nine messages, require a coherent decoder and re-encipher exactly. The entropy objective alone can prefer overfit noise; high score is not a solution. Don't launch arbitrary random-start S83 annealing.

## Local verification performed

158 scalar C++ fixture comparisons passed on PyTorch CPU; PM warm/no-warm alias, high-bit MSVC alias, large-seed alias and independent planted/non-planted initial-deck score checks passed. The host has CPU-only PyTorch; CUDA parity, native VC9/VC12 STL parity, actual repo integration and large real/null searches were **not** performed. No repo files were changed.
