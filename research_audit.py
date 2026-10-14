"""Short, deterministic audit probes; no key search or checkpoint changes.

Run: python research_audit.py
Bounds require one-top-swap GAK and the shared-plaintext prefix hypothesis.
They constrain B(0) at pivot 0, or B(q) at an arbitrary pivot q.
The pivot control supplies the key; it tests representation, not recovery.
"""

import itertools
import json
import random
from pathlib import Path

import numpy as np

import gak
from divergence_signature import PURE_REGIONS
from gak_attack import decode
from eyedata import load_real


HERE = Path(__file__).resolve().parent


def excluded_base_top(messages):
    excluded = set()
    for group, span in PURE_REGIONS:
        for a, b in itertools.combinations(group, 2):
            if messages[a][0] == messages[b][0]:
                continue
            for i in span:
                if messages[a][i] == messages[b][i]:
                    excluded.add(int(messages[a][i]))
    return excluded


def decode_at_pivot(base, messages, pivot):
    inv = np.argsort(base)
    streams = []
    for msg in messages:
        deck = np.arange(gak.M)
        slots = []
        for c in msg:
            r = int(inv[np.flatnonzero(deck == c)[0]])
            slots.append(r)
            deck = deck[base]
            deck[pivot], deck[r] = deck[r], deck[pivot]
        streams.append(slots)
    return streams


def audit():
    messages = load_real()
    excluded = excluded_base_top(messages)
    starts = {int(m[0]) for m in messages}
    candidates = set(range(gak.M)) - excluded
    control_failures = 0
    zero_slot_failures = 0
    pivot_successes = 0
    fixed_pivot_successes = 0
    baseline_successes = 0
    for seed in range(100):
        rng = random.Random(seed)
        base, slots, perms = gak.rand_key(rng)
        plaintexts = gak.make_plaintexts(rng)
        ciphertexts = [gak.encrypt(perms, p) for p in plaintexts]
        # Verify the plaintext condition, not just the ciphertext equality.
        for group, span in PURE_REGIONS:
            for a, b in itertools.combinations(group, 2):
                for i in span:
                    assert plaintexts[a][1:i + 1] == plaintexts[b][1:i + 1]
        control_failures += int(int(base[0]) in excluded_base_top(ciphertexts))
        zero_slot_perms = list(perms)
        zero_slot_perms[plaintexts[0][0]] = base.copy()
        zero_slot_ct = [gak.encrypt(zero_slot_perms, p) for p in plaintexts]
        zero_slot_failures += int(int(base[0]) in excluded_base_top(zero_slot_ct))
        if seed >= 20:
            continue
        truth = [[int(slots[a]) for a in p] for p in plaintexts]
        baseline_successes += int(decode(base, ciphertexts) == truth)
        # Arbitrary initial deck S: conjugation moves the output pivot to S[0].
        initial = np.array(rng.sample(range(gak.M), gak.M))
        if initial[0] == 0:
            initial[0], initial[1] = initial[1], initial[0]
        transformed_base = initial[base[np.argsort(initial)]]
        transformed_ct = [initial[c].tolist() for c in ciphertexts]
        transformed_truth = [initial[t].tolist() for t in truth]
        pivot = int(initial[0])
        pivot_successes += int(
            decode_at_pivot(transformed_base, transformed_ct, pivot)
            == transformed_truth
        )
        fixed_pivot_successes += int(
            decode(transformed_base, transformed_ct) == transformed_truth
        )
    assert control_failures == 0
    assert zero_slot_failures == 0
    assert baseline_successes == pivot_successes == 20
    checkpoints = []
    for path in sorted((HERE / "checkpoints").glob("base_scan_gpu_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        checkpoints.append({
            "file": path.name,
            **{k: data.get(k) for k in ("family", "start", "stop", "next_seed", "done")},
            "best_score": max(r["score"] for r in data["top"]),
        })
    return {
        "symbols": sum(map(len, messages)),
        "conditional_base_top_bound": {
            "excluded_by_equal_shared_prefix_outputs": sorted(excluded),
            "survivors_allowing_zero_slot": sorted(candidates),
            "survivors_forbidding_zero_initial_slots": sorted(candidates - starts),
            "synthetic_trials": 100,
            "true_value_excluded": control_failures,
            "zero_initial_slot_synthetic_trials": 100,
            "zero_initial_slot_true_value_excluded": zero_slot_failures,
        },
        "known_key_pivot_control": {
            "trials": 20,
            "identity_deck_exact_decodes": baseline_successes,
            "arbitrary_deck_correct_pivot_exact_decodes": pivot_successes,
            "arbitrary_deck_fixed_zero_pivot_exact_decodes": fixed_pivot_successes,
            "limitation": "Known conjugated base supplied; not a key recovery experiment.",
        },
        "zero_successes_in_300_one_sided_95pct_upper_bound": 1 - 0.05 ** (1 / 300),
        "seed_checkpoints": checkpoints,
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
