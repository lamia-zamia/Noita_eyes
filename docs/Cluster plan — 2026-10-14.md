# Cluster plan — 2026-10-14 (8× A100 handoff)

Audience: the agent that receives this repository on an 8-GPU cluster. Read
`README.md`, `AGENTS.md`, and `docs/Research audit — 2026-10-02.md` first.

## 0. What the GPUs can and cannot buy

Read this before running anything. Running blind compute on the real
ciphertext is not on its own a plan.

- **Cannot:** random-start search for an arbitrary base `B` in S83. Local
  recovery needs a start within about 6–8 transpositions of the true `B`.
  Random starts are about 45 transpositions away. The fraction of S83 inside
  that basin is roughly 1e-100, so 1000× more annealing does not change this.
  Track 1 measures this claim on the cluster instead of assuming it.
- **Can:** (a) exhaustively close *finite* construction hypotheses (seeded PRNG
  shuffles, geometric/affine families, initial-deck/pivot variants); (b) run
  large calibration studies that turn "data-starved" into measured curves
  (recovery-vs-budget, crib-length-needed); (c) rapidly test a *catalog* of
  plaintext cribs once a known-plaintext key solver exists. (c) is the route
  most likely to produce a solve. It needs information, so the cluster's job
  there is to make testing each candidate fast and calibrated.

The nodes also have many CPU cores. SAT/CSP work and fingerprint simulations go
there, not on the GPUs.

## 1. Ground rules (honesty controls)

1. **Planted test before each real run.** For every search, first plant a known
   key in a synthetic corpus built by `gak.make_plaintexts` (real lengths and
   shared-section structure) and show the search finds it at the budget you plan
   to spend on the real data. If the planted key is not found, do not run on the
   real data.
2. **Matched null for each real run.** Use the same search, the same budget, and
   a shuffled or isomorph-preserving null corpus (see `gak_attack.real`,
   `gak_repeat_attack`). Report the real score against the null distribution,
   not against a single null.
3. **Freeze the success criteria before looking.** A crack means a score near the
   ~1,600 true-key level (null/overfit is about 145–185), a low-cardinality
   r-stream (about 26–40 distinct slots, not 82–83), and readable text after
   slot→letter assignment. Being a few sigma above the null with gibberish is
   overfit noise.
4. **Verify on the CPU reference.** Rescore each GPU "hit" with
   `gak_attack.score_of` and `decode` (CPU, exact) before reporting it.
5. **Make every job resumable.** Write a JSON checkpoint per (job, range, GPU)
   under `checkpoints/`, record half-open ranges, and record the code version and
   parameters in the checkpoint.
6. Keep **observation / community claim / hypothesis / reproduced result**
   separate in every note (AGENTS.md rule).
7. **Log every step in `docs/Cluster log.md`.** Append-only, newest entry at the
   bottom, using the entry template in that file. Log every action, not only
   long runs: setup, benchmarks, code changes, planted tests, real runs, nulls,
   aborted or failed jobs, and decisions with their reasons. Write the entry when
   a job starts (command, parameters, git commit, GPUs, expected duration) and
   complete it when the job ends (result numbers, checkpoint path, verdict).
   Commit and push the log and checkpoints at least every few hours and after
   every finished job, so the record survives losing the cluster. Never edit or
   delete past entries. If an entry was wrong, add a correction entry that points
   to it.

## 2. Coverage that already exists (do not repeat)

Scores use the `eyedata.Corpus` entropy objective with pivot 0 and an identity
initial deck. All results are null-like.

| Family | Range / size | Best | Checkpoint |
|---|---|---:|---|
| affine `B[x]=ax+b` | 6,806 | 144.18 | `base_scan_affine.json` |
| geometry traversals × affine | 2,613,504 | 159.70 | `base_scan_geometry.json` |
| msvc1 Fisher-Yates | seeds [0, 1e8) | 167.68 | `base_scan_gpu_msvc1.json` |
| msvc2 | [0, 1e8) | 169.41 | `base_scan_gpu_msvc2.json` |
| poro (CLGMRandom) | [0, 1e8) (0 clamps to 1) | 166.45 | `base_scan_gpu_poro.json` |
| msvc1 / msvc2 Unix-epoch | [1483228800, 1640995200) | 166.45 / 168.54 | `*_epoch.json` |
| date-shaped seeds | see file | null-like | `base_scan_date_seeds.json` |
| blind anneal (pivot 0) | 4 restarts | 185.43 | `gak_real.json` |

Not yet covered: the **poro epoch range**; every family at **pivot ≠ 0 or a
non-identity initial deck**; and every PRNG/shuffle algorithm other than the three
above.

## 3. Phase 0 — bring-up (≤1 h)

1. Set up Python ≥3.11 with numpy and CUDA torch. Run the checks in AGENTS.md, then
   `python base_family_scan_gpu.py selftest` on one GPU. CPU/GPU parity must be
   exact.
2. Benchmark the candidates/s per GPU for `base_family_scan_gpu.score_batch` at
   several batch sizes. Record the numbers in this file's results section. All
   later budget estimates use this measured rate.
3. Add a multi-GPU launcher (one process per GPU with `CUDA_VISIBLE_DEVICES`,
   disjoint ranges, one checkpoint per shard). `remote_seed_scan.py` was removed
   because it would have repeated completed ranges. Do not recreate it as it
   was.

## 4. Track 1 — Calibration: what does a cluster budget buy? (GPUs 0–1, ~1 day)

Goal: a measured **P(recover planted key) vs. search budget** curve. This turns
the "data-starved" claim into a number at cluster scale.

- Port the annealer to a batched GPU parallel-tempering search (thousands of
  chains, swap moves on `B`, a K-ladder as in `gak_attack.STAGES`). Reuse the
  batched decode in `base_family_scan_gpu.py`.
- Planted corpora: ≥20 hidden keys × 3 plaintext regimes (English text as in
  `gak.TEXT`, a Finnish text, and a 36-symbol letters+digits stream).
- Budgets: 1e9, 1e10, 1e11, and 1e12 evaluations, or the measured cluster-day
  ceiling.
- Also measure partial recovery: the fraction of `B` entries correct at the end.
  A nonzero trend with budget would be new information.
- **Gate:** if recovery stays at 0/60 at the top budget, record the result and run
  no blind search on the real data. If recovery is >0, run the same search on the
  real data with matched nulls (Rules 1–3).

## 5. Track 2 — Exhaustive construction catalog (GPUs 2–5, days)

Low prior, but each family can be **closed exactly**, and that is a good use of
idle GPUs.

- **Generators** (each needs a CPU reference implementation verified against the
  real library output before scanning):
  - Python 3 `random.seed(int)` + `random.shuffle` (getrandbits/_randbelow) and
    Python 2 `random.shuffle`;
  - numpy `RandomState(seed).permutation`;
  - C++ `std::mt19937` + `std::shuffle` (libstdc++ and MSVC differ:
    `uniform_int_distribution` is implementation-defined, so do both);
  - LuaJIT `math.randomseed` / `math.random` (Tausworthe; Noita runs LuaJIT);
  - glibc `rand`/`random`, Java `Random`, .NET `System.Random`;
  - the existing msvc1/msvc2/poro.
  - Shuffle variants: forward and backward Fisher-Yates, `rand() % n` vs. scaled,
    and sort-by-random-key.
- **Construction variants per seed:** B only; initial deck S then B from one
  stream; B then S. S≠identity means output pivot `q=S[0]` with conjugated base
  (audit §1C), so implement pivot/deck handling in the batched decoder rather
  than assuming pivot 0.
- **Ranges:** full 32-bit for every generator (Python's int seed is arbitrary, so
  scan [0, 2^32) plus string seeds from a lore wordlist built from `corpus/threads`
  and Noita terms). Also finish the poro epoch range.
- **Pivot re-runs of the closed families:** affine (6,806 × 83) and geometry
  (2.6M × 83) at all 83 pivots, which is cheap. The seeded families at all pivots
  only after the per-seed-variant scans.
- Prefilter at K≈30 (first 30 positions per message), then full-score the top
  candidates. Validate the prefilter with a planted seeded key: it must survive
  the cut.
- Budget: estimate `seeds × variants / measured_rate` before launching. Run in the
  order poro epoch → Python3 → LuaJIT → MSVC/libstdc++ mt19937 → the rest.

## 6. Track 3 — Known-plaintext key solver + crib catalog (GPUs 6–7 + CPUs)

This is the route most likely to produce a solve. Known plaintext turns `B` from a
search into a constraint problem.

1. **Build an unknown-key known-plaintext solver.** `solve_practice.py` is
   known-key decoding only (it is given the true affine B), so it does not
   qualify. Recommended approach: exact simulation of the minimal GAK with `B`
   and the slots `r_a` as unknowns, encoded either as SAT/CSP (CPU, e.g. CaDiCaL
   or OR-Tools CP-SAT) or as a GPU lazy-assignment DFS that fixes `B` entries as
   the forward simulation needs them. Use the generic form
   `c_i = B^(i+1)(r_a)` (about 78% exact in the first 30 positions) only as a
   heuristic, not as a hard constraint.
2. **Calibrate on Lymm's practice ciphers.** Use `corpus/files/1522526192400470056_*`
   (1/2/3-swap ciphertexts + generator), `1497100695323807838_gak_puzzle.zip`, and
   `1522647388999782419_lymm_gak2_solution.zip`. Recover `B` without being given
   it.
3. **Crib-length curve (the key deliverable).** On synthetics, find the
   minimum known-plaintext length and placement (e.g. the 24-symbol shared
   header of messages 0–2, the 5-symbol {3..8} header, the island regions)
   at which (a) the correct crib is distinguishable from wrong cribs and
   (b) the full key is recovered. Report the false-accept rate for wrong
   cribs. This tells the community exactly what kind of crib is worth
   looking for.
4. **Crib catalog run.** Build `cribs/catalog.json` with provenance for every
   entry: community guesses mined from `corpus/threads` (grep "crib", "plaintext",
   "starts with", "Finnish"), lore phrases, English/Finnish/Latin candidates, and
   candidates with the numeric indicator at position 0. Test only cribs at or
   above the calibrated length. Rank them by solver consistency and report
   against the wrong-crib false-accept rate.

## 7. Track 4 — Model-coverage items from the audit (CPUs, parallel)

- **A. Affine chainer with conflict certificates** (audit §1A): SAT/SMT over F83
  labels with provenance per equation; test perfect vs. trimmed isomorphs.
- **B. Three-category XGAK** (audit §1B): forward/inverse model, round-trip
  test, and fingerprints in `construction_fingerprints.py` against minimal GAK,
  move-top-to-k, and random partitions of equal size. Freeze the criteria first.
  Cluster CPUs allow 1e4–1e5 trials per model.
- **C. Selection-matched fingerprint simulations** (audit §3): rerun the
  divergence/zero-event statistic with the same region-selection procedure
  applied to the simulations, at 1e5 trials, so the swap-count bound becomes
  proper model-selection evidence.

## 8. Deliverables and stop rules

- Each track writes `docs/<Track> — session <date>.md` (results, nulls, exact
  commands, and what is now closed) and a resumable checkpoint. Update `README.md`
  only with conclusions.
- Stop a track when its gate fails. Report null results as closures with exact
  coverage. A null result is a useful outcome.
- If anything crack-like appears, stop all searches, verify it on the CPU
  reference, decode all nine messages, and report before doing anything else.

## Removed — don't reintroduce

- `solver.py` / `solver_gpu.py` and the 16-model A–E grind, with its
  checkpoints, logs, and `.bat` launchers. The commutative/periodic models were
  killed by the isomorph algebra (README). The shared loader now lives in
  `eyedata.py`.
- `remote_seed_scan.py`: its queue repeated completed msvc2/poro ranges
  (audit §4). Coverage is now in §2 above.
- Superseded CPU seed-scan checkpoints (poro 1..10k, msvc1 0..1M). The GPU 1e8
  scans cover them.

Archive of removed files: `D:\Noita_eyes_archive\` and
`D:\Noita_eyes_archive_2026-10-14.zip` on the original PC. These are not in the
repo.

## Results (fill in on the cluster)

- Phase 0 measured rate:
- Track 1 curve:
- Track 2 closures:
- Track 3 practice recovery / crib-length curve:
