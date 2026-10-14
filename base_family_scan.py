"""Exhaustively score simple candidate base permutations for minimal GAK.

The blind annealer cannot cross the 83! search space.  This scanner instead
tests small, developer-plausible families exactly.  A genuine base should score
far above both random candidates and the annealed real-data overfit floor (185).

Families:
  affine                 B[x] = a*x+b (mod 83), all 6,806 choices
  poro START STOP        poro VectorShuffle using its exact CLGMRandom
  msvc1 START STOP       MSVC srand(seed) + std::random_shuffle (Dinkumware), once
  msvc2 START STOP       same, shuffled twice with the continuing rand() stream
                         (CardCreator shuffles its deck twice)

Examples:
  python base_family_scan.py affine
  python base_family_scan.py poro 1 10000
  python base_family_scan.py msvc1 0 1000000
"""

from __future__ import annotations

import argparse
import heapq
import itertools
import json
import time
from pathlib import Path

import numpy as np

from gak_attack import decode, make_corpus, score_of
from eyedata import DUP_RANGES, load_real


N = 83
HERE = Path(__file__).resolve().parent


def poro_shuffle(seed: int) -> np.ndarray:
    """Exact poro CLGMRandom + VectorShuffle behavior for a vector of length 83."""
    if seed <= 0:
        raise ValueError("CLGMRandom asserts on a zero seed")
    # SetSeed halves only once when seed >= modulus, then calls Next once.
    state = float(seed)
    if state >= 2147483647.0:
        state /= 2.0

    def nxt() -> float:
        nonlocal state
        iseed = int(state)
        hi = iseed // 127773
        lo = iseed - hi * 127773
        iseed = 16807 * lo - 2836 * hi
        if iseed <= 0:
            iseed += 2147483647
        state = float(iseed)
        return state * 4.656612875e-10

    nxt()  # CLGMRandom::SetSeed warm-up
    out = np.arange(N, dtype=np.int64)
    for i in range(N - 1, -1, -1):
        j = int((i + 1) * nxt())  # Random(0,i)
        # Floating rounding should never produce i+1 for this generator.
        if j > i:
            j = i
        out[i], out[j] = out[j], out[i]
    return out


def msvc_shuffle(seed: int, times: int) -> np.ndarray:
    """MSVC rand() LCG + Dinkumware std::random_shuffle, applied `times` times
    with one continuing rand() stream. For n=83 each element needs exactly one
    rand() call (Index <= RANDOM_MAX), j = rand() % (i+1), i ascending 1..n-1."""
    state = seed & 0xFFFFFFFF

    def rand15() -> int:
        nonlocal state
        state = (state * 214013 + 2531011) & 0xFFFFFFFF
        return (state >> 16) & 0x7FFF

    out = list(range(N))
    for _ in range(times):
        for i in range(1, N):
            j = rand15() % (i + 1)
            out[i], out[j] = out[j], out[i]
    return np.array(out, dtype=np.int64)


def msvc_candidates(start: int, stop: int, times: int):
    for seed in range(start, stop):
        yield f"seed={seed}", msvc_shuffle(seed, times)


def affine_candidates():
    for a in range(1, N):
        for b in range(N):
            yield f"a={a},b={b}", np.array([(a * x + b) % N for x in range(N)])


def poro_candidates(start: int, stop: int):
    for seed in range(start, stop):
        yield f"seed={seed}", poro_shuffle(seed)


def score_batch(bases: np.ndarray, corpus) -> np.ndarray:
    """Vectorized equivalent of gak_attack.score_of for many candidate bases."""
    q = len(bases)
    rows = np.arange(q)
    inv = np.empty_like(bases)
    inv[rows[:, None], bases] = np.arange(N)
    decoded_parts = []
    identity = np.arange(N, dtype=np.int64)
    for message in corpus.msgs:
        deck = np.broadcast_to(identity, (q, N)).copy()
        pos = np.broadcast_to(identity, (q, N)).copy()
        decoded = np.empty((q, len(message)), dtype=np.int16)
        for i, c in enumerate(message):
            r = inv[rows, pos[:, int(c)]]
            decoded[:, i] = r
            deck = np.take_along_axis(deck, bases, axis=1)
            pos = np.take_along_axis(inv, pos, axis=1)
            card0 = deck[:, 0].copy()
            cardr = deck[rows, r].copy()
            deck[:, 0] = cardr
            deck[rows, r] = card0
            pos[rows, card0] = r
            pos[rows, cardr] = 0
        decoded_parts.append(decoded)
    plain = np.concatenate(decoded_parts, axis=1)
    codes = plain[:, :-1].astype(np.int32) * N + plain[:, 1:]
    codes = codes[:, corpus.bigmask]
    scores = np.empty(q, dtype=float)
    for i in range(q):
        counts = np.bincount(codes[i], minlength=N * N)
        scores[i] = corpus.NLN[counts].sum()
    return scores


def scan(candidates, family: str, keep: int = 20, batch_size: int = 256) -> dict:
    corpus = make_corpus(load_real(), DUP_RANGES)
    heap: list[tuple[float, str, list[int]]] = []
    count = 0
    t0 = time.time()
    iterator = iter(candidates)
    while True:
        batch = list(itertools.islice(iterator, batch_size))
        if not batch:
            break
        labels = [x[0] for x in batch]
        bases = np.stack([x[1] for x in batch])
        scores = score_batch(bases, corpus)
        for score, label, base in zip(scores, labels, bases):
            item = (float(score), label, base.tolist())
            if len(heap) < keep:
                heapq.heappush(heap, item)
            elif score > heap[0][0]:
                heapq.heapreplace(heap, item)
        count += len(batch)
        if count // 10_000 != (count - len(batch)) // 10_000:
            print(f"scanned {count:,}; best={max(heap)[0]:.1f}; {time.time()-t0:.0f}s", flush=True)
    top = []
    for score, label, base_list in sorted(heap, reverse=True):
        streams = decode(np.array(base_list), corpus.msgs)
        distinct = len({int(x) for msg in streams for x in msg})
        top.append({"score": score, "label": label, "distinct_slots": distinct,
                    "base": base_list, "message0_slots": streams[0][:50]})
    return {"family": family, "candidates": count, "seconds": time.time() - t0, "top": top}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("family", choices=("affine", "poro", "msvc1", "msvc2"))
    ap.add_argument("start", type=int, nargs="?")
    ap.add_argument("stop", type=int, nargs="?")
    ap.add_argument("--keep", type=int, default=20)
    ap.add_argument("--batch-size", type=int, default=256)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    if args.family == "affine":
        candidates = affine_candidates()
        suffix = "affine"
    elif args.family in ("msvc1", "msvc2"):
        if args.start is None or args.stop is None or args.start < 0 or args.stop <= args.start:
            ap.error(f"{args.family} requires integer START STOP with 0 <= START < STOP")
        candidates = msvc_candidates(args.start, args.stop, int(args.family[-1]))
        suffix = f"{args.family}_{args.start}_{args.stop}"
    else:
        if args.start is None or args.stop is None or args.start < 1 or args.stop <= args.start:
            ap.error("poro requires integer START STOP with 1 <= START < STOP")
        candidates = poro_candidates(args.start, args.stop)
        suffix = f"poro_{args.start}_{args.stop}"
    result = scan(candidates, args.family, args.keep, args.batch_size)
    for row in result["top"][:10]:
        print(f"{row['score']:8.2f}  slots={row['distinct_slots']:2}  {row['label']}")
    output = args.output or HERE / "checkpoints" / f"base_scan_{suffix}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
