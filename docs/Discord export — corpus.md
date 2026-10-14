# Discord export → corpus (silmä research channels)

Local export of the Noita eye-research Discord, converted to a lean text corpus.
Built 2026-07-11. Parser: `parse_export.py` (re-run if the export is refreshed).

## What's here

- `eyes/*.json` — raw DiscordChatExporter export, 96 files, 139 MB, ~59.7k messages.
  - 4 main channels (category **Palapeli Huoneet**): `silmä-cryptography` (31.6k msgs,
    the primary research channel), `silmä-novel` (21k), `pata-huone` (5.5k), `silmä-introduction`.
  - 92 forum threads (category **silmä-secrets-storehouse**): one topic each
    (challenges, practice ciphers, GAK work, map/lore theories, tools).
- `corpus/threads/<slug>.md` — one readable, chronological text file per thread.
  Format per message: `[YYYY-MM-DD HH:MM] author` then content, then `📎`
  attachment lines and `(react: …)`. 139 MB JSON → **11 MB greppable text.**
- `corpus/manifest.json` / `manifest.md` — index of all threads (id, category,
  msg count, attachment count, date span, top authors). `manifest.md` is grouped
  by category and sorted by activity — start here.
- `corpus/attachments.tsv` — every attachment: thread, category, msg id, ts,
  author, filename, bytes, url. 3,138 rows.
- `corpus/files/` — downloaded attachment bodies (see below).

## Export limitations (verified)

- **No reply/reference field** in this export config → there is no reply graph,
  only chronological order. Quote-context must be inferred from timestamps/content.
- **Attachments are URL-only in the JSON** (not embedded). The CDN urls are signed
  and **expire ~10–22 h after export** (this export: valid until 2026-07-11/12).
  → We downloaded bodies while live; see `corpus/files/`. After expiry the urls in
  the corpus/tsv are dead — re-export from Discord (with attachment download on)
  to refresh.

## Downloaded attachment bodies (`corpus/files/`)

Filenames are `<msgid>_<originalname>` (matches `attachments.tsv`). Fetched
2026-07-11 before url expiry. Total attachment set was 2.6 GB (2,907 images 1.96 GB,
44 media 504 MB, 32 data 124 MB, 155 text/code 12 MB).

- **All 169 text/code/data files** (.txt/.py/.json/.csv/.md/.zip/.pdf/.docx/.xlsm/…)
  — the ciphertexts, practice-cipher payloads, analysis scripts, and documents
  referenced in discussion. **Verified intact** (151/153 exact size, 2 benign +bytes).
- **~2,000 images** also grabbed opportunistically (mostly discussion screenshots +
  some cipher/diagram images). `corpus/files/` totals ~1.5 GB.
- **Not fetched:** remaining ~950 images and the 44 media files (mp4/wav, 504 MB).
  Their urls are in `attachments.tsv` but are now expired — re-export to get them.

## Suggested entry points for analysis (next session)

The README already summarizes the solved cryptographic model (non-commutative GAK /
deck cipher, A83/S83) distilled from these channels. The corpus is for mining
*detail* the summary dropped and *new* leverage (cribs, plaintext-language guesses,
solved practice ciphers as known-plaintext calibration). High-value threads:

- `group-ciphertext-autokey-with-hidden-state-*` (213 msgs, 64 att) — the GAK
  formalization thread.
- The GAK-attack threads: `a-solvable-gak-*`, `another-solvable-gak-*`,
  `practice-cipher-for-a-known-plaintext-attack-on-a-large-group-gak-*`,
  `gctak-24-001-*` — known-plaintext practice cases to calibrate the solver.
- `silmä-cryptography-*.md` — the firehose; grep it for terms (isomorph, crib,
  Finnish, deck, shuffle, transposition, seed, PRNG) rather than reading linearly.
- The many `practice-cipher-*` threads — each is a designed cipher with a known
  construction; useful as solver test fixtures.

## First mining pass (2026-07-11)

This pass read the GAK practice threads and the final days of the main
`silmä-cryptography` channel. The useful result is one new ciphertext statistic,
one concrete crib-attack pattern, and a developer-code lead. None is a crack.

### Verified: a lag-4 equality excess

Setanta reported 26 cases of `CT[i] == CT[i+4]` across the nine messages, versus
about 12 expected for uniform independent symbols. This reproduces exactly from
`trigrams.json`: 26 matches among 1,000 comparisons (naive binomial upper-tail
`p = 0.000296`). A fixed-seed null test that independently shuffled symbols *within
each message* 20,000 times found:

- 4/20,000 shuffles with at least 26 matches specifically at lag 4 (`p = 0.0002`);
- 32/20,000 with a maximum of at least 26 anywhere over lags 1–50
  (`multiple-lag p = 0.0016`); null maximum quantiles 18 (median), 21 (95%),
  24 (99%), and 26 (99.9%).

So the bump is worth modeling and is not just an uncorrected scan over lags. It
does **not** identify the cipher mechanism. The proposed explanation—a
move-top-to-position-*k* deck operation—is only a candidate XGAK construction;
the community had not shown that it produces the lag-4 excess independently of
the plaintext-to-index assignment. Source discussion:
[`silmä-cryptography`, 2026-07-10](../corpus/threads/silmä-cryptography-817530812454010910.md)
(search for `distance-4` or `26`).

Next useful test: compare the complete lag histogram, not only lag 4, under
(a) the existing `gak.py` generator, (b) move-top-to-*k* XGAK, and (c) matched
within-message permutation nulls. Vary plaintext and letter-to-*k* mappings to
measure whether lag 4 is structural or key/plaintext-specific.

### Practice ciphers: what transfers to an eye crib attack

The solved small-group examples establish a workable pipeline:

1. use gap patterns/isomorphs to infer generators and group structure;
2. expand a repeated crib through any pre-encoding;
3. backtrack over possible hidden states, propagating the state and rejecting a
   branch when repeated plaintext symbols require inconsistent actions;
4. treat solutions related only by hidden-state choice as equivalent.

Torben's demonstrated case used a repeated `number system` crib, ASCII modulo 64
encoded as two octal digits, a group of order 96 with hidden subgroup of order 8,
and eight candidate starting states. The implementation is local at
[`crib_attack_demo.cpp`](../corpus/files/1517991189276786779_crib_attack_demo.cpp);
the full discussion and recovered plaintext are in
[`Another solvable GAK`](../corpus/threads/another-solvable-gak-1498805023931633744.md).
The earlier die/Morse example is in
[`A solvable GAK`](../corpus/threads/a-solvable-gak-1486461163901554821.md).

The transfer limit is decisive: these attacks assume the group/generators and a
crib (often its location) are already known. The eye case lacks the base
permutation *and* the plaintext actions, and A83/S83 is vastly less restrictive
than the small practice groups. The known-plaintext deck exercises also supplied
the base permutation, so they do not solve the actual unknown-base problem. See
[`known-plaintext large-group practice`](../corpus/threads/practice-cipher-for-a-known-plaintext-attack-on-a-large-grou-1522526192400470056.md)
and the negative two-swap result in
[`2-swap.md`](../corpus/files/1523369900897206272_2-swap.md).

### Developer-code lead: cards and deterministic shuffles

The export's newest substantive lead is Petri Purho's public `gummikana` projects:

- `MemoBinTester` scans triplets of positions in a Mnemonica memorized-card stack,
  packs their red/black bits into numbers, and searches for offsets with distinct
  outputs. It is an intriguing earlier example of **deck + triplets → symbols**, but
  there is no demonstrated connection to the eyes.
- The older `poro` engine contains a seeded Fisher–Yates `VectorShuffle` using
  `CLGMRandom`/MINSTD. Community members note that random game-code shuffles tested
  previously were too mixing-heavy to reproduce the observed shared sections.

Local attachment summaries:
[`MEMOBINTESTER.md`](../corpus/files/1525118512782245908_MEMOBINTESTER.md) and
[`gummikana_repo_field_notes.md`](../corpus/files/1525304424975569050_gummikana_repo_field_notes.md).
The latter is AI-generated field notes and must be verified against source before
any claim is promoted. The card connection suggests a targeted source audit, not
a key or a plaintext.

### Cribs and language: still unknown

No supported eye-message crib was found. The corpus explicitly says the language
is unknown and that isomorphs/allomorphs constrain the *repeat structure*, not the
words. A Finnish `Lumikki`/Snow White line and Finnish-folklore guesses reportedly
fit one tentative move-top-to-*k* search better than English guesses, but the author
warned that many nonsense texts also fit. Do not use these as scoring ground truth.

### Ranked continuation

1. Reproduce and characterize the lag-4 excess under candidate deck families.
2. Port the small-group crib backtracker into a group-agnostic test harness, but
   retain explicit switches for known group, generators, base permutation, crib,
   location, and pre-encoding so experiments do not silently assume eye unknowns.
3. Audit the original `MemoBinTester` and `poro` source, especially permutation
   conventions and RNG seeding; test exact constructions against shared-section,
   no-double, isomorph, and lag-distribution fingerprints.
4. Mine the main channel for actual proposed eye cribs and record each with author,
   date, assumed language/encoding, tested mechanism, and falsification status.
