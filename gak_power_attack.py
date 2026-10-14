"""Noisy power-constraint attack on the minimal-GAK base permutation.

Before intervening swap points are hit, two occurrences of the same plaintext
at depths differing by d obey B**d(cipher_a) == cipher_b.  Published repeated
phrases therefore give noisy constraints directly on cycles of B, without
running the full stateful decoder.

Commands:
    python gak_power_attack.py selftest
    python gak_power_attack.py basin
    python gak_power_attack.py real [ITERS] [RESTARTS]
"""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

import numpy as np

from gak_attack import gak_key_and_corpus, make_corpus, score_of, decode
from gak_repeat_attack import ANCHOR_GROUPS
from eyedata import DUP_RANGES, M, load_real


HERE = Path(__file__).resolve().parent


def make_constraints(messages):
    groups = []
    for anchors in ANCHOR_GROUPS:
        rows = []
        for a, i, b, j in anchors:
            d = j - i
            if d:  # d=0 is a key-independent identical-CT anchor
                rows.append((int(messages[a][i]), int(messages[b][j]), d))
        groups.append(rows)
    return groups


def power_scores(base, groups):
    max_forward = max((d for g in groups for _, _, d in g if d > 0), default=0)
    max_reverse = max((-d for g in groups for _, _, d in g if d < 0), default=0)
    forward = np.empty((max_forward + 1, M), dtype=np.int16)
    forward[0] = np.arange(M)
    for d in range(1, max_forward + 1):
        forward[d] = base[forward[d - 1]]
    inverse = np.empty(M, dtype=np.int64)
    inverse[base] = np.arange(M)
    reverse = np.empty((max_reverse + 1, M), dtype=np.int16)
    reverse[0] = np.arange(M)
    for d in range(1, max_reverse + 1):
        reverse[d] = inverse[reverse[d - 1]]
    out = []
    for group in groups:
        score = 0
        for x, y, d in group:
            score += int((forward[d, x] if d > 0 else reverse[-d, x]) == y)
        out.append(score)
    return out


def total_score(base, groups):
    return sum(power_scores(base, groups))


def anneal(groups, iters, rng, base=None, t0=2.0, t1=0.01):
    base = (np.array(rng.sample(range(M), M), dtype=np.int64)
            if base is None else np.asarray(base).copy())
    cur = total_score(base, groups)
    best, best_base = cur, base.copy()
    for it in range(iters):
        temperature = t0 * (t1 / t0) ** (it / max(1, iters - 1))
        a, b = rng.sample(range(M), 2)
        base[a], base[b] = base[b], base[a]
        score = total_score(base, groups)
        if score >= cur or rng.random() < np.exp((score - cur) / temperature):
            cur = score
            if score > best:
                best, best_base = score, base.copy()
        else:
            base[a], base[b] = base[b], base[a]
    return best, best_base


def selftest():
    rng = random.Random(11)
    true_base, _, _, _, ciphertexts = gak_key_and_corpus(rng)
    groups = make_constraints(ciphertexts)
    truth = power_scores(true_base, groups)
    random_scores = [power_scores(np.array(rng.sample(range(M), M)), groups)
                     for _ in range(200)]
    print("constraints:", list(map(len, groups)))
    print("true:", truth, "total", sum(truth))
    totals = [sum(x) for x in random_scores]
    print(f"random mean={np.mean(totals):.2f} max={max(totals)}")


def basin():
    rng = random.Random(23)
    true_base, _, _, _, ciphertexts = gak_key_and_corpus(rng)
    groups = make_constraints(ciphertexts)
    print("swaps  power mean/max")
    for distance in (0, 1, 2, 3, 5, 8, 12, 20, 30, 40):
        scores = []
        for _ in range(100 if distance else 1):
            base = true_base.copy()
            for _ in range(distance):
                a, b = rng.sample(range(M), 2)
                base[a], base[b] = base[b], base[a]
            scores.append(total_score(base, groups))
        print(f"{distance:5}  {np.mean(scores):7.2f}/{max(scores):2}")


def cayley_distance(p, q):
    rel = np.asarray(p)[np.argsort(np.asarray(q))]
    seen = np.zeros(M, dtype=bool)
    cycles = 0
    for start in range(M):
        if not seen[start]:
            cycles += 1
            x = start
            while not seen[x]:
                seen[x] = True
                x = rel[x]
    return M - cycles


def recover(iters=50_000, restarts=8):
    """Decisive synthetic test: anneal from RANDOM starts, measure distance to truth."""
    rng = random.Random(11)
    true_base, _, _, _, ciphertexts = gak_key_and_corpus(rng)
    groups = make_constraints(ciphertexts)
    truth_power = total_score(true_base, groups)
    print(f"truth power = {truth_power}/{sum(map(len, groups))}")
    for restart in range(restarts):
        t0 = time.time()
        power, base = anneal(groups, iters, random.Random(900 + restart))
        dist = cayley_distance(base, true_base)
        print(f"restart {restart}: power={power} dist-to-truth={dist} "
              f"({time.time()-t0:.1f}s)", flush=True)


def run_real(iters=50_000, restarts=8):
    messages = load_real()
    groups = make_constraints(messages)
    corpus = make_corpus(messages, DUP_RANGES)
    rows = []
    for restart in range(restarts):
        t0 = time.time()
        power, base = anneal(groups, iters, random.Random(50_000 + restart))
        entropy = score_of(base, corpus)
        streams = decode(base, corpus.msgs)
        row = {"power": power, "groups": power_scores(base, groups),
               "entropy": entropy,
               "distinct_slots": len({int(x) for s in streams for x in s}),
               "base": base.tolist(), "message0_slots": streams[0][:60]}
        rows.append(row)
        print(f"restart {restart}: power={power}/{sum(map(len, groups))} "
              f"groups={row['groups']} entropy={entropy:.1f} "
              f"slots={row['distinct_slots']} ({time.time()-t0:.1f}s)", flush=True)
    rows.sort(key=lambda x: (x["power"], x["entropy"]), reverse=True)
    path = HERE / "checkpoints" / "gak_power_real.json"
    path.write_text(json.dumps({"constraints": list(map(len, groups)), "runs": rows}, indent=2),
                    encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if command == "selftest":
        selftest()
    elif command == "basin":
        basin()
    elif command == "recover":
        recover(int(sys.argv[2]) if len(sys.argv) > 2 else 50_000,
                int(sys.argv[3]) if len(sys.argv) > 3 else 8)
    elif command == "real":
        run_real(int(sys.argv[2]) if len(sys.argv) > 2 else 50_000,
                 int(sys.argv[3]) if len(sys.argv) > 3 else 8)
    else:
        raise SystemExit(f"unknown command: {command}")
