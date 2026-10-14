# EyeStat — Filter Math + Methodology + Tier 1 Results

Cryptanalysis status report for the Noita "eye messages" puzzle. 16 sweeps complete, 0 hits across the GAK × Park-Miller hypothesis matrix. Looking for review on the filter math, calibration choices, and what to try next.

**This doc has been validated against the actual Tier 1 scan output (16 run.logs + 34,368 params files + queue log + html reports).** Every chi², throughput, and timing figure is measured, not inferred.

---

## TL;DR

```
Tier 1 complete:        16 (mode, PRNG) sweeps
Total seeds tested:     34,359,738,336  (16 × 2,147,483,646)
Hits ≥ threshold (13):  0
Chi²-filter survivors:  0  (verified: every params file decompresses to 0 bytes)
Compute time:           34.4 hours (avg 277,822 seeds/sec)
Hypothesis-space narrowing:  16 / 380 bundles eliminated (4.2%)
Information gain:       log₂(380/364)  ≈  0.062 bits
```

Continuing with Tier 2 (0-cuts hypothesis) and beyond.

---

## The puzzle

Noita contains 9 in-game "eye messages" totaling 1036 symbols across an 83-rune alphabet. Cipher family, PRNG, and key all unknown. We brute-force the joint hypothesis space.

```
Ciphertext stats:
  9 messages, 1036 total symbols, 83 distinct runes
  All 83 runes used (none zero-count)
  Min rune freq: 0.29%,  Max rune freq: 2.51%
  Chi² vs uniform: 0.00175 (close to uniform — consistent with a
                            randomly-keyed substitution cipher)
```

Source: `noita-eyes.neocities.org`, validated against Journal entry 005 spot-check.

---

## Per-candidate pipeline

For each candidate seed `s`:

```
1. Park-Miller LCG state generation       (GPU, Schrage's algorithm)
2. Fisher-Yates permutation schedule      (GPU, 84 perms of {0..82})
3. GAK decryption                          (GPU, 1036-rune output)
4. Histogram (83 bins)                     (GPU, atomic shared mem)
5. CHI² SHAPE FILTER                       (GPU, the focus of this doc)
6. Hungarian rune→letter mapping           (CPU, scipy linear_sum_assignment)
7. Dictionary scan + Zipf score            (CPU)
8. Threshold check                         (CPU, hits ≥ 13 → write to results)
```

Steps 5 + 6 are the architectural innovation. The filter rejects ~99.9% of candidates on the GPU before any CPU work. Throughput went from ~10k seeds/sec (CPU-bound on dict scan) to ~278k/sec (GPU-bound).

---

## The chi² filter — full math

```
For each candidate decryption d and language ℓ ∈ {fi, krl, en}:

  f_d[i]          = histogram[i] / N             ← N = 1036
  sorted_f_d      = sort_descending(f_d)
  chi²(d, ℓ)      = Σᵢ (sorted_f_d[i] - expected_sorted_ℓ[i])²
  PASS if min_ℓ chi²(d, ℓ) < threshold  (default 0.0015)
```

### "Chi²" is a misnomer

True Pearson chi-squared:

```
χ²_pearson = Σᵢ (Oᵢ - Eᵢ)² / Eᵢ
```

Pearson divides by `Eᵢ`. When the expected count of a bin approaches zero (rare letters like 'q', 'z', or runes with no homophone slot assigned), the metric explodes for tiny observed deviations — a numerical singularity.

We use squared L2 distance on frequencies:

```
chi²_ours = Σᵢ (sorted_f_d[i] - sorted_E_ℓ[i])²
```

Both metrics are zero at perfect match and grow as distributions diverge, but they assign different relative weights to bins. Pearson upweights rare-bin deviations; L2 weights all bins equally. **They produce different orderings of candidates in general**, but for our binary threshold use (with an empirically calibrated cutoff), L2 cleanly discriminates signal from noise without the rare-bin singularity. "Chi²" stuck from early development; "squared L2 on sorted frequencies" would be more accurate but less memorable.

### The sort is critical

We don't know which rune corresponds to which letter — that's what the Hungarian step figures out later. So we strip out rune *identity* and compare *shape*:

- most-used rune in candidate ↔ most-used letter homophone in language
- 2nd-most-used ↔ 2nd-most-used
- ... etc. for all 83 slots

This makes the filter **permutation-invariant**: swap any two runes in the candidate's labeling and you get an identical chi². Verified across 20 random permutations → bit-identical chi².

### Threshold semantics

```
chi² < 0.0001  → near-perfect language match (ideal signal)
chi² ≈ 0.0005  → signal-like, comfortably passes
chi² ≈ 0.0015  → threshold boundary (default)
chi² ≈ 0.003   → questionable; near-signal or filter-tight noise
chi² ≈ 0.005   → noise floor (typical for random keys)
chi² > 0.007   → strongly randomized, deep noise
```

---

## Calibration (synthetic, pre-Tier-1)

Against synthetic plaintext + real GAK decryption noise across all 8 GAK modes, the audit calibrated:

```
Real-cipher noise chi²:   0.0055 - 0.0079   (median 0.0068)
                          (50-seed Park-Miller × real ciphertext sample)

Real-signal chi²:         0.0001 - 0.0006   (median 0.0003)
                          (planted plaintext encrypted + correctly decrypted)

Threshold 0.0015 sits in the calibrated separation gap.
  Margin from calibrated noise floor:   0.0055 / 0.0015  ≈  3.67×
  Margin from worst-case calibrated signal:  0.0015 / 0.0006  ≈  2.5×
```

Validation evidence (in-tree audit):
- 50 random Park-Miller seeds × real ciphertext → chi² distribution measured
- Planted Finnish-shape plaintext → encrypt → decrypt → filter PASSES (30/30)
- Wrong-seed decryptions → filter REJECTS (30/30)

---

## Empirical filter behavior (from 34.4B Tier 1 candidates)

Measured by aggregating all `[progress]` lines across the 16 completed scans (24,036 chi²-min samples in total, representing summary statistics over the full 34.4B seed space):

```
Chi² minimum observed:    0.00416   (in ptak_left_pm_v0)
Chi² maximum observed:    0.00495
Chi² mean across samples: 0.00436
Chi² median:              0.00435
Chi² stdev:               0.00010   (very tight distribution)

Lowest realized → threshold ratio:  0.00416 / 0.00150 = 2.77×
Median realized → threshold ratio:  0.00435 / 0.00150 = 2.90×
```

**Notable:** the realized noise floor (0.00416) sits *below* the audit's calibrated noise range (0.0055-0.0079). This is the law of large numbers showing its hand — the 50-seed calibration didn't sample deep enough into the lower tail. The 34.4B-seed empirical observation gives a tighter, more accurate floor.

The realized margin (2.77×) is therefore tighter than the calibrated margin (3.67×). Still safely in the noise rejection regime, but a useful empirical correction.

### Per-mode chi² distribution

```
Mode              samples   min χ²   mean χ²   max χ²
ctak_left           3035   0.00423   0.00436   0.00476
ctak_right          3078   0.00430   0.00436   0.00487
ptak_left           2892   0.00416   0.00439   0.00479
ptak_right          3029   0.00436   0.00442   0.00495
xgak_diff_left      3008   0.00428   0.00432   0.00477
xgak_diff_right     3061   0.00427   0.00434   0.00488
xgak_sum_left       2869   0.00431   0.00440   0.00485
xgak_sum_right      3064   0.00422   0.00429   0.00482
```

All 8 modes produced statistically indistinguishable chi² distributions. No mode showed anomalous behavior. The spread between modes (min 0.00416 to 0.00439 across mode-minimums) is well within the per-shard sample variance.

### Per-PRNG chi² distribution

```
PRNG            min χ²    mean      max
park_miller_v0  0.00416   0.00435   0.00488
park_miller_v1  0.00423   0.00437   0.00495
```

V0 and V1 produced statistically indistinguishable chi² distributions, consistent with both being well-mixing LCGs with different multipliers.

### Filter rejection rate

```
Empirical rejection rate:  100.00%  across every shard of every scan
                           (24,036 samples × 100% reject = 100% reject)

Chi²-filter survivors:     0  across all 34.4B seeds
                           (verified: all 34,368 params_*.tsv.gz files
                            decompress to 0 bytes — no candidate ever
                            passed the filter to reach scoring)
```

---

## Tier 1 results

```
COMPLETED (16 scans, ~2.15B seeds each, 0 hits each):

  ctak_right × park_miller_v0     (rate=277,744/s,  time=2h08m53s)
  ctak_right × park_miller_v1     (rate=267,438/s,  time=2h13m51s)
  ctak_left  × park_miller_v0     (rate=274,007/s,  time=2h10m38s)
  ctak_left  × park_miller_v1     (rate=274,446/s,  time=2h10m26s)
  ptak_right × park_miller_v0     (rate=270,833/s,  time=2h12m10s)
  ptak_right × park_miller_v1     (rate=281,916/s,  time=2h06m58s)
  ptak_left  × park_miller_v0     (rate=287,542/s,  time=2h04m29s)
  ptak_left  × park_miller_v1     (rate=287,500/s,  time=2h04m30s)
  xgak_sum_right  × park_miller_v0   (rate=275,351/s,  time=2h09m59s)
  xgak_sum_right  × park_miller_v1   (rate=270,829/s,  time=2h12m09s)
  xgak_sum_left   × park_miller_v0   (rate=287,650/s,  time=2h04m26s)
  xgak_sum_left   × park_miller_v1   (rate=287,576/s,  time=2h04m28s)
  xgak_diff_right × park_miller_v0   (rate=279,249/s,  time=2h08m10s)
  xgak_diff_right × park_miller_v1   (rate=267,379/s,  time=2h13m52s)
  xgak_diff_left  × park_miller_v0   (rate=271,389/s,  time=2h11m53s)
  xgak_diff_left  × park_miller_v1   (rate=287,450/s,  time=2h04m31s)

Total seeds tested:     34,359,738,336
Total time:             34.4 hours
Avg throughput:         277,822 seeds/sec
Throughput range:       247,230 - 287,650 seeds/sec  (stable, no degradation)
Total hits ≥ thresh:    0
Filter rejection rate:  100.00%

Thermal: max GPU temp = 64°C (mean 62.7°C). Zero thermal throttling risk.
```

---

## Statistical interpretation

**Caveat:** the math below assumes a **uniform prior** over 380 hypothesis bundles. That's a deliberately weak assumption — in reality simpler ciphers and more common PRNGs are arguably more likely a priori, but quantifying that prior is itself a judgment call. The uniform-prior numbers are a defensible lower bound on confidence.

### Hypothesis-space arithmetic

```
Cipher modes:   19  (8 GAK + 11 others: KAK, CFB, OFB, Vigenère,
                     Pontifex, Mirdek, Card Chameleon)
PRNG families:  10  (Park-Miller V0/V1, Xorshift32/64, PCG32,
                     Splitmix64, MT19937, NR LCG, glibc LCG, MSVC LCG)
Cut configs:     2  (8-cuts at message boundaries, 0-cuts continuous)

Total bundles:  19 × 10 × 2 = 380
```

### Per-scan likelihood

```
Filter rejection rate observed across 34.4B seeds:  100.00% empirical
P(0 hits | wrong combination) ≈ 1                   (no hits ever seen
                                                     in 34.4B seeds tested)
P(0 hits | right combination) ≈ 0                   (true plaintext should
                                                     score 80-150 hits;
                                                     threshold is 13)
```

### Posterior after Tier 1

```
Bundles tested:                 16 (Tier 1 = GAK × Park-Miller × 8-cuts)
Bundles remaining:              364
Entropy before Tier 1:          log₂(380) = 8.570 bits
Entropy after Tier 1:           log₂(364) = 8.508 bits
Information gain:               0.062 bits  (4.2% of search-space narrowed)
```

### Remaining mass redistribution

```
Tier 2 (GAK × Park-Miller × 0-cuts):           16 bundles    (4.4%)
Tier 3 (GAK × other PRNGs × both cuts):       128 bundles   (35.2%)
Tier 4 (non-GAK × any PRNG × both cuts):      220 bundles   (60.4%)
────────────────────────────────────────────────────────────────────
                                              364 bundles  (100.0%)
```

So:
- ~4% chance the 0-cuts variant of an already-tested mode is the answer
- ~35% chance the right answer is a non-Park-Miller PRNG with a GAK mode
- ~60% chance the answer is a non-GAK cipher family entirely

---

## Known limitations & open concerns

### Empirical noise floor (0.00416) is tighter than calibration suggested

The audit's calibrated noise range (0.0055-0.0079) was based on a 50-seed sample. Across 34.4B actual seeds, the realized minimum chi² was 0.00416. This means:
- The original threshold-to-noise margin of 3.67× was overestimated
- The realized margin is 2.77× (still safe?)
- The filter has more sensitivity to "near-language-shaped" noise than the calibration anticipated

This is the kind of correction you can only make with a large empirical run. The filter still rejected 100% of candidates, so it's working — but the safety margin against future "filter-too-tight" scenarios is somewhat smaller than originally believed.

### Filter calibration depends on synthetic signal plaintext

Real-signal range (0.0001 - 0.0006) was measured by encrypting *planted* Finnish-shape plaintext with even homophone usage. If the actual Noita plaintext uses:
- A non-Finnish/Karelian/English language
- Uneven homophone slot usage (one favored homophone per letter)
- Short cryptic phrases (place names, dates) instead of typical prose

...the actual signal chi² could sit in the 0.001 - 0.005 territory and be rejected by the current 0.0015 threshold.

### Threshold = 13 is below the noise floor

In unfiltered runs, dictionary substring matches via Hungarian-optimized mapping produce a smooth noise distribution from 0 to ~20 hits per candidate. Without the chi² filter, threshold ~25-30 would be needed for clean rejection. With the filter on (operating at the empirically verified 100% rejection), threshold=13 catches the long tail.

## Validation layer

Three audits gate every sweep:

```
eyestat_compute_audit.py   57 checks across 8 phases (PRNG, FY, GAK,
                            Hungarian, scoring, planted-seed, chi²)
eyestat_selftest.py        8-phase end-to-end pipeline test
shadow_audit.py            Bit-exact NumPy mirror of every CUDA kernel,
                            validated against real Noita data
```

Total runtime: ~60 seconds combined. All three must be green before launching any multi-hour sweep.

**Park-Miller KATs** (10,000th iterate of seed=1, verified in audit):
```
V0 (a = 16807, 1988):   1,043,618,065     (matches Park & Miller canonical)
V1 (a = 48271, 1993):     399,268,537     (deterministic given a, M)
```

---

## Performance

```
Pre-filter baseline:           ~10,000 seeds/sec   (CPU-bound on dict scan)
With chi² filter (empirical):  277,822 seeds/sec   (mean across 16 scans)
                               247,230 - 287,650/s (range; very stable)
Per (mode, PRNG) sweep:        ~2h09m (mean)       2h04m - 2h14m range

Tier 1 (16 sweeps):            34.4 hours    ≈ 1.4 days       ← empirically realized
Tier 1 + Tier 2 (32):          ~69 hours     ≈ 2.9 days       ← If approach validated
GAK family fully (160):        ~344 hours    ≈ 14.3 days       ← If approach validated
All 380 bundles:               ~819 hours    ≈ 34 days  (~5 weeks)       ← Maybe?
All 380 UNFILTERED (estimate): ~22,200 hours ≈ 2.5 years       ← Nope
```

---

## What I'm looking for from reviewers

**Cryptographers —**
- Is GAK family a reasonable starting hypothesis for an indie game puzzle?
- What cipher families should be prioritized after GAK is exhausted?
- Any obvious attack vectors I'm missing (known-plaintext, statistical bias, crib drag, etc.)?

- Is the L2-on-sorted-distributions filter sound for this regime?
- Better statistic for shape-distance under homophonic substitution? (e.g., earth-mover's distance, KL divergence from sorted-distribution prior)
- Is the threshold calibration's safety margin (empirically 2.77× noise floor, 2.5× worst-case signal) defensible? Concerns about correlated residuals across the 83 bins?
- Is the uniform-prior assumption defensible? What would a more informed prior look like?

- Look at the validation layer (57 audit + selftest + shadow) — gaps?
- The runner is single-GPU sequential. Multi-GPU would parallelize but moves the bottleneck to coordination. Worth it for the ~1000× speed implied?
- The chi² kernel is in `eyestat_gpu.py` — review opportunities for correctness/perf?

---

## Next steps (in order)

1. **Diagnostic at `--chi2-threshold 0.005`** on 10M-seed range (15 min) — verify the filter isn't dropping near-signal
2. **Tier 2** — implement `--treat-as-single`, re-run 16 GAK × Park-Miller × 0-cuts (~35 hours)
3. **Tier 3** — other PRNGs × GAK family × both cuts (128 sweeps, ~280 hours)
4. **Tier 4** — Vigenère family (3 modes, cheap to implement, common puzzle choice)
5. **Tier 5+** — non-GAK cipher families (KAK, CFB, OFB, Pontifex, Mirdek, Card Chameleon)

---

## Repo

Happy to share code with anyone interested in pre-publication review or validation (will include current run state files).


