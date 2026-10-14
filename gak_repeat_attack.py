"""Constraint attack on the minimal GAK base using repeated-plaintext anchors.

For the correct base B, ``gak_attack.decode`` returns plaintext slot IDs.  Thus
literal shared sections and repeated phrases must decode to equal slot IDs even
when their ciphertexts differ.  This is a much harder signal than aggregate
bigram entropy and was not included in the original blind annealer.

Commands:
    python gak_repeat_attack.py selftest
    python gak_repeat_attack.py basin
    python gak_repeat_attack.py real [ITERS] [RESTARTS]
"""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

import numpy as np

import gak
import isomorphs
from gak_attack import decode, gak_key_and_corpus, make_corpus, score_of
from eyedata import DUP_RANGES, load_real, M


HERE = Path(__file__).resolve().parent

# High-confidence repeated plaintext phrases from the published A/B/C/D sets.
# Coordinates are zero-based and lengths stop at the conservative common core.
PHRASE_GROUPS = [
    (11, [(0, 40), (0, 68), (1, 40), (1, 70), (2, 45), (2, 80)]),
    (14, [(3, 18), (4, 24), (5, 23)]),
    (18, [(6, 51), (7, 53), (8, 52)]),
]


def build_aligned_anchors(reference_messages) -> list[tuple[int, int, int, int]]:
    """Exact aligned sections; diagnostic only because these mostly cancel."""
    anchors = set()
    for run in isomorphs.shared_sections(reference_messages, minrun=2):
        for k in range(run["length"]):
            anchors.add((run["m1"], run["start"] + k,
                         run["m2"], run["start"] + k))
    return sorted(anchors)


def build_phrase_anchor_groups() -> list[list[tuple[int, int, int, int]]]:
    """Shifted repeated phrases: the non-vacuous key constraints."""
    groups = []
    for length, occurrences in PHRASE_GROUPS:
        anchors = set()
        m0, p0 = occurrences[0]
        for m, p in occurrences[1:]:
            for k in range(length):
                anchors.add((m0, p0 + k, m, p + k))
        groups.append(sorted(anchors))
    return groups


REAL_MESSAGES = load_real()
ALIGNED_ANCHORS = build_aligned_anchors(REAL_MESSAGES)
ANCHOR_GROUPS = build_phrase_anchor_groups()
ANCHORS = sorted({anchor for group in ANCHOR_GROUPS for anchor in group})


def equality_score_from_streams(streams, anchors=ANCHORS) -> int:
    return sum(streams[a][i] == streams[b][j] for a, i, b, j in anchors)


def equality_score(base, messages, anchors=ANCHORS) -> int:
    return equality_score_from_streams(decode(base, messages), anchors)


def objective(base, corpus, equality_weight=8.0) -> float:
    streams = decode(base, corpus.msgs)
    eq = equality_score_from_streams(streams)
    # Retain a weak language-agnostic reuse signal to break equal constraint scores.
    p = np.concatenate([np.asarray(x) for x in streams])
    codes = p[:-1] * M + p[1:]
    counts = np.bincount(codes[corpus.bigmask], minlength=M * M)
    entropy = float(corpus.NLN[counts].sum())
    return equality_weight * eq + entropy


def diagnostics(base, corpus) -> dict:
    streams = decode(base, corpus.msgs)
    return {
        "objective": objective(base, corpus),
        "equalities": equality_score_from_streams(streams),
        "aligned_equalities": equality_score_from_streams(streams, ALIGNED_ANCHORS),
        "phrase_group_equalities": [equality_score_from_streams(streams, x)
                                    for x in ANCHOR_GROUPS],
        "phrase_group_sizes": [len(x) for x in ANCHOR_GROUPS],
        "anchors": len(ANCHORS),
        "entropy_score": score_of(base, corpus),
        "distinct_slots": len({int(x) for msg in streams for x in msg}),
        "base": np.asarray(base).tolist(),
        "message0_slots": streams[0][:60],
    }


def anneal(corpus, iters, rng, base=None, t0=20.0, t1=0.05):
    base = (np.array(rng.sample(range(M), M), dtype=np.int64)
            if base is None else np.asarray(base).copy())
    cur = objective(base, corpus)
    best, best_base = cur, base.copy()
    for it in range(iters):
        temperature = t0 * (t1 / t0) ** (it / max(1, iters - 1))
        a, b = rng.sample(range(M), 2)
        base[a], base[b] = base[b], base[a]
        score = objective(base, corpus)
        if score >= cur or rng.random() < np.exp((score - cur) / temperature):
            cur = score
            if score > best:
                best, best_base = score, base.copy()
        else:
            base[a], base[b] = base[b], base[a]
    return best, best_base


def selftest() -> None:
    rng = random.Random(11)
    true_base, _, _, _, ciphertexts = gak_key_and_corpus(rng)
    corpus = make_corpus(ciphertexts, DUP_RANGES)
    true = diagnostics(true_base, corpus)
    random_rows = [diagnostics(np.array(rng.sample(range(M), M)), corpus)
                   for _ in range(100)]
    print(f"shifted phrase anchors={len(ANCHORS)}; aligned diagnostic={len(ALIGNED_ANCHORS)}")
    print(f"true: equalities={true['equalities']} objective={true['objective']:.1f} "
          f"entropy={true['entropy_score']:.1f} slots={true['distinct_slots']}")
    print(f"random: equality mean={np.mean([x['equalities'] for x in random_rows]):.2f} "
          f"max={max(x['equalities'] for x in random_rows)} "
          f"objective max={max(x['objective'] for x in random_rows):.1f}")


def basin() -> None:
    rng = random.Random(23)
    true_base, _, _, _, ciphertexts = gak_key_and_corpus(rng)
    corpus = make_corpus(ciphertexts, DUP_RANGES)
    print("swaps  equality mean/max  objective mean/max  entropy mean/max")
    for distance in (0, 1, 2, 3, 5, 8, 12, 20, 30, 40):
        rows = []
        for _ in range(40 if distance else 1):
            base = true_base.copy()
            for _ in range(distance):
                a, b = rng.sample(range(M), 2)
                base[a], base[b] = base[b], base[a]
            rows.append(diagnostics(base, corpus))
        print(f"{distance:5}  "
              f"{np.mean([x['equalities'] for x in rows]):7.1f}/{max(x['equalities'] for x in rows):3}  "
              f"{np.mean([x['objective'] for x in rows]):9.1f}/{max(x['objective'] for x in rows):.1f}  "
              f"{np.mean([x['entropy_score'] for x in rows]):8.1f}/{max(x['entropy_score'] for x in rows):.1f}")


def run_real(iters=10_000, restarts=4) -> None:
    corpus = make_corpus(REAL_MESSAGES, DUP_RANGES)
    # Matched null: independently relabel the 83 CT symbols in each message.
    # This preserves every within-message equality pattern, all isomorph shapes,
    # lag counts, and unigram counts, but destroys a common cross-message deck key.
    rr = random.Random(909)
    shuffled = []
    for msg in REAL_MESSAGES:
        relabel = rr.sample(range(M), M)
        shuffled.append(np.array([relabel[int(x)] for x in msg]))
    null_corpus = make_corpus(shuffled, DUP_RANGES)
    all_results = {}
    for name, active in (("null", null_corpus), ("real", corpus)):
        best = None
        for restart in range(restarts):
            t0 = time.time()
            _, base = anneal(active, iters, random.Random(10_000 + restart))
            row = diagnostics(base, active)
            print(f"{name} restart {restart}: eq={row['equalities']}/{len(ANCHORS)} "
                  f"groups={row['phrase_group_equalities']} "
                  f"obj={row['objective']:.1f} entropy={row['entropy_score']:.1f} "
                  f"slots={row['distinct_slots']} ({time.time()-t0:.0f}s)", flush=True)
            if best is None or row["objective"] > best["objective"]:
                best = row
        all_results[name] = best
    path = HERE / "checkpoints" / "gak_repeat_real.json"
    path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if command == "selftest":
        selftest()
    elif command == "basin":
        basin()
    elif command == "real":
        run_real(int(sys.argv[2]) if len(sys.argv) > 2 else 10_000,
                 int(sys.argv[3]) if len(sys.argv) > 3 else 4)
    else:
        raise SystemExit(f"unknown command: {command}")
