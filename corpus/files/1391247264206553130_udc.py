#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universal Deck Cipher Analyzer - 900 variant statistical analysis.
All-in-one implementation with hardcoded configuration.
No fallbacks - program terminates on any error.
Alphabet derived per iteration from generated messages.
FIXED: Deadlock issue resolved by using worker initialization.
UPDATED: Enhanced Metric 3 with delta analysis, added new Metric 5.
"""

import random
import time
import os
import multiprocessing as mp
from dataclasses import dataclass
from typing import Dict, List, Callable, Tuple, Optional
import numpy as np
import pandas as pd
from tqdm import tqdm

# =============================================================================
# CONFIGURATION (hardcoded options)
# =============================================================================

MAX_ITERATIONS = 10000      # Maximum iterations per variant
CHECKPOINT_EVERY = 50     # Save results every N iterations
OUTPUT_DIR = "results"      # Output directory for results
NUM_PROCESSES = 32          # Number of worker processes
DECK_SIZE = 83              # Deck size (0-82)

# =============================================================================
# GLOBAL WORKER STATE (for deadlock fix)
# =============================================================================

CURRENT_BUNDLE = None

def init_worker(bundle):
    """Initialize worker with the message bundle for this iteration."""
    global CURRENT_BUNDLE
    CURRENT_BUNDLE = bundle

# =============================================================================
# DATA SOURCES - MUST WORK OR TERMINATE
# =============================================================================

# Cache for word lists - filled at module level for process sharing
_WORD_CACHE = {}
_NLTK_INITIALIZED = False

def initialize_nltk():
    """Initialize NLTK data only once in the main process."""
    global _NLTK_INITIALIZED
    if _NLTK_INITIALIZED:
        return
    
    print("Downloading NLTK data...")
    import nltk
    # Suppress all NLTK output
    nltk.download('words', quiet=True)
    nltk.download('udhr', quiet=True)
    
    from nltk.corpus import words, udhr
    
    print("Pre-loading word lists...")
    
    # Load English words
    word_list_en = [w.upper() for w in words.words() if w.isalpha() and len(w) > 1]
    if not word_list_en:
        raise RuntimeError("No English words loaded")
    _WORD_CACHE["EN"] = word_list_en
    
    # Load Finnish words
    word_list_fi = [w.upper() for w in udhr.words('Finnish_Suomi-Latin1') if w.isalpha()]
    if not word_list_fi:
        raise RuntimeError("No Finnish words loaded")
    _WORD_CACHE["FI"] = word_list_fi
    
    print(f"Loaded {len(_WORD_CACHE['EN'])} English words and {len(_WORD_CACHE['FI'])} Finnish words")
    _NLTK_INITIALIZED = True

def load_words(lang: str) -> List[str]:
    """Load and cache word lists for the specified language."""
    # If not initialized and cache is empty, try to initialize
    if not _WORD_CACHE and not _NLTK_INITIALIZED:
        # This should only happen in worker processes
        # Import and load silently
        import nltk
        from nltk.corpus import words, udhr
        
        if lang == "EN":
            word_list = [w.upper() for w in words.words() if w.isalpha() and len(w) > 1]
        elif lang == "FI":
            word_list = [w.upper() for w in udhr.words('Finnish_Suomi-Latin1') if w.isalpha()]
        else:
            raise ValueError(f"Unsupported language: {lang}")
        
        if not word_list:
            raise RuntimeError(f"No words loaded for language: {lang}")
        
        _WORD_CACHE[lang] = word_list
        return word_list
    
    # Return from cache if available
    if lang in _WORD_CACHE:
        return _WORD_CACHE[lang]
    
    raise RuntimeError(f"Word list for {lang} not available")

def random_plaintext(target_len: int, lang: str, rng: random.Random) -> str:
    """Generate random plaintext of specified length."""
    word_list = load_words(lang)
    out = []
    
    while sum(len(w) for w in out) < target_len:
        out.append(rng.choice(word_list))
    
    result = "".join(out)[:target_len]
    if len(result) != target_len:
        raise RuntimeError(f"Failed to generate plaintext of length {target_len}, got {len(result)}")
    
    return result

def extract_alphabet_from_messages(messages: List[str]) -> str:
    """Extract alphabet from given messages."""
    alphabet_chars = set()
    
    for msg in messages:
        alphabet_chars.update(msg)
    
    alphabet = ''.join(sorted(alphabet_chars))
    
    if len(alphabet) > DECK_SIZE:
        raise RuntimeError(f"Alphabet too large: {len(alphabet)} chars, deck size: {DECK_SIZE}")
    
    if len(alphabet) == 0:
        raise RuntimeError("Empty alphabet extracted from messages")
    
    return alphabet

# =============================================================================
# MESSAGE BUNDLE FOR SHARED PLAINTEXTS
# =============================================================================

@dataclass
class MessageBundle:
    """Bundle of all messages needed for one iteration."""
    # Metric 1: Pattern preservation (3 messages per language)
    m1_EN: List[str]  # 3 messages of 25 chars each
    m1_FI: List[str]
    
    # Metric 2: Word gap distances
    word20_EN: str
    prefix100_EN: str
    middle100_EN: str
    word20_FI: str
    prefix100_FI: str
    middle100_FI: str
    
    # Metric 3: Perfect isomorphism
    phrase100_EN: str
    phrase100_FI: str
    
    # Metric 4: Session matching - with different prefix and middle words per session
    word4_EN: str
    word13_EN: str
    prefix4_1_EN: str
    prefix4_2_EN: str
    middle4_1_EN: str
    middle4_2_EN: str
    word4_FI: str
    word13_FI: str
    prefix4_1_FI: str
    prefix4_2_FI: str
    middle4_1_FI: str
    middle4_2_FI: str
    
    # NEW Metric 5: Reordered session matching
    word5_4_EN: str
    word5_13_EN: str
    prefix5_1_EN: str
    middle5_1_EN: str
    word5_4_FI: str
    word5_13_FI: str
    prefix5_1_FI: str
    middle5_1_FI: str
    
    # Metrics 6-10: Plausible range (9 messages per language)
    plausible_EN: List[str]
    plausible_FI: List[str]
    
    def as_list(self) -> List[str]:
        """Return all messages as a flat list."""
        all_msgs = []
        all_msgs.extend(self.m1_EN)
        all_msgs.extend(self.m1_FI)
        all_msgs.extend([self.word20_EN, self.prefix100_EN, self.middle100_EN])
        all_msgs.extend([self.word20_FI, self.prefix100_FI, self.middle100_FI])
        all_msgs.extend([self.phrase100_EN, self.phrase100_FI])
        all_msgs.extend([self.word4_EN, self.word13_EN])
        all_msgs.extend([self.prefix4_1_EN, self.prefix4_2_EN, self.middle4_1_EN, self.middle4_2_EN])
        all_msgs.extend([self.word4_FI, self.word13_FI])
        all_msgs.extend([self.prefix4_1_FI, self.prefix4_2_FI, self.middle4_1_FI, self.middle4_2_FI])
        all_msgs.extend([self.word5_4_EN, self.word5_13_EN, self.prefix5_1_EN, self.middle5_1_EN])
        all_msgs.extend([self.word5_4_FI, self.word5_13_FI, self.prefix5_1_FI, self.middle5_1_FI])
        all_msgs.extend(self.plausible_EN)
        all_msgs.extend(self.plausible_FI)
        return all_msgs

# =============================================================================
# CIPHER PARAMETERS
# =============================================================================

@dataclass
class CipherParams:
    """All random parameters needed for encryption."""
    mapping: Dict[str, List[int]]  # Letter to deck position(s)
    anchor: int                     # Anchor card
    per_letter_pivot_deltas: Optional[Dict[str, int]]  # Per-letter pivot deltas
    per_letter_rotation_deltas: Dict[str, int]  # Per-letter rotation deltas
    homophonic_state: Dict[str, int]  # Track last used index for each letter (homophonic only)

# =============================================================================
# CIPHER ENGINE - 900 VARIANTS
# =============================================================================

@dataclass
class Variant:
    homophonic: bool
    idx_origin: str
    change_pivot_idx: int  # Index into CHANGE_PIVOTS
    pivot_action: str
    post_rotate_idx: int   # Index into POST_ROTATE_RANGES

# Parameter mappings
def idx_origin_start(deck: List[int], anchor: int, idx: int) -> int:
    """Index origin from start of deck."""
    return int(idx % DECK_SIZE)

def idx_origin_anchor(deck: List[int], anchor: int, idx: int) -> int:
    """Index origin from anchor position in deck."""
    anchor_pos = deck.index(anchor)
    return int((anchor_pos + idx) % DECK_SIZE)

IDX_ORIGINS = {
    "start": idx_origin_start,
    "anchor": idx_origin_anchor,
}

def mod(x: int) -> int:
    """Modular arithmetic helper."""
    return int(x % DECK_SIZE)

# Metadata for change pivots
CHANGE_PIVOT_META = []

def make_change_pivot_func(pivot_type: str, delta_range: List[int]) -> Callable:
    """Create change pivot function based on type and delta range."""
    if pivot_type == "individual_shift":
        return lambda deck, sel_idx, letter, rng, anchor, delta_map: mod(sel_idx + delta_map[letter])
    elif pivot_type == "individual_start":
        return lambda deck, sel_idx, letter, rng, anchor, delta_map: int(delta_map[letter])
    elif pivot_type == "anchor_choice":
        return lambda deck, sel_idx, letter, rng, anchor, delta_map: mod(deck.index(anchor) + delta_map[letter])
    else:
        raise ValueError(f"Unknown pivot type: {pivot_type}")

# Generate all change pivot variants (exactly 15) - simplified to 3 types
CHANGE_PIVOTS = {}
pivot_idx = 0

# 1. Individual shift: various delta ranges (6 variants)
for delta_range in [[0], [1], [2], [0, 1], [1, 2], [0, 1, 2]]:
    CHANGE_PIVOTS[pivot_idx] = make_change_pivot_func("individual_shift", delta_range)
    CHANGE_PIVOT_META.append({'type': 'individual_shift', 'delta_range': delta_range})
    pivot_idx += 1

# 2. Individual start: various position ranges (3 variants)  
for delta_range in [[0], [0, 82], [0, 1, 2]]:
    CHANGE_PIVOTS[pivot_idx] = make_change_pivot_func("individual_start", delta_range)
    CHANGE_PIVOT_META.append({'type': 'individual_start', 'delta_range': delta_range})
    pivot_idx += 1

# 3. Anchor choice: various offset ranges (6 variants)
for delta_range in [[0], [1], [2], [0, 1], [1, 2], [0, 1, 2]]:
    CHANGE_PIVOTS[pivot_idx] = make_change_pivot_func("anchor_choice", delta_range)
    CHANGE_PIVOT_META.append({'type': 'anchor_choice', 'delta_range': delta_range})
    pivot_idx += 1

# Ensure we have exactly 15 variants
if pivot_idx != 15:
    raise RuntimeError(f"Expected 15 change pivot variants, got {pivot_idx}")

def pop_insert_action(deck, sel_idx, pivot_idx):
    """Pop and insert action."""
    sel_idx = int(sel_idx)
    pivot_idx = int(pivot_idx)
    
    # Defensive bounds checking
    sel_idx = max(0, min(sel_idx, len(deck) - 1))
    pivot_idx = max(0, min(pivot_idx, len(deck)))
    
    card = deck.pop(sel_idx)
    deck.insert(pivot_idx, card)

def swap_action(deck, sel_idx, pivot_idx):
    """Swap action."""
    sel_idx = int(sel_idx)
    pivot_idx = int(pivot_idx)
    
    # Defensive bounds checking
    sel_idx = max(0, min(sel_idx, len(deck) - 1))
    pivot_idx = max(0, min(pivot_idx, len(deck) - 1))
    
    deck[sel_idx], deck[pivot_idx] = deck[pivot_idx], deck[sel_idx]

def cyclic_shift_action(deck, sel_idx, pivot_idx):
    """Cyclic shift action - robust implementation."""
    sel_idx = int(sel_idx)
    pivot_idx = int(pivot_idx)
    
    # Defensive bounds checking
    sel_idx = max(0, min(sel_idx, len(deck) - 1))
    pivot_idx = max(0, min(pivot_idx, len(deck) - 1))
    
    if sel_idx == pivot_idx:
        return  # No shift needed
    
    # Extract the segment to shift
    if sel_idx < pivot_idx:
        # Extract segment from sel_idx to pivot_idx (inclusive)
        segment = deck[sel_idx:pivot_idx + 1]
        # Rotate right (last element moves to front)
        if len(segment) > 1:
            rotated = [segment[-1]] + segment[:-1]
            # Put back into deck
            deck[sel_idx:pivot_idx + 1] = rotated
    else:
        # Extract segment from pivot_idx to sel_idx (inclusive)
        segment = deck[pivot_idx:sel_idx + 1]
        # Rotate left (first element moves to end)
        if len(segment) > 1:
            rotated = segment[1:] + [segment[0]]
            # Put back into deck
            deck[pivot_idx:sel_idx + 1] = rotated

PIVOT_ACTIONS = {
    "pop_insert": pop_insert_action,
    "swap": swap_action,
    "cyclic_shift": cyclic_shift_action,
}

# Post-rotation ranges - all treated as individual choices
POST_ROTATE_RANGES = {
    0: [0],
    1: [1], 
    2: [0, 1],
    3: [1, 2],
    4: [0, 1, 2],
}

def generate_all_variants() -> List[Variant]:
    """Generate all 900 cipher variants."""
    variants = []
    
    for homophonic in [False, True]:
        for idx_origin in ["start", "anchor"]:
            for change_pivot_idx in range(15):
                for pivot_action in ["pop_insert", "swap", "cyclic_shift"]:
                    for post_rotate_idx in range(5):
                        variants.append(Variant(
                            homophonic=homophonic,
                            idx_origin=idx_origin,
                            change_pivot_idx=change_pivot_idx,
                            pivot_action=pivot_action,
                            post_rotate_idx=post_rotate_idx
                        ))
    
    return variants

def create_cipher_params(rng: random.Random, variant: Variant, alphabet: str) -> CipherParams:
    """Create all random cipher parameters for one iteration."""
    num_letters = len(alphabet)
    
    # Create letter mapping
    if variant.homophonic:
        # Two positions per letter
        if num_letters * 2 > DECK_SIZE:
            raise RuntimeError(f"Not enough deck positions for homophonic mapping: need {num_letters * 2}, have {DECK_SIZE}")
        positions = rng.sample(range(DECK_SIZE), num_letters * 2)
        mapping = {}
        for i, letter in enumerate(alphabet):
            mapping[letter] = [positions[i*2], positions[i*2+1]]
    else:
        # One position per letter
        if num_letters > DECK_SIZE:
            raise RuntimeError(f"Not enough deck positions for mapping: need {num_letters}, have {DECK_SIZE}")
        positions = rng.sample(range(DECK_SIZE), num_letters)
        mapping = {letter: [pos] for letter, pos in zip(alphabet, positions)}
    
    # Generate anchor
    anchor = rng.randint(0, 82)
    
    # Generate per-letter pivot deltas if needed
    per_letter_pivot_deltas = None
    pivot_meta = CHANGE_PIVOT_META[variant.change_pivot_idx]
    per_letter_pivot_deltas = {ch: rng.choice(pivot_meta['delta_range']) for ch in alphabet}
    
    # Generate per-letter rotation deltas
    rotation_range = POST_ROTATE_RANGES[variant.post_rotate_idx]
    per_letter_rotation_deltas = {ch: rng.choice(rotation_range) for ch in alphabet}
    
    # Initialize homophonic state (tracks last used index for each letter)
    homophonic_state = {ch: 0 for ch in alphabet}  # Start all letters at index 0
    
    return CipherParams(
        mapping=mapping,
        anchor=anchor,
        per_letter_pivot_deltas=per_letter_pivot_deltas,
        per_letter_rotation_deltas=per_letter_rotation_deltas,
        homophonic_state=homophonic_state
    )

def encrypt(plaintext: str, cipher_params: CipherParams, variant: Variant, rng: random.Random) -> List[int]:
    """Encrypt plaintext using the specified variant and cipher parameters."""
    deck = list(range(DECK_SIZE))
    cipher = []
    
    # Extract parameters
    mapping = cipher_params.mapping
    anchor = cipher_params.anchor
    per_letter_pivot_deltas = cipher_params.per_letter_pivot_deltas
    per_letter_rotation_deltas = cipher_params.per_letter_rotation_deltas
    homophonic_state = cipher_params.homophonic_state
    
    # Get functions based on variant
    idx_origin_func = IDX_ORIGINS[variant.idx_origin]
    change_pivot_func = CHANGE_PIVOTS[variant.change_pivot_idx]
    pivot_action_func = PIVOT_ACTIONS[variant.pivot_action]
    
    for letter_idx, ch in enumerate(plaintext):
        if ch not in mapping:
            raise ValueError(f"Character '{ch}' not in mapping")
            
        # Select position
        positions = mapping[ch]
        if variant.homophonic:
            # Use round-robin selection: get current index, then increment it
            current_idx = homophonic_state[ch]
            idx = positions[current_idx]
            # Update state for next time (with modulo to wrap around)
            homophonic_state[ch] = (current_idx + 1) % len(positions)
        else:
            # Non-homophonic: only one position available
            idx = positions[0]
        
        sel_idx = idx_origin_func(deck, anchor, idx)
        
        # Defensive bounds checking for sel_idx
        sel_idx = max(0, min(sel_idx, len(deck) - 1))
        
        sel_card = deck[sel_idx]
        
        # Output the selected card to cipher
        cipher.append(sel_card)
        
        # Calculate change pivot position
        pivot_idx = change_pivot_func(deck, sel_idx, ch, rng, anchor, per_letter_pivot_deltas)
        pivot_idx = int(pivot_idx % len(deck))
        
        # Apply pivot action (this modifies the deck)
        pivot_action_func(deck, sel_idx, pivot_idx)
        
        # Post rotation - use pre-determined amount
        rotate_amount = per_letter_rotation_deltas[ch]
        if rotate_amount > 0:
            rotate_amount = int(rotate_amount % len(deck))  # Defensive check
            deck = deck[rotate_amount:] + deck[:rotate_amount]
    
    return cipher

# Generate all variants at module level
ALL_VARIANTS = generate_all_variants()

# =============================================================================
# METRICS
# =============================================================================

# Reference text for plausible range calculation
REF1_TEXT = [
    'Rb%P^-k=8]Jfb^@.q(/n"=-Q!prH_q53 HSa:.5fOLPJ3P-O3Qh?%8#K[cAQI\\5:>%94g+jX$j3g$SIKphV_oq/0L?>,AY<-`KP',
    'pb%P^-k=8]Jfb^@.q(/n"=-Q!=+>Tq53 9:V4.5fOLPJ3P-O3QL:[m`Ko<h`!>i7c&A9`qdN1D-15d-)NcYB^r/*i^"+ahEL*Kd^)B2',
    'Db%P^-k=8]Jfb^@.q(/n"=-Q!elT)Pbp6`YHQn#0X3OHp&-`=Q`_&Q?-0*M8:m*\\q]BVf5/$bmJE>6 +IhY47YaI72hJ%#:n(%VMm9`]0LVS4_9+:MU\\FB',
    'lb%QkVeN@!J\\:PRp@8W]O,5,QVB9D/XW4)(^-r)L=\\UrJp%Kg#pmOnB9^2*Q^`Tq+b^-O1Tf:7@?`7C@R&!9(EOK:ladp1\'M_.U_\\0',
    '_b%QkV"\\=HnO\\kcg\\"a\'O.Mj[Ip-\\-q6CRHG"[P?l"pk!Xc+5(HaMkWG\\J-#6Y"&Z)f!ZX_d9o\'43`"bi>g0,>aE4-6_2N`[Iqr6nDO1$&1%Do_!`e/K$ZX?.`Z2Lne! N4gi9C(8',
    'Bb%QkV7j+-<:3PcYE\\B<j*1@+23K3qJ$^)NQ@SlZ$KO1co5@L0>E:<IdYBS*ef(&NK2GOK/-A>C^E E%FWE-H9)5+`%oJd+g+P#c]H6.CR]G+"bQSU1iDkjV8>Vf',
    ';b%QkV"\\=H"W)/[2d#D%OmLF!2<l$B\\_Zp1VokPVW3^`.OSfk%+OMZdeo9FMiOdRBMn:oY$X6\\2kK\\[c_JQAHaom\'#:^?n:YeH$7:-cJFh+Ga\\9&pbdm[n3',
    'mb%QkV"\\=H"W)/[2d#D%O\\5p!hW0rCY3!b2;G1jqG.n 9aKb`Fq78RY>gk:dVYXRgi.5(@:_%E3KbOUBb7i?VFmc+_o&65Sej5%1cE=5\\.rL>$4JC!?VN4H>',
    'Ab%QkV"\\=H"W)/[2d#D%OA5[L2<l[B\\_o;,V%QPVWT^he*Y6ZPcU\'B@>?3:(BN\'>gWBkV)&\\%79MJp9,6l4S^5H)I*Li(Afi&?5h%H]SJb`j]9_J8I'
]

def ref_str_to_int_list(lines: List[str]) -> List[int]:
    """Convert reference strings to integer list."""
    res = []
    for ln in lines:
        for ch in ln:
            res.append(ord(ch) - 32)  # Back to 0-82 range
    return res

def repeats_at_distance(seq: List[int], N: int) -> int:
    """Count repeats at distance N."""
    if len(seq) <= N:
        return 0
    return sum(1 for i in range(len(seq) - N) if seq[i] == seq[i + N])

def calculate_plausible_ranges() -> Dict[int, Tuple[float, float]]:
    """Calculate plausible ranges for repeats-at-distance metrics."""
    reference = ref_str_to_int_list(REF1_TEXT)
    
    # Split into 9 messages
    messages = []
    start = 0
    for line in REF1_TEXT:
        messages.append(reference[start:start+len(line)])
        start += len(line)
    
    ranges = {}
    for distance in range(1, 6):
        frequencies = []
        for msg in messages:
            if len(msg) > distance:
                count = repeats_at_distance(msg, distance)
                freq = count / len(msg) if len(msg) > 0 else 0
                frequencies.append(freq)
        
        if not frequencies:
            raise RuntimeError(f"No frequencies calculated for distance {distance}")
        
        min_freq = min(frequencies)
        max_freq = max(frequencies)
        diff = max_freq - min_freq
        ranges[distance] = (max(0, min_freq - diff), min(1, max_freq + diff))
    
    return ranges

# Pre-calculate plausible ranges
PLAUSIBLE_RANGES = calculate_plausible_ranges()

def calculate_gap_distances(seq: List[int]) -> List[int]:
    """Calculate gap distances for a sequence."""
    gaps = [0] * len(seq)
    for i in range(1, len(seq)):
        for j in range(i-1, -1, -1):
            if seq[i] == seq[j]:
                gaps[i] = i - j
                if gaps[i]>83:
                    gaps[i]=0
                break
    return gaps

def gap_equal(g1, g2):
    for i in range(1, len(g1)):
        if g1[i]!=0 and g2[i]!=0 and g1[i]!=g2[i]:
            return False
    return True

def deltas_equal(cipher_list_1, cipher_list_2):
    """Check if deltas (differences between consecutive elements) are equal."""
    if len(cipher_list_1) != len(cipher_list_2):
        return False
    
    if len(cipher_list_1) < 2:
        return True  # No deltas to compare
    
    deltas_1 = np.array(cipher_list_1[1:]) - np.array(cipher_list_1[:-1])
    deltas_2 = np.array(cipher_list_2[1:]) - np.array(cipher_list_2[:-1])

    deltas_1 = (deltas_1 + 83) % 83
    deltas_2 = (deltas_2 + 83) % 83

    
    return np.array_equal(deltas_1, deltas_2)

def metric_pattern_preservation(bundle: MessageBundle, lang: str, variant: Variant, rng: random.Random, cipher_params: CipherParams) -> bool:
    """Metric 1: Pattern preservation with identical subsequent plaintexts."""
    # Use messages from bundle
    msg1, msg2, msg3 = bundle.m1_EN if lang == "EN" else bundle.m1_FI
    
    cipher1 = encrypt(msg1, cipher_params, variant, rng)
    cipher2 = encrypt(msg2, cipher_params, variant, rng)
    cipher3 = encrypt(msg3, cipher_params, variant, rng)
    
    # Check if positions 2-25 have same pattern
    if len(cipher1) < 25 or len(cipher2) < 25 or len(cipher3) < 25:
        raise RuntimeError(f"Cipher too short: {len(cipher1)}, {len(cipher2)}, {len(cipher3)}")
    
    return cipher1[1:25] == cipher2[1:25] == cipher3[1:25]

def metric_word_gap_distances(bundle: MessageBundle, lang: str, variant: Variant, rng: random.Random, cipher_params: CipherParams) -> bool:
    """Metric 2: Word gap distance variation."""
    # Use words from bundle
    if lang == "EN":
        word = bundle.word20_EN
        prefix = bundle.prefix100_EN
        middle = bundle.middle100_EN
    else:
        word = bundle.word20_FI
        prefix = bundle.prefix100_FI
        middle = bundle.middle100_FI
    
    message = prefix + word + middle + word
    
    cipher = encrypt(message, cipher_params, variant, rng)
    
    if len(cipher) < 240:
        raise RuntimeError(f"Cipher too short: {len(cipher)}, expected at least 240")
        
    gaps = calculate_gap_distances(cipher)
    
    # Return True if gaps differ (indicating good cipher behavior)
    return not gap_equal(gaps[100:120], gaps[220:240])

def metric_perfect_isomorphism(bundle: MessageBundle, lang: str, variant: Variant, rng: random.Random, cipher_params: CipherParams) -> bool:
    """Metric 3: Perfect isomorphism test with enhanced delta analysis."""
    phrase = bundle.phrase100_EN if lang == "EN" else bundle.phrase100_FI
    
    # Encrypt 5 times in one continuous session
    full_cipher = encrypt(phrase * 5, cipher_params, variant, rng)
    
    if len(full_cipher) < 500:
        raise RuntimeError(f"Full cipher too short: {len(full_cipher)}, expected at least 500")
    
    # Split into 5 chunks and calculate gaps for each
    gap_sequences = []
    cipher_chunks = []
    for i in range(5):
        chunk = full_cipher[i*100:(i+1)*100]
        cipher_chunks.append(chunk)
        gaps = calculate_gap_distances(chunk)
        gap_sequences.append(gaps)
    
    # Check if gaps are perfectly isomorphic (all sequences identical)
    gaps_identical = all(gap_equal(seq, gap_sequences[0]) for seq in gap_sequences[1:])
    
    # Check if deltas are NOT identical (at least one pair differs)
    deltas_different = False
    for i in range(5):
        for j in range(i + 1, 5):
            if not deltas_equal(cipher_chunks[i], cipher_chunks[j]):
                deltas_different = True
                break
        if deltas_different:
            break
    
    # Return True if gaps are identical AND deltas are different
    return gaps_identical and deltas_different

def metric_session_matching(bundle: MessageBundle, lang: str, variant: Variant, rng: random.Random, cipher_params: CipherParams) -> bool:
    """Metric 4: Cross-session word matching with different prefix/middle words per session."""
    # Use words from bundle
    if lang == "EN":
        word1 = bundle.word4_EN
        word2 = bundle.word13_EN
        prefix1 = bundle.prefix4_1_EN
        prefix2 = bundle.prefix4_2_EN
        middle1 = bundle.middle4_1_EN
        middle2 = bundle.middle4_2_EN
    else:
        word1 = bundle.word4_FI
        word2 = bundle.word13_FI
        prefix1 = bundle.prefix4_1_FI
        prefix2 = bundle.prefix4_2_FI
        middle1 = bundle.middle4_1_FI
        middle2 = bundle.middle4_2_FI
    
    # Create independent RNGs for each session with same cipher params
    # Session 1 uses the main RNG
    rng1 = rng
    # Session 2 uses independent RNG (different random choices during encryption)
    rng2 = random.Random(rng.random())
    
    # Session 1: prefix1 + word1 + middle1 + word2
    message1 = prefix1 + word1 + middle1 + word2
    cipher1 = encrypt(message1, cipher_params, variant, rng1)
    
    # Session 2: prefix2 + word1 + middle2 + word2 (same words, different prefix/middle)
    message2 = prefix2 + word1 + middle2 + word2
    cipher2 = encrypt(message2, cipher_params, variant, rng2)
    
    if len(cipher1) < 25 or len(cipher2) < 25:
        raise RuntimeError(f"Session cipher too short: {len(cipher1)}, {len(cipher2)}, expected at least 25")
    
    # Extract word ciphers from both sessions
    word1_cipher1 = cipher1[4:8]
    word2_cipher1 = cipher1[12:25]
    
    word1_cipher2 = cipher2[4:8]
    word2_cipher2 = cipher2[12:25]
    
    # Return True if words match between sessions
    return (word1_cipher1 == word1_cipher2) and (word2_cipher1 == word2_cipher2)

def metric_reordered_session_matching(bundle: MessageBundle, lang: str, variant: Variant, rng: random.Random, cipher_params: CipherParams) -> bool:
    """NEW Metric 5: Reordered session matching - prefix and middle swapped."""
    # Use words from bundle
    if lang == "EN":
        word1 = bundle.word5_4_EN
        word2 = bundle.word5_13_EN
        prefix1 = bundle.prefix5_1_EN
        middle1 = bundle.middle5_1_EN
    else:
        word1 = bundle.word5_4_FI
        word2 = bundle.word5_13_FI
        prefix1 = bundle.prefix5_1_FI
        middle1 = bundle.middle5_1_FI
    
    # Create independent RNGs for each session with same cipher params
    rng1 = rng
    rng2 = random.Random(rng.random())
    
    # Session 1: prefix1 + word1 + middle1 + word2
    message1 = prefix1 + word1 + middle1 + word2
    cipher1 = encrypt(message1, cipher_params, variant, rng1)
    
    # Session 2: middle1 + word1 + prefix1 + word2 (reordered prefix and middle)
    message2 = middle1 + word1 + prefix1 + word2
    cipher2 = encrypt(message2, cipher_params, variant, rng2)
    
    expected_len = len(prefix1) + len(word1) + len(middle1) + len(word2)
    if len(cipher1) < expected_len or len(cipher2) < expected_len:
        raise RuntimeError(f"Session cipher too short: {len(cipher1)}, {len(cipher2)}, expected at least {expected_len}")
    
    # Extract word ciphers from both sessions
    # Session 1: prefix1 + word1 + middle1 + word2
    word1_start_1 = len(prefix1)
    word1_end_1 = word1_start_1 + len(word1)
    word2_start_1 = word1_end_1 + len(middle1)
    word2_end_1 = word2_start_1 + len(word2)
    
    word1_cipher1 = cipher1[word1_start_1:word1_end_1]
    word2_cipher1 = cipher1[word2_start_1:word2_end_1]
    
    # Session 2: middle1 + word1 + prefix1 + word2
    word1_start_2 = len(middle1)
    word1_end_2 = word1_start_2 + len(word1)
    word2_start_2 = word1_end_2 + len(prefix1)
    word2_end_2 = word2_start_2 + len(word2)
    
    word1_cipher2 = cipher2[word1_start_2:word1_end_2]
    word2_cipher2 = cipher2[word2_start_2:word2_end_2]
    
    # Return True if words match between sessions
    return (word1_cipher1 == word1_cipher2) and (word2_cipher1 == word2_cipher2)

def metric_plausible_range(bundle: MessageBundle, lang: str, distance: int, variant: Variant, rng: random.Random, cipher_params: CipherParams) -> bool:
    """Metrics 6-10: Check if repeats-at-distance fall in plausible range."""
    # Use messages from bundle
    messages = bundle.plausible_EN if lang == "EN" else bundle.plausible_FI
    
    # Check each message individually
    success = True
    for msg in messages:
        cipher = encrypt(msg, cipher_params, variant, rng)
        
        if len(cipher) == 0:
            success = False
            break
            
        count = repeats_at_distance(cipher, distance)
        freq = count / len(cipher)
        
        # Check if in plausible range
        lo, hi = PLAUSIBLE_RANGES[distance]
        if not (lo <= freq <= hi):
            success = False
            break
    
    return success

def generate_message_bundle(rng: random.Random) -> MessageBundle:
    """Generate all messages needed for one iteration."""
    bundle = MessageBundle(
        # Metric 1: Pattern preservation
        m1_EN=[random_plaintext(25, "EN", rng) for _ in range(3)],
        m1_FI=[random_plaintext(25, "FI", rng) for _ in range(3)],
        
        # Metric 2: Word gap distances  
        word20_EN=random_plaintext(20, "EN", rng),
        prefix100_EN=random_plaintext(100, "EN", rng),
        middle100_EN=random_plaintext(100, "EN", rng),
        word20_FI=random_plaintext(20, "FI", rng),
        prefix100_FI=random_plaintext(100, "FI", rng),
        middle100_FI=random_plaintext(100, "FI", rng),
        
        # Metric 3: Perfect isomorphism
        phrase100_EN=random_plaintext(100, "EN", rng),
        phrase100_FI=random_plaintext(100, "FI", rng),
        
        # Metric 4: Session matching - with two prefix and middle words each
        word4_EN=random_plaintext(4, "EN", rng),
        word13_EN=random_plaintext(13, "EN", rng),
        prefix4_1_EN=random_plaintext(4, "EN", rng),
        prefix4_2_EN=random_plaintext(4, "EN", rng),
        middle4_1_EN=random_plaintext(4, "EN", rng),
        middle4_2_EN=random_plaintext(4, "EN", rng),
        word4_FI=random_plaintext(4, "FI", rng),
        word13_FI=random_plaintext(13, "FI", rng),
        prefix4_1_FI=random_plaintext(4, "FI", rng),
        prefix4_2_FI=random_plaintext(4, "FI", rng),
        middle4_1_FI=random_plaintext(4, "FI", rng),
        middle4_2_FI=random_plaintext(4, "FI", rng),
        
        # NEW Metric 5: Reordered session matching
        word5_4_EN=random_plaintext(4, "EN", rng),
        word5_13_EN=random_plaintext(13, "EN", rng),
        prefix5_1_EN=random_plaintext(4, "EN", rng),
        middle5_1_EN=random_plaintext(4, "EN", rng),
        word5_4_FI=random_plaintext(4, "FI", rng),
        word5_13_FI=random_plaintext(13, "FI", rng),
        prefix5_1_FI=random_plaintext(4, "FI", rng),
        middle5_1_FI=random_plaintext(4, "FI", rng),
        
        # Metrics 6-10: Plausible range
        plausible_EN=[random_plaintext(len(ref_line), "EN", rng) for ref_line in REF1_TEXT],
        plausible_FI=[random_plaintext(len(ref_line), "FI", rng) for ref_line in REF1_TEXT]
    )
    
    # Efficiently make messages 2 and 3 have same last 24 chars as message 1
    for lang_msgs in [bundle.m1_EN, bundle.m1_FI]:
        suffix = lang_msgs[0][1:]  # Extract suffix once
        for i in range(1, 3):  # Apply to messages 2 and 3
            lang_msgs[i] = lang_msgs[i][0] + suffix
    
    return bundle

def evaluate_all(variant: Variant, rng_seed: int, bundle: MessageBundle) -> List[bool]:
    """Evaluate all 20 metrics for a variant."""
    rng = random.Random(rng_seed)
    
    # Extract alphabet from bundle messages
    alphabet = extract_alphabet_from_messages(bundle.as_list())
    
    # Create all cipher parameters at once
    cipher_params = create_cipher_params(rng, variant, alphabet)
    
    results = []
    
    # Metrics 1-5 for both EN and FI (10 total)
    for lang in ["EN", "FI"]:
        results.append(metric_pattern_preservation(bundle, lang, variant, rng, cipher_params))
        results.append(metric_word_gap_distances(bundle, lang, variant, rng, cipher_params))
        results.append(metric_perfect_isomorphism(bundle, lang, variant, rng, cipher_params))
        results.append(metric_session_matching(bundle, lang, variant, rng, cipher_params))
        results.append(metric_reordered_session_matching(bundle, lang, variant, rng, cipher_params))
        # Metrics 6-10: Plausible range for distances 1-5 (5 total per language)
        for distance in range(1, 6):
            results.append(metric_plausible_range(bundle, lang, distance, variant, rng, cipher_params))
    
    if len(results) != 20:
        raise RuntimeError(f"Expected 20 results, got {len(results)}")
    
    return results

# Updated metric weights for 20 metrics
# Metrics 1-5 for EN (weight 4) + distances 1-5 for EN (weights 4,1,1,1,1)
# Metrics 1-5 for FI (weight 4) + distances 1-5 for FI (weights 4,1,1,1,1)
METRIC_WEIGHTS = [4] * 6 + [1] * 4 + [4] * 6 + [1] * 4

# =============================================================================
# WORKERS - FIXED FOR DEADLOCK
# =============================================================================

def worker_function(args: Tuple[int, int]) -> Tuple[int, List[bool]]:
    """Worker function to evaluate a single variant iteration.
    
    Args:
        args: Tuple of (variant_idx, iteration)
    
    Returns:
        Tuple of (variant_idx, results)
    """
    variant_idx, iteration = args
    
    # Get the bundle from global state (set by init_worker)
    global CURRENT_BUNDLE
    if CURRENT_BUNDLE is None:
        raise RuntimeError("Worker bundle not initialized")
    
    # Create unique seed for this task
    seed = hash((variant_idx, iteration, os.getpid())) & 0xFFFFFFFF
    
    variant = ALL_VARIANTS[variant_idx]
    results = evaluate_all(variant, seed, CURRENT_BUNDLE)
    
    return variant_idx, results

# =============================================================================
# AGGREGATION AND RENDERING
# =============================================================================

class ResultAggregator:
    """Aggregates results and calculates scores."""
    
    def __init__(self):
        self.success_counts = np.zeros((len(ALL_VARIANTS), 20), dtype=int)  # Updated to 20 metrics
        self.iteration_counts = np.zeros(len(ALL_VARIANTS), dtype=int)
    
    def update(self, results: List[Tuple[int, List[bool]]]):
        """Update aggregator with new results."""
        for variant_idx, successes in results:
            if len(successes) != 20:  # Updated to 20 metrics
                raise RuntimeError(f"Expected 20 results for variant {variant_idx}, got {len(successes)}")
            self.success_counts[variant_idx] += np.array(successes, dtype=int)
            self.iteration_counts[variant_idx] += 1
    
    def get_probabilities(self) -> np.ndarray:
        """Get current probability matrix."""
        # Check for zero iterations
        if np.any(self.iteration_counts == 0):
            raise RuntimeError("Some variants have zero iterations")
        return self.success_counts / self.iteration_counts[:, np.newaxis]
    
    def get_scores(self) -> np.ndarray:
        """Calculate weighted scores for all variants."""
        probabilities = self.get_probabilities()
        weights = np.array(METRIC_WEIGHTS)
        
        # Calculate weighted average of clipped probabilities
        clipped_probs = np.minimum(probabilities, 0.1)
        weighted_scores = (clipped_probs * weights).sum(axis=1) / weights.sum()
        return weighted_scores
    
    def get_color_indices(self) -> np.ndarray:
        """Get color indices (0-9) for all variants based on weighted average."""
        scores = self.get_scores()
        # Map 0-0.1 to 0-9 color indices
        indices = np.round(scores / 0.1 * 9).astype(int)
        indices = np.clip(indices, 0, 9)  # Ensure within bounds
        return indices

# Color gradient from red to green
COLORS = [
    "#FF0000", "#FF3300", "#FF6600", "#FF9900", "#FFCC00",
    "#CCFF00", "#99FF00", "#66FF00", "#33FF00", "#00FF00"
]

def probability_to_color_index(prob: float) -> int:
    """Convert a probability (0.0 to 1.0+) to a color index (0-9)."""
    # Clip probability to 0.1 and map to 0-9
    clipped = min(prob, 0.1)
    index = round(clipped / 0.1 * 9)
    return max(0, min(9, index))

def create_dataframe(aggregator: ResultAggregator) -> pd.DataFrame:
    """Create pandas DataFrame with all results."""
    probabilities = aggregator.get_probabilities()
    scores = aggregator.get_scores()
    color_indices = aggregator.get_color_indices()
    
    data = []
    for i, variant in enumerate(ALL_VARIANTS):
        # Get pivot metadata for this variant
        pivot_meta = CHANGE_PIVOT_META[variant.change_pivot_idx]
        change_pivot_desc = f"{pivot_meta['type']} {pivot_meta['delta_range']}"
        
        # Get post rotate range for this variant
        post_rotate_desc = str(POST_ROTATE_RANGES[variant.post_rotate_idx])
        
        row = {
            'homophonic': variant.homophonic,
            'idx_origin': variant.idx_origin,
            'change_pivot': change_pivot_desc,
            'pivot_action': variant.pivot_action,
            'post_rotate': post_rotate_desc,
            'mean_score': scores[i],
            'color_idx': color_indices[i],
            'hex_color': COLORS[color_indices[i]],
            'iterations': aggregator.iteration_counts[i]
        }
        
        # Add individual metric probabilities (now 20 metrics)
        for j in range(20):
            row[f'M{j+1}'] = probabilities[i, j]
        
        data.append(row)
    
    df = pd.DataFrame(data)
    return df.sort_values('mean_score', ascending=False)

def save_results(aggregator: ResultAggregator, iteration: int):
    """Save results to CSV and HTML files."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    df = create_dataframe(aggregator)
    
    # Save CSV
    csv_path = os.path.join(OUTPUT_DIR, f"results_iter_{iteration:05d}.csv")
    df.to_csv(csv_path, index=False)
    
    # Save HTML
    html_path = os.path.join(OUTPUT_DIR, f"results_iter_{iteration:05d}.html")
    save_html(df, html_path)
    
    print(f"Results saved: {csv_path}, {html_path}")

def save_html(df: pd.DataFrame, filepath: str):
    """Save DataFrame as styled HTML."""
    
    # Create HTML with embedded CSS
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Universal Deck Cipher Results</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 8px; text-align: center; border: 1px solid #ddd; }}
        th {{ background-color: #f2f2f2; font-weight: bold; }}
        .color-cell {{ width: 20px; }}
        .score-cell {{ font-weight: bold; }}
        .metric-cell {{ font-size: 0.9em; }}
        @media (max-width: 768px) {{
            table {{ font-size: 0.8em; }}
            th, td {{ padding: 4px; }}
        }}
    </style>
</head>
<body>
    <h1>Universal Deck Cipher Analysis Results</h1>
    <p>Total variants analyzed: {len(df)}</p>
    <p>Iterations completed: {df['iterations'].iloc[0] if len(df) > 0 else 0}</p>
    
    <table>
        <thead>
            <tr>
                <th>Rank</th>
                <th>Color</th>
                <th>Score</th>
                <th>Homophonic</th>
                <th>IDX Origin</th>
                <th>Change Pivot</th>
                <th>Pivot Action</th>
                <th>Post Rotate</th>
                <th>Iterations</th>
"""
    
    # Add metric columns (now 20 metrics)
    for i in range(20):
        html += f'                <th class="metric-cell">M{i+1}</th>\n'
    
    html += """            </tr>
        </thead>
        <tbody>
"""
    
    # Add data rows
    for rank, (_, row) in enumerate(df.iterrows(), 1):
        html += f"""            <tr>
                <td>{rank}</td>
                <td class="color-cell" style="background-color: {row['hex_color']};"></td>
                <td class="score-cell">{row['mean_score']:.3f}</td>
                <td>{row['homophonic']}</td>
                <td>{row['idx_origin']}</td>
                <td>{row['change_pivot']}</td>
                <td>{row['pivot_action']}</td>
                <td>{row['post_rotate']}</td>
                <td>{row['iterations']}</td>
"""
        
        # Add metric values with colors (now 20 metrics)
        for i in range(20):
            value = row[f'M{i+1}']
            color_idx = probability_to_color_index(value)
            bg_color = COLORS[color_idx]
            html += f'                <td class="metric-cell" style="background-color: {bg_color};">{value:.3f}</td>\n'
        
        html += "            </tr>\n"
    
    html += """        </tbody>
    </table>
</body>
</html>"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

def create_task_batch(iteration: int) -> List[Tuple[int, int]]:
    """Create tasks for all variants for a given iteration.
    
    Returns list of (variant_idx, iteration) tuples - only small data!
    """
    return [(i, iteration) for i in range(len(ALL_VARIANTS))]

# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    """Main execution function."""
    print(f"Universal Deck Cipher Analyzer")
    print(f"==============================")
    
    # Initialize NLTK only in main process
    initialize_nltk()
    
    print(f"Variants to analyze: {len(ALL_VARIANTS)}")
    print(f"Max iterations: {MAX_ITERATIONS}")
    print(f"Checkpoint every: {CHECKPOINT_EVERY}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Worker processes: {NUM_PROCESSES}")

    print()
    
    # Validate configuration
    if len(ALL_VARIANTS) != 900:
        raise RuntimeError(f"Expected 900 variants, got {len(ALL_VARIANTS)}")
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Initialize aggregator
    aggregator = ResultAggregator()
    
    # Calculate total tasks for progress bar
    total_tasks = MAX_ITERATIONS * len(ALL_VARIANTS)
    
    # Use spawn context for Windows compatibility
    ctx = mp.get_context('spawn')
    
    with tqdm(total=total_tasks, unit="tasks", desc="Processing") as pbar:
        
        for iteration in range(1, MAX_ITERATIONS + 1):
            # Generate shared message bundle for this iteration
            iteration_rng = random.Random(iteration * 12345)  # Deterministic seed per iteration
            bundle = generate_message_bundle(iteration_rng)
            
            # Create pool with initializer that provides the bundle to workers
            # This sends the bundle ONCE to each worker instead of 900 times!
            with ctx.Pool(NUM_PROCESSES, 
                         initializer=init_worker, 
                         initargs=(bundle,)) as pool:
                
                # Create tasks for this iteration - only small tuples now!
                tasks = create_task_batch(iteration)
                
                if len(tasks) != len(ALL_VARIANTS):
                    raise RuntimeError(f"Expected {len(ALL_VARIANTS)} tasks, got {len(tasks)}")
                
                # Process batch
                start_time = time.time()
                results = pool.map(worker_function, tasks)
                batch_time = time.time() - start_time
                
                if len(results) != len(ALL_VARIANTS):
                    raise RuntimeError(f"Expected {len(ALL_VARIANTS)} results, got {len(results)}")
                
                # Update aggregator
                aggregator.update(results)
                
                # Calculate minimum iteration count across all variants
                min_iteration = int(aggregator.iteration_counts.min())
                
                # Update progress bar with minimum iteration info
                pbar.update(len(tasks))
                pbar.set_postfix({
                    'iter': iteration,
                    'min_iter': min_iteration,
                    'batch_time': f"{batch_time:.1f}s",
                    'tasks/s': f"{len(tasks)/batch_time:.1f}"
                })
                
                # Save checkpoint
                if iteration % CHECKPOINT_EVERY == 0:
                    save_results(aggregator, iteration)
                    
                    # Show top 5 variants
                    scores = aggregator.get_scores()
                    top_indices = scores.argsort()[-5:][::-1]
                    print(f"\nTop 5 variants after {iteration} iterations:")
                    for i, idx in enumerate(top_indices, 1):
                        variant = ALL_VARIANTS[idx]
                        pivot_meta = CHANGE_PIVOT_META[variant.change_pivot_idx]
                        print(f"  {i}. Score: {scores[idx]:.3f} - Homophonic: {variant.homophonic}, Origin: {variant.idx_origin}, Pivot: {pivot_meta['type']} {pivot_meta['delta_range']}, Action: {variant.pivot_action}, Rotate: {POST_ROTATE_RANGES[variant.post_rotate_idx]}")
                    print()
    
    # Final save
    final_iteration = aggregator.iteration_counts.max()
    save_results(aggregator, final_iteration)
    
    print(f"\nAnalysis complete! Results saved to {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()