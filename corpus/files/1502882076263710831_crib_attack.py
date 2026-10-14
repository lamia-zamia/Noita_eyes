#!/usr/bin/env python3
"""
crib_attack.py — Linguistic ranker for candidate Noita eye-message cribs

Continues MrJakobLaich's work from journal entries 073-075, addressing the
bottleneck identified in entry 074:

    "Edge coloring is saturated. No further pruning of crib placements is
    possible without going beyond edge colors. Future attack methods should
    use either linguistic models or the full GAK state evolution."

This tool implements the "linguistic models" branch. Given a wordlist and
the ciphertext data, it scores candidate (word, msg, position) placements
by:

    1. Word frequency in English and Finnish (Petri's native language).
       Uses the wordfreq library (Zipf scale, log10 occurrences-per-billion).
    2. Compound decomposition (e.g., "arrowtrap" → "arrow" + "trap").
       Boosts game-relevant compound words wordfreq doesn't know directly.
    3. Length bonus (per entry 091, L >= 5 cribs are reliably constraining;
       L >= 7 give meaningful linguistic discrimination).
    4. Position bonus for high-interest regions per the journal:
       - GROUP_A skeleton positions 12-22 (msgs 0,1) — "the sweet spot"
       - Pair (0,1) FLO 4-4-4-13 region positions 25-49
       - Universal positions 1-2 (all 9 share)
    5. Cross-message validity check: a crib in a shared-prefix region must
       apply consistently to all messages in the group (the cipher's
       structural property).

This tool does NOT replicate MrJakob's full edge-coloring filter — that
requires the original 1.78M wordlist + algorithm + cipher-state propagation
infrastructure. Instead it complements it: feed any candidate set in,
get a linguistic ranking out.

What success looks like: the top 100 candidates should include real
plaintext fragments. The journal-named candidates (attempts, assigns,
agreeable, arrowtrap, threetimes, bloomshot) are good baseline tests —
they should score in the top ~5%.

Usage:
    # Score candidates from system dictionary (default: /usr/share/dict/words)
    python3 crib_attack.py

    # Use a specific wordlist
    python3 crib_attack.py --wordlist words.txt

    # Length filter (entry 091 recommends L>=5)
    python3 crib_attack.py --min-length 5 --max-length 15

    # Multi-language scoring (English + Finnish + German)
    python3 crib_attack.py --languages en,fi,de

    # Output top N candidates and write full JSON
    python3 crib_attack.py --top 50 --output candidates.json

    # Test the journal's named words to see where they land
    python3 crib_attack.py --benchmark
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Frequency-data backend selection
# ---------------------------------------------------------------------------
# We support three frequency-data backends, in priority order:
#   1. wordfreq library (best quality; installed via pip in a venv)
#   2. freq_data.json shipped alongside this script (top 8k English +
#      3k Finnish, generated from wordfreq one-time; no Python deps needed)
#   3. System dictionary /usr/share/dict/words (apt: wamerican). Binary
#      known/unknown signal only — no real frequency information.
#
# The Ubuntu out-of-the-box experience uses backend 2 (the JSON file) since
# wordfreq isn't apt-packaged. Backend 3 is the absolute-minimum fallback.

try:
    from wordfreq import zipf_frequency, top_n_list
    _WORDFREQ_AVAILABLE = True
except ImportError:
    _WORDFREQ_AVAILABLE = False
    zipf_frequency = None
    top_n_list = None

_FREQ_DATA = None
_SYSTEM_DICT = None  # lazy-loaded set of words from /usr/share/dict/words
_EXTRA_WORDLISTS = None  # lazy-loaded {lang: set(words)} from extra_words_*.txt.gz
_CURATED_WORDS = set()  # populated by load_wordlist when noita_wordlist.txt loads
_WORDFREQ_LANGS = None  # cache of languages wordfreq actually supports


def _get_wordfreq_supported_langs(languages):
    """Filter `languages` to those wordfreq actually has data for. Cached.

    Without this, calling zipf_frequency('foo', 'krl') triggers an internal
    pathlib.glob over wordfreq's data dir on every call (~5ms each), turning
    a 1-second scoring run into a 12-minute one when 'krl' is in --languages.
    """
    global _WORDFREQ_LANGS
    if _WORDFREQ_LANGS is None:
        if _WORDFREQ_AVAILABLE:
            try:
                from wordfreq import available_languages
                _WORDFREQ_LANGS = set(available_languages("best").keys())
            except Exception:
                _WORDFREQ_LANGS = set()
        else:
            _WORDFREQ_LANGS = set()
    return [l for l in languages if l in _WORDFREQ_LANGS]


def _load_embedded_freq_data():
    """Load freq_data.json or freq_data.json.gz from the same directory."""
    global _FREQ_DATA
    if _FREQ_DATA is not None:
        return _FREQ_DATA
    here = Path(__file__).parent
    # Prefer uncompressed; fall back to gzipped (3x smaller)
    plain = here / "freq_data.json"
    gz = here / "freq_data.json.gz"
    try:
        if plain.exists():
            with open(plain) as f:
                _FREQ_DATA = json.load(f)
            return _FREQ_DATA
        if gz.exists():
            import gzip
            with gzip.open(gz, "rt") as f:
                _FREQ_DATA = json.load(f)
            return _FREQ_DATA
    except Exception as e:
        print(f"  Warning: failed to load frequency data: {e}", file=sys.stderr)
    _FREQ_DATA = {}  # mark as attempted
    return _FREQ_DATA


def _load_extra_wordlists():
    """Load auxiliary wordlists from extra_words_<lang>.txt or
    extra_words_<lang>.txt.gz files alongside this script. These are
    "binary known" sources without real Zipf frequency data — words found
    here score a baseline 3.0.

    Currently bundled:
      - extra_words_fi: Finnish words from everyfinnishword (Kotus)
        + apertium-fin-krl <l> entries (~92k words total)
      - extra_words_krl: Karelian words from apertium-fin-krl <r>
        entries (~1.9k words)

    To add more languages: drop a new extra_words_<lang>.txt or
    extra_words_<lang>.txt.gz next to the script. One word per line; lines
    starting with # are comments. Plain .txt is preferred when present.

    Returns dict {lang: set(words)}. Empty dict if no files present.
    """
    global _EXTRA_WORDLISTS
    if _EXTRA_WORDLISTS is not None:
        return _EXTRA_WORDLISTS
    _EXTRA_WORDLISTS = {}
    here = Path(__file__).parent
    import gzip

    # Map lang -> path. Prefer plain .txt over .txt.gz when both exist.
    candidates_by_lang = {}
    for path in here.glob("extra_words_*.txt"):
        stem = path.name[len("extra_words_"):-len(".txt")]
        if stem:
            candidates_by_lang[stem] = path
    for path in here.glob("extra_words_*.txt.gz"):
        stem = path.name[len("extra_words_"):-len(".txt.gz")]
        if stem and stem not in candidates_by_lang:
            candidates_by_lang[stem] = path

    for lang, path in candidates_by_lang.items():
        try:
            opener = (gzip.open if path.suffix == ".gz" else open)
            with opener(path, "rt", encoding="utf-8", errors="ignore") as f:
                words = set()
                for line in f:
                    line = line.split("#", 1)[0].strip().lower()
                    if line and line.isalpha():
                        words.add(line)
                _EXTRA_WORDLISTS[lang] = words
        except Exception as e:
            print(f"  Warning: failed to load {path.name}: {e}", file=sys.stderr)
    return _EXTRA_WORDLISTS


def _load_system_dict():
    """Lazy-load the system dictionary as a set."""
    global _SYSTEM_DICT
    if _SYSTEM_DICT is not None:
        return _SYSTEM_DICT
    for p in ("/usr/share/dict/words", "/usr/share/dict/american-english",
              "/usr/share/dict/british-english"):
        if Path(p).exists():
            try:
                with open(p, encoding="utf-8", errors="ignore") as f:
                    _SYSTEM_DICT = set(line.strip().lower() for line in f
                                       if line.strip().isalpha())
                return _SYSTEM_DICT
            except Exception:
                continue
    _SYSTEM_DICT = set()
    return _SYSTEM_DICT


def get_backend():
    """Return a label describing which frequency backend will be used."""
    parts = []
    if _WORDFREQ_AVAILABLE:
        parts.append("wordfreq")
    fd = _load_embedded_freq_data()
    if fd:
        en_n = len(fd.get("en", {}))
        fi_n = len(fd.get("fi", {}))
        parts.append(f"freq_data.json ({en_n:,} en + {fi_n:,} fi)")
    extras = _load_extra_wordlists()
    if extras:
        ex_str = ", ".join(f"{lang}={len(w):,}" for lang, w in sorted(extras.items()))
        parts.append(f"extras ({ex_str})")
    sd = _load_system_dict()
    if sd:
        parts.append(f"system_dict ({len(sd):,})")
    if parts:
        return " + ".join(parts)
    return "no frequency data — scoring will be near-zero"


# ---------------------------------------------------------------------------
# Constants from the journal
# ---------------------------------------------------------------------------

# High-interest position regions per the journal.
# Format: (msg_indices, position_start, position_end_exclusive, label, weight).
#
# Region msg_sets reflect actual shared-prefix structure of the data:
# msgs {0,1,2} share positions 1-24 inclusive (per derive_prefix_groups).
# Pair (0,1) has the FLO/13-position differential alignment in positions 25-49,
# which is a CT coincidence outside the shared-prefix group, not a true shared
# prefix — that region is pair-specific.
HIGH_INTEREST_REGIONS = [
    (frozenset(range(9)), 1, 3,
        "all-9 universal share (positions 1-2)", 1.5),
    (frozenset([0, 1, 2]), 12, 23,
        "GROUP_A skeleton sweet spot, msgs 0/1/2 (entry 075)", 3.0),
    (frozenset([0, 1, 2]), 3, 12,
        "GROUP_A early shared range, msgs 0/1/2", 1.8),
    (frozenset([0, 1]), 25, 50,
        "Pair (0,1) FLO 4-4-4-13 region (entry 075)", 2.5),
    (frozenset([0, 1]), 37, 50,
        "Pair (0,1) 13-position consecutive agreement (entry 075)", 3.0),
]

# Journal's named candidate words for benchmark scoring (entry 073).
JOURNAL_CANDIDATES = [
    "attempts", "assigns", "agreeable", "assumes", "attempt", "attract",
    "arrowtrap", "threetimes", "bloomshot",
]

# Common Noita lore vocabulary (compound parts) for compound decomposition.
# Boost compound words that decompose into game-relevant parts. Includes
# confirmed in-game text words (devoted, seeker, watcher, etc.) and Finnish
# lore (noita, sampo, kolmi, etc.).
NOITA_LORE_PARTS = {
    # Spell / wand mechanics
    "arrow", "trap", "bloom", "shot", "spell", "wand", "potion", "spark",
    "bolt", "magic", "mana", "curse", "blood", "fire", "water", "earth",
    "air", "lightning", "death", "void", "alchemy", "stone", "philosopher",
    "tree", "knowledge", "essence", "moon", "sun", "creator", "noita",
    "gold", "silver", "iron", "crystal", "rune", "mind", "soul", "heart",
    "eye", "evil", "holy", "sacred", "ancient", "secret", "hidden",
    "three", "times", "seven", "nine", "thirteen", "first", "last", "great",
    # In-game altar / pillar text
    "devoted", "seeker", "true", "wisdom", "watcher", "watching", "watch",
    "eternal", "life", "deserve", "rubedo", "nigredo", "albedo",
    "refreshing",
    # Eye / vision
    "eyes", "see", "seek", "behold", "witness", "observer", "vision",
    "sight", "view", "gaze", "stare",
    # Cosmology / structure
    "world", "mountain", "deep", "above", "below", "beyond", "within",
    "infinite", "eternal", "forever", "never", "always",
    # Finnish lore
    "sampo", "nolla", "mina", "hiisi", "kolmi", "silma", "kalevala",
    "vainamoinen", "ilmarinen", "lemminkainen", "louhi",
    # Direction / position
    "north", "south", "east", "west",
    # Action verbs
    "find", "finds", "found", "search", "discover", "reveal", "hide",
    "open", "close", "lock", "unlock", "summon", "invoke", "banish",
    # Mystical / lore concepts
    "god", "gods", "demon", "spirit", "ghost", "phantom", "soul",
    "ritual", "sacred", "profane", "blessed", "cursed",
    # Specific Noita compounds
    "trigram", "glyph", "rune", "sigil", "tablet",
}


# ---------------------------------------------------------------------------
# Data loading and prefix tree derivation
# ---------------------------------------------------------------------------

def load_ciphertexts(path):
    """Load CT data from noita_eye_data.json."""
    with open(path) as f:
        d = json.load(f)
    return d["ciphertexts"], d.get("message_lengths") or [len(c) for c in d["ciphertexts"]]


def derive_prefix_groups(ciphertexts):
    """
    For each contiguous shared-prefix region, return (msg_indices, p_start, p_end).
    Two messages are in the same group at position p iff they share their CT
    history from position 1..p (under the cipher's shared-prefix structural
    property: shared CT history with shared upstream PT means matched key state,
    and matched future PT continues to produce matched CT).

    Returns a list of {msgs: frozenset, start: int, end: int (exclusive)}.
    """
    n_msgs = len(ciphertexts)
    max_len = max(len(c) for c in ciphertexts)
    groups = []

    # Walk position by position. At each position, partition messages by their
    # CT chain so far. A group is a maximal interval [p_start, p_end) over
    # which a particular set of messages have identical CT.
    active = [(frozenset(range(n_msgs)), 1, None)]  # (msgs, p_start, p_end_to_be_set)

    for p in range(1, max_len):
        new_active = []
        for msgs, p_start, _ in active:
            # Filter to messages still in range
            in_range = frozenset(m for m in msgs if p < len(ciphertexts[m]))
            if len(in_range) < 2:
                # Group dissolves; emit if it had width
                if p_start < p:
                    groups.append({"msgs": msgs, "start": p_start, "end": p})
                continue
            # Partition by ct[p]
            buckets = defaultdict(set)
            for m in in_range:
                buckets[ciphertexts[m][p]].add(m)
            # Any subgroup with size >= 2 continues; size==1 dissolves
            continued_subgroups = []
            for ct_val, members in buckets.items():
                if len(members) >= 2:
                    continued_subgroups.append(frozenset(members))
            # If exactly one subgroup of the same composition continues, the
            # group keeps going. Otherwise emit the old group (with width if
            # any) and start new sub-groups.
            if len(continued_subgroups) == 1 and continued_subgroups[0] == msgs:
                new_active.append((msgs, p_start, None))
            else:
                if p_start < p:
                    groups.append({"msgs": msgs, "start": p_start, "end": p})
                for sub in continued_subgroups:
                    new_active.append((sub, p, None))
        active = new_active

    # Emit any remaining open groups
    for msgs, p_start, _ in active:
        end = max_len
        if p_start < end:
            groups.append({"msgs": msgs, "start": p_start, "end": end})

    # Deduplicate (a sub-group entry may already cover a range)
    seen = set()
    unique = []
    for g in groups:
        key = (g["msgs"], g["start"], g["end"])
        if key not in seen:
            seen.add(key)
            unique.append(g)
    return unique


# ---------------------------------------------------------------------------
# Word scoring
# ---------------------------------------------------------------------------

def freq_score(word, languages):
    """Maximum Zipf frequency across languages. Returns (score, best_language).

    Backend cascade (each falls through if it returns 0):
      1. wordfreq library (real Zipf for trained languages)
      2. embedded freq_data.json[.gz] (real Zipf, top-N per language)
      3. extra_words_<lang>.txt.gz (binary known/unknown, baseline 3.0)
      4. system dictionary (binary known/unknown for English, baseline 3.0)

    Notable behavior: a word known to wordfreq with zipf=0 (truly unknown to
    its corpus) DOES fall through to backends 3 and 4. This means low-frequency
    Finnish words from extras get a 3.0 score even if wordfreq doesn't know
    them. Without this fall-through, the 92k-word Kotus list would only
    contribute candidate generation, not scoring.
    """
    word = word.lower()

    # Backend 1: wordfreq library
    if _WORDFREQ_AVAILABLE:
        best = 0.0
        best_lang = None
        for lang in _get_wordfreq_supported_langs(languages):
            try:
                z = zipf_frequency(word, lang)
                if z > best:
                    best = z
                    best_lang = lang
            except Exception:
                continue
        if best > 0:
            return best, best_lang

    # Backend 2: embedded freq_data.json (real Zipf)
    fd = _load_embedded_freq_data()
    if fd:
        best = 0.0
        best_lang = None
        for lang in languages:
            tab = fd.get(lang)
            if tab is None:
                continue
            z = tab.get(word, 0) / 100.0  # stored as int(zipf*100)
            if z > best:
                best = z
                best_lang = lang
        if best > 0:
            return best, best_lang

    # Backend 3: extra wordlists (binary known, baseline 3.0)
    extras = _load_extra_wordlists()
    if extras:
        for lang in languages:
            words = extras.get(lang)
            if words is not None and word in words:
                return 3.0, lang

    # Backend 4: system dictionary (binary known/unknown)
    sd = _load_system_dict()
    if sd and word in sd:
        return 3.0, "system_dict"  # flat baseline for known English words

    return 0.0, None


def compound_decompose(word, languages, min_part_len=3):
    """Try all 2-way and 3-way splits; return best (sum_zipf, parts) found.
    A compound only counts if all parts have Zipf >= 2 (some recognition).
    Works with any frequency backend."""
    if len(word) < 2 * min_part_len:
        return 0.0, None

    best_sum = 0.0
    best_parts = None

    # 2-way splits
    for i in range(min_part_len, len(word) - min_part_len + 1):
        a, b = word[:i], word[i:]
        za, _ = freq_score(a, languages)
        zb, _ = freq_score(b, languages)
        # Both parts must be recognizable
        if za >= 2 and zb >= 2:
            # Lore parts get a boost
            if a in NOITA_LORE_PARTS:
                za += 1
            if b in NOITA_LORE_PARTS:
                zb += 1
            total = za + zb
            if total > best_sum:
                best_sum = total
                best_parts = (a, b)

    # 3-way splits (only for longer words)
    if len(word) >= 3 * min_part_len:
        for i in range(min_part_len, len(word) - 2 * min_part_len + 1):
            for j in range(i + min_part_len, len(word) - min_part_len + 1):
                a, b, c = word[:i], word[i:j], word[j:]
                za, _ = freq_score(a, languages)
                zb, _ = freq_score(b, languages)
                zc, _ = freq_score(c, languages)
                if za >= 2 and zb >= 2 and zc >= 2:
                    total = za + zb + zc
                    if a in NOITA_LORE_PARTS:
                        total += 1
                    if b in NOITA_LORE_PARTS:
                        total += 1
                    if c in NOITA_LORE_PARTS:
                        total += 1
                    if total > best_sum:
                        best_sum = total
                        best_parts = (a, b, c)

    return best_sum, best_parts


def score_word(word, languages, curated_boost=3.0):
    """Compute the linguistic score for a word.

    Combines:
      - Direct Zipf frequency (max across languages)
      - Compound decomposition (boosts game-relevant compounds)
      - Length bonus (per entry 091, longer cribs are stronger)
      - Curated boost: if the word appears in noita_wordlist.txt, add
        curated_boost to its score (default +3 = roughly equivalent to one
        Zipf level of frequency, enough to surface lore words above generic
        dictionary entries without dominating compounds).

    Returns dict with all components for diagnostic display.
    """
    direct_zipf, lang = freq_score(word, languages)
    compound_zipf, parts = compound_decompose(word, languages)

    # Length contribution: 1 point per char above 4 (matches L>=5 threshold)
    length_bonus = max(0, len(word) - 4) * 0.5

    # The score takes the max of direct vs compound (decomposition only helps
    # if better than direct), plus length bonus.
    base = max(direct_zipf, compound_zipf * 0.7)  # discount compounds vs direct

    # Curated-list boost
    is_curated = word in _CURATED_WORDS
    boost = curated_boost if is_curated else 0.0

    total = base + length_bonus + boost

    return {
        "word": word,
        "length": len(word),
        "direct_zipf": direct_zipf,
        "direct_lang": lang,
        "compound_zipf": compound_zipf,
        "compound_parts": parts,
        "length_bonus": length_bonus,
        "curated": is_curated,
        "curated_boost": boost,
        "score": total,
    }


# ---------------------------------------------------------------------------
# Position scoring
# ---------------------------------------------------------------------------

def position_bonus(msg_idx, start_pos, end_pos):
    """Bonus for placement in a high-interest region per the journal."""
    bonus = 0.0
    matched_labels = []
    for msgs, r_start, r_end, label, weight in HIGH_INTEREST_REGIONS:
        if msg_idx in msgs and start_pos >= r_start and end_pos <= r_end:
            bonus += weight
            matched_labels.append(label)
    return bonus, matched_labels


def find_placements(word, ciphertexts, msg_lengths):
    """Yield (msg_idx, start_pos, end_pos_exclusive) for every position the
    word could fit. Position 0 is excluded — the journal's GROUP_A pair
    starts at pos 1, and pos 0 is the per-message "identifier" CT that's
    distinct in real data.
    """
    L = len(word)
    if L == 0:
        return []
    placements = []
    for msg_idx in range(len(ciphertexts)):
        msg_len = msg_lengths[msg_idx]
        for start in range(1, msg_len - L + 1):
            placements.append((msg_idx, start, start + L))
    return placements


# ---------------------------------------------------------------------------
# Wordlist loading
# ---------------------------------------------------------------------------

DEFAULT_WORDLIST_PATHS = [
    "/usr/share/dict/words",
    "/usr/share/dict/american-english",
    "/usr/share/dict/british-english",
]


def _load_curated_words_into_set():
    """Populate _CURATED_WORDS from noita_wordlist.txt (next to this script)
    if present. Idempotent. Returns the count loaded.

    This is called from both load_wordlist (auto-source mode) AND from
    benchmark and from the user-wordlist path, so the curated boost applies
    consistently regardless of how candidates enter the pipeline.
    """
    curated_path = Path(__file__).parent / "noita_wordlist.txt"
    if not curated_path.exists():
        return 0
    n_added = 0
    with open(curated_path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.split("#", 1)[0].strip().lower()
            if line and line.isalpha():
                if line not in _CURATED_WORDS:
                    _CURATED_WORDS.add(line)
                    n_added += 1
    return n_added


def load_wordlist(path, min_length, max_length, languages=None,
                  ascii_only=False):
    """Read a wordlist, normalize, filter by length, dedupe.

    Source priority:
    - If `path` is provided: use that file exclusively (user explicit choice)
    - Otherwise: combine all available sources, including the system dict
      (typically English) and any non-English language vocabulary from
      freq_data.json that matches `languages`.

    The auto-augmentation ensures that --languages en,fi actually surfaces
    Finnish candidates: the system dict alone is English-only, so without
    this we'd never score any Finnish compounds.

    If ascii_only=True, words containing characters outside [a-z] are dropped.
    Useful when the cipher's alphabet is suspected ASCII-only.
    """
    if languages is None:
        languages = ["en", "fi"]

    # Populate _CURATED_WORDS from noita_wordlist.txt regardless of which
    # source mode we're using. This way, even when --wordlist is provided,
    # any words in the user's wordlist that overlap with the curated list
    # still receive the curated-boost during scoring.
    n_curated_loaded = _load_curated_words_into_set()

    def passes(w):
        if not (min_length <= len(w) <= max_length):
            return False
        if not w.isalpha():
            return False
        if ascii_only and not w.isascii():
            return False
        return True

    candidates = []

    # User-provided wordlist: trust it exclusively as the candidate source
    # (but curated boost still applies via _CURATED_WORDS, populated above)
    if path is not None:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                w = line.strip().lower()
                if passes(w):
                    candidates.append(w)
        print(f"  Wordlist source: {path}", file=sys.stderr)
        if n_curated_loaded:
            print(f"  Curated boost set: noita_wordlist.txt "
                  f"({n_curated_loaded:,} entries available for boost)",
                  file=sys.stderr)
    else:
        # Auto-build from all available sources
        sources_used = []

        # System dictionary (apt: wamerican) — usually English
        sys_dict_path = None
        for p in DEFAULT_WORDLIST_PATHS:
            if Path(p).exists():
                sys_dict_path = p
                break
        if sys_dict_path:
            with open(sys_dict_path, encoding="utf-8", errors="ignore") as f:
                added = 0
                for line in f:
                    w = line.strip().lower()
                    if passes(w):
                        candidates.append(w)
                        added += 1
                sources_used.append(f"{sys_dict_path} ({added:,} words)")

        # wordfreq top-N for each requested language (when wordfreq available)
        if _WORDFREQ_AVAILABLE:
            for lang in _get_wordfreq_supported_langs(languages):
                added = 0
                try:
                    for w in top_n_list(lang, 50000):
                        if passes(w):
                            candidates.append(w)
                            added += 1
                except Exception:
                    continue
                sources_used.append(f"wordfreq top-50000 {lang} ({added:,} words)")

        # Embedded freq_data.json — fills in non-English vocabulary that the
        # system dict lacks, AND covers all languages without wordfreq installed
        fd = _load_embedded_freq_data()
        if fd:
            for lang in languages:
                tab = fd.get(lang)
                if not tab:
                    continue
                added = 0
                for w in tab.keys():
                    if passes(w):
                        candidates.append(w)
                        added += 1
                sources_used.append(f"freq_data.json {lang} ({added:,} words)")

        # Extra wordlists — extra_words_<lang>.txt.gz files. These add
        # comprehensive Finnish (Kotus) and Karelian (Apertium) vocabulary
        # that wordfreq doesn't cover.
        extras = _load_extra_wordlists()
        if extras:
            for lang in languages:
                wl = extras.get(lang)
                if not wl:
                    continue
                added = 0
                for w in wl:
                    if passes(w):
                        candidates.append(w)
                        added += 1
                sources_used.append(f"extra_words_{lang}.txt.gz ({added:,} words)")

        # Curated Noita-specific wordlist: also include as candidates (in
        # addition to populating _CURATED_WORDS earlier for boost purposes).
        # Filter through passes() since they need to obey length / ascii rules.
        added = 0
        for w in _CURATED_WORDS:
            if passes(w):
                candidates.append(w)
                added += 1
        if n_curated_loaded > 0:
            sources_used.append(f"noita_wordlist.txt ({added:,} curated words "
                                f"after length/ASCII filter)")

        if not sources_used:
            print("  ERROR: no wordlist available. Install wamerican via apt "
                  "('sudo apt install wamerican'), provide --wordlist, or "
                  "ship freq_data.json[.gz] alongside this script.",
                  file=sys.stderr)
            sys.exit(1)

        for s in sources_used:
            print(f"  Wordlist source: {s}", file=sys.stderr)

    # Always include journal-named candidates explicitly
    for w in JOURNAL_CANDIDATES:
        if passes(w):
            candidates.append(w)

    return list(dict.fromkeys(candidates))  # dedupe, preserve order


# ---------------------------------------------------------------------------
# Main ranking pipeline
# ---------------------------------------------------------------------------

def _precompute_placement_bonuses(ciphertexts, msg_lengths, max_word_len):
    """Build a lookup table: (msg_idx, length, start_pos) -> (bonus, regions).
    Computed once, used for every word. Avoids re-running position_bonus's
    region-overlap check 9000 times per word."""
    table = {}
    for msg_idx in range(len(ciphertexts)):
        msg_len = msg_lengths[msg_idx]
        for L in range(1, max_word_len + 1):
            for start in range(1, msg_len - L + 1):
                end = start + L
                bonus, regions = position_bonus(msg_idx, start, end)
                table[(msg_idx, L, start)] = (bonus, regions, end)
    return table


def rank_candidates(words, ciphertexts, msg_lengths, languages,
                    score_threshold, max_per_word=3, curated_boost=3.0):
    """Score every word once, drop below-threshold words, then for surviving
    words find their best `max_per_word` placements.

    Returns a globally-sorted list of candidate placements.
    """
    print(f"  Scoring {len(words):,} words...", file=sys.stderr)
    word_scores = {}
    for i, w in enumerate(words):
        if i % 10000 == 0 and i > 0:
            print(f"    scored {i:,}/{len(words):,}", file=sys.stderr)
        ws = score_word(w, languages, curated_boost=curated_boost)
        if ws["score"] >= score_threshold:
            word_scores[w] = ws

    print(f"  {len(word_scores):,} words above linguistic threshold "
          f"{score_threshold} (kept)", file=sys.stderr)
    n_curated = sum(1 for ws in word_scores.values() if ws.get("curated"))
    if n_curated:
        print(f"    of which {n_curated} are from noita_wordlist.txt "
              f"(curated boost +{curated_boost})", file=sys.stderr)

    # Precompute placement bonuses for every (msg_idx, length, start_pos).
    # ~9 msgs × 16 lengths × ~1000 starts = ~144k entries; ~1s to build.
    if word_scores:
        max_word_len = max(ws["length"] for ws in word_scores.values())
    else:
        max_word_len = 0
    print(f"  Precomputing placement bonuses (max_len={max_word_len})...",
          file=sys.stderr)
    pb_table = _precompute_placement_bonuses(ciphertexts, msg_lengths, max_word_len)

    candidates = []
    print(f"  Generating top-{max_per_word} placements per word...",
          file=sys.stderr)
    for word, ws in word_scores.items():
        L = ws["length"]
        # Find best max_per_word placements without building intermediate dicts
        # for each. We collect lightweight tuples, sort, then build dicts only
        # for the keepers.
        placements_lite = []
        for msg_idx in range(len(ciphertexts)):
            msg_len = msg_lengths[msg_idx]
            for start in range(1, msg_len - L + 1):
                pb, regions, end = pb_table[(msg_idx, L, start)]
                placements_lite.append((ws["score"] + pb, msg_idx, start, end,
                                       pb, regions))
        placements_lite.sort(key=lambda p: -p[0])
        for total, msg_idx, start, end, pb, regions in placements_lite[:max_per_word]:
            candidates.append({
                "word": word,
                "msg": msg_idx,
                "start": start,
                "end": end,
                "length": L,
                "score": round(total, 3),
                "linguistic_score": round(ws["score"], 3),
                "position_bonus": round(pb, 3),
                "regions": regions,
                "direct_zipf": ws["direct_zipf"],
                "direct_lang": ws["direct_lang"],
                "compound_parts": ws["compound_parts"],
                "compound_zipf": round(ws["compound_zipf"], 3) if ws["compound_zipf"] else 0,
                "curated": ws.get("curated", False),
            })

    candidates.sort(key=lambda c: -c["score"])
    return candidates


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

def print_top(candidates, n, ciphertexts):
    """Pretty-print the top N candidates."""
    print(f"\n=== TOP {min(n, len(candidates))} CANDIDATES ===\n", file=sys.stderr)
    for i, c in enumerate(candidates[:n], 1):
        word_str = c["word"]
        if c["compound_parts"]:
            word_str = f"{c['word']} = " + "+".join(c['compound_parts'])
        regions = ", ".join(c["regions"]) if c["regions"] else "—"
        marker = "★" if c.get("curated") else " "
        ct_slice = ciphertexts[c["msg"]][c["start"]:c["end"]]
        print(f"  {i:3d}.{marker} score={c['score']:5.2f}  "
              f"msg{c['msg']} pos{c['start']:3d}-{c['end']-1:<3d}  "
              f"L={c['length']:2d}  '{word_str}'", file=sys.stderr)
        print(f"        zipf={c['direct_zipf']:.2f}({c['direct_lang']})  "
              f"compound_zipf={c['compound_zipf']:.2f}  "
              f"regions: {regions}", file=sys.stderr)
        print(f"        ct: {ct_slice}", file=sys.stderr)


def benchmark(ciphertexts, msg_lengths, languages, curated_boost=3.0):
    """Score the journal's named candidate words to validate the ranker.

    Loads noita_wordlist.txt into _CURATED_WORDS so the benchmark scores
    match what the main pipeline would produce (curated boost included).
    """
    n = _load_curated_words_into_set()
    if n:
        print(f"\n(loaded {n} curated words from noita_wordlist.txt for boost)",
              file=sys.stderr)
    print("\n=== BENCHMARK: journal-named candidates ===\n", file=sys.stderr)
    print(f"{'word':14s} {'L':>2s}  {'zipf':>5s}  {'cmp_zipf':>8s}  "
          f"{'cur':>3s}  {'best_pos_bonus':>14s}  {'total':>6s}", file=sys.stderr)
    for w in JOURNAL_CANDIDATES:
        ws = score_word(w, languages, curated_boost=curated_boost)
        # Best placement
        best_total = ws["score"]
        best_region = ""
        for msg_idx, s, e in find_placements(w, ciphertexts, msg_lengths):
            pb, regions = position_bonus(msg_idx, s, e)
            total = ws["score"] + pb
            if total > best_total:
                best_total = total
                best_region = regions[0] if regions else ""
        cmp = ws["compound_zipf"]
        cur_marker = "★" if ws.get("curated") else ""
        print(f"{w:14s} {ws['length']:2d}  {ws['direct_zipf']:5.2f}  "
              f"{cmp:8.2f}  {cur_marker:>3s}  {best_total - ws['score']:14.2f}  "
              f"{best_total:6.2f}  {best_region}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def parse_args():
    p = argparse.ArgumentParser(
        description="Linguistic ranker for Noita eye-message crib candidates",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--data", default="noita_eye_data.json",
                   help="Path to ciphertext JSON")
    p.add_argument("--wordlist", default=None,
                   help="Wordlist file (one word per line). Falls back to "
                        "system dictionary or wordfreq vocabulary.")
    p.add_argument("--languages", default="en,fi,krl",
                   help="Comma-separated wordfreq language codes "
                        "(default: en,fi,krl). 'krl' = Karelian (loaded from "
                        "extra_words_krl.txt.gz; not in wordfreq).")
    p.add_argument("--min-length", type=int, default=5,
                   help="Min word length (entry 091 recommends >=5)")
    p.add_argument("--max-length", type=int, default=20,
                   help="Max word length")
    p.add_argument("--score-threshold", type=float, default=4.0,
                   help="Min linguistic score (Zipf-equivalent) for a word "
                        "to generate placements. Default 4.0 (= moderately "
                        "common English/Finnish word OR strong compound).")
    p.add_argument("--max-per-word", type=int, default=3,
                   help="Keep at most N placements per word (default 3). "
                        "Each word's best placements are kept.")
    p.add_argument("--ascii-only", action="store_true",
                   help="Only include words with ASCII a-z characters. The "
                        "Noita cipher's 83-symbol alphabet is unknown; if it "
                        "doesn't include extended Latin (ä, ö, é, etc.), "
                        "non-ASCII words can't be valid PT. Off by default.")
    p.add_argument("--curated-boost", type=float, default=3.0,
                   help="Score boost for words from noita_wordlist.txt "
                        "(default 3.0). Higher values surface curated lore "
                        "words above generic dictionary entries; 0 to disable.")
    p.add_argument("--top", type=int, default=30,
                   help="Number of top candidates to print")
    p.add_argument("--output", default="crib_candidates.json",
                   help="JSON output file (full ranked list)")
    p.add_argument("--output-top", type=int, default=10000,
                   help="Cap on candidates written to --output (default 10000). "
                        "With extra Finnish/Karelian wordlists ~150k candidates "
                        "may pass threshold; the JSON would be ~80MB unless "
                        "capped. Use 0 for no cap (dump all).")
    p.add_argument("--benchmark", action="store_true",
                   help="Score the journal's named candidates and exit")
    return p.parse_args()


def main():
    args = parse_args()

    backend = get_backend()
    print(f"Frequency backend: {backend}", file=sys.stderr)

    # Resolve data path
    data_path = Path(args.data)
    if not data_path.is_absolute():
        data_path = Path(__file__).parent / data_path
    print(f"Loading {data_path}...", file=sys.stderr)
    ciphertexts, msg_lengths = load_ciphertexts(data_path)
    print(f"  {len(ciphertexts)} messages, total {sum(msg_lengths)} positions",
          file=sys.stderr)

    languages = [s.strip() for s in args.languages.split(",") if s.strip()]
    if not languages:
        print(f"ERROR: --languages must contain at least one language code "
              f"(got {args.languages!r})", file=sys.stderr)
        sys.exit(1)
    print(f"  Scoring languages: {languages}", file=sys.stderr)

    # Sanity: warn if no backend can supply scores for the requested languages.
    # wordfreq covers the major ones; freq_data.json has en + fi; extras has
    # whatever extra_words_*.txt.gz files are present.
    wf_supported = _get_wordfreq_supported_langs(languages)
    fd = _load_embedded_freq_data()
    extras = _load_extra_wordlists()
    fd_langs = [l for l in languages if l in fd]
    extra_langs = [l for l in languages if l in extras]
    has_en = "en" in languages  # system_dict provides english baseline
    if not (wf_supported or fd_langs or extra_langs or has_en):
        print(f"  WARNING: no backend supplies any of {languages}. "
              f"Scores will be 0 for nearly all words.", file=sys.stderr)

    # Auto-derive shared-prefix groups for context
    groups = derive_prefix_groups(ciphertexts)
    print(f"  Auto-derived {len(groups)} shared-prefix groups:", file=sys.stderr)
    for g in sorted(groups, key=lambda x: (-(x["end"] - x["start"]),
                                            -len(x["msgs"])))[:6]:
        print(f"    msgs={sorted(g['msgs'])} positions {g['start']}-{g['end']-1} "
              f"({g['end'] - g['start']} positions)", file=sys.stderr)

    if args.benchmark:
        benchmark(ciphertexts, msg_lengths, languages,
                  curated_boost=args.curated_boost)
        return

    print(f"\nLoading wordlist...", file=sys.stderr)
    words = load_wordlist(args.wordlist, args.min_length, args.max_length,
                          languages, ascii_only=args.ascii_only)
    print(f"  {len(words):,} words after length filter "
          f"[{args.min_length}-{args.max_length}]"
          f"{' (ASCII-only)' if args.ascii_only else ''}", file=sys.stderr)

    print(f"\nRanking candidates...", file=sys.stderr)
    candidates = rank_candidates(words, ciphertexts, msg_lengths, languages,
                                 args.score_threshold, args.max_per_word,
                                 curated_boost=args.curated_boost)
    print(f"  {len(candidates):,} (word, position) candidates kept",
          file=sys.stderr)

    print_top(candidates, args.top, ciphertexts)

    # Write JSON output (capped via --output-top to avoid 80+MB files when
    # extras flood the candidate pool)
    out_path = Path(args.output)
    if not out_path.is_absolute():
        out_path = Path.cwd() / out_path
    n_total = len(candidates)
    if args.output_top > 0 and n_total > args.output_top:
        out_candidates = candidates[:args.output_top]
        truncation_note = (f" (truncated from {n_total:,} to top "
                           f"{args.output_top:,}; use --output-top 0 for full list)")
    else:
        out_candidates = candidates
        truncation_note = ""
    with open(out_path, "w") as f:
        json.dump({
            "n_candidates": len(out_candidates),
            "n_candidates_total": n_total,
            "wordlist_size": len(words),
            "score_threshold": args.score_threshold,
            "min_length": args.min_length,
            "max_length": args.max_length,
            "languages": languages,
            "high_interest_regions": [
                {"msgs": sorted(m), "start": s, "end": e, "label": l, "weight": w}
                for m, s, e, l, w in HIGH_INTEREST_REGIONS
            ],
            "candidates": out_candidates,
        }, f, indent=2)
    print(f"\nRanked list written to {out_path}{truncation_note}",
          file=sys.stderr)

    # Quick stats on top candidates
    if candidates:
        print(f"\nQuick stats:", file=sys.stderr)
        in_high_interest = sum(1 for c in candidates[:100] if c["regions"])
        print(f"  Top 100: {in_high_interest} are in high-interest regions",
              file=sys.stderr)
        unique_words = len(set(c["word"] for c in candidates[:100]))
        print(f"  Top 100: {unique_words} unique words", file=sys.stderr)


if __name__ == "__main__":
    main()
