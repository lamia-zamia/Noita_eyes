"""Scan geometry-derived base permutations for the minimal GAK model.

The 83 ciphertext symbols are exactly the base-5 values 0..82, hence points in
a truncated 5x5x5 cube.  Petri Purho's public tools commonly derive ordering
from grid position.  This tests the concrete construction:

1. order the 83 points after permuting axes, with optional reflection and
   row/plane-alternating (boustrophedon) direction;
2. apply an affine permutation to their ranks, f(k) = a*k+b (mod 83);
3. conjugate f back to the published glyph values to obtain the GAK base B.

The identity traversal reproduces the affine family already scanned by
``base_family_scan.py``.  The other traversals are its geometry-derived
extension.  A real base is expected near 1,600 entropy score; null candidates
are around 145--170 and the best blind real-data overfit is about 185.

Usage:
    python geometry_base_scan.py
    python geometry_base_scan.py --gpu
"""

from __future__ import annotations

import argparse
import heapq
import itertools
import json
import time
from pathlib import Path

import numpy as np

from base_family_scan import score_batch
from gak_attack import decode, make_corpus, score_of
from gak_repeat_attack import (ALIGNED_ANCHORS, ANCHOR_GROUPS,
                               equality_score_from_streams)
from eyedata import DUP_RANGES, M, load_real


HERE = Path(__file__).resolve().parent


def digits(value: int) -> tuple[int, int, int]:
    """Three base-5 digits, most significant first."""
    return value // 25, (value // 5) % 5, value % 5


def traversal(axis_order: tuple[int, int, int], rule_mask: int) -> np.ndarray:
    """A reflected/permuted grid traversal, optionally serpentine.

    Bits 0..2 reverse each ordered axis unconditionally. Bit 3 flips axis 1
    on odd axis-0 rows. Bits 4 and 5 flip axis 2 on odd axis-0/axis-1 planes.
    With bits 3..5 clear this is ordinary reflected lexicographic order.
    """
    def key(value: int):
        point = digits(value)
        coords = [point[axis] for axis in axis_order]
        flip0 = bool(rule_mask & 1)
        flip1 = bool(rule_mask & 2) ^ (bool(rule_mask & 8) and coords[0] % 2 == 1)
        flip2 = (bool(rule_mask & 4)
                 ^ (bool(rule_mask & 16) and coords[0] % 2 == 1)
                 ^ (bool(rule_mask & 32) and coords[1] % 2 == 1))
        flips = (flip0, flip1, flip2)
        return tuple(4 - coord if flip else coord
                     for coord, flip in zip(coords, flips))
    return np.array(sorted(range(M), key=key), dtype=np.int64)


def traversals(lex_only: bool = False):
    seen: set[tuple[int, ...]] = set()
    for axes in itertools.permutations(range(3)):
        for mask in range(8 if lex_only else 64):
            order = traversal(axes, mask)
            signature = tuple(order.tolist())
            if signature not in seen:
                seen.add(signature)
                yield axes, mask, order


def conjugate_affine(order: np.ndarray, a: int, b: int) -> np.ndarray:
    """B[order[k]] = order[(a*k+b) mod 83]."""
    base = np.empty(M, dtype=np.int64)
    ranks = np.arange(M)
    base[order] = order[(a * ranks + b) % M]
    return base


def diagnostics(base: np.ndarray, corpus) -> dict:
    streams = decode(base, corpus.msgs)
    return {
        "entropy_score": score_of(base, corpus),
        "aligned_equalities": equality_score_from_streams(streams, ALIGNED_ANCHORS),
        "aligned_total": len(ALIGNED_ANCHORS),
        "repeat_group_equalities": [equality_score_from_streams(streams, group)
                                    for group in ANCHOR_GROUPS],
        "repeat_group_totals": [len(group) for group in ANCHOR_GROUPS],
        "distinct_slots": len({int(x) for msg in streams for x in msg}),
        "message0_slots": streams[0][:50],
        "base": base.tolist(),
    }


def scan(batch_size: int, keep: int, lex_only: bool = False) -> dict:
    corpus = make_corpus(load_real(), DUP_RANGES)
    orders = list(traversals(lex_only))
    heap: list[tuple[float, int, int, int, int, list[int]]] = []
    pending = []
    count = 0
    t0 = time.time()

    def score_pending() -> None:
        nonlocal count
        if not pending:
            return
        bases = np.stack([row[-1] for row in pending])
        scores = score_batch(bases, corpus)
        for score, (order_id, axes, mask, a, b, base) in zip(scores, pending):
            item = (float(score), order_id, a, b, mask, base.tolist())
            if len(heap) < keep:
                heapq.heappush(heap, item)
            elif item > heap[0]:
                heapq.heapreplace(heap, item)
        count += len(pending)
        pending.clear()

    for order_id, (axes, mask, order) in enumerate(orders):
        for a in range(1, M):
            for b in range(M):
                pending.append((order_id, axes, mask, a, b,
                                conjugate_affine(order, a, b)))
                if len(pending) >= batch_size:
                    score_pending()
        print(f"traversal {order_id + 1}/{len(orders)}; candidates={count:,}; "
              f"best={max(heap)[0]:.2f}", flush=True)
    score_pending()

    top = []
    for score, order_id, a, b, mask, base_list in sorted(heap, reverse=True):
        axes = orders[order_id][0]
        row = {
            "score": score,
            "order_id": order_id,
            "axes": list(axes),
            "traversal_rule": mask,
            "a": a,
            "b": b,
        }
        row.update(diagnostics(np.array(base_list, dtype=np.int64), corpus))
        top.append(row)
    return {
        "family": "base5_geometry_affine_conjugates",
        "traversals": len(orders),
        "candidates": count,
        "seconds": time.time() - t0,
        "top": top,
    }


def scan_gpu(batch_size: int, keep: int, lex_only: bool = False) -> dict:
    """CUDA version; imports torch only when explicitly requested."""
    import torch
    from base_family_scan_gpu import GpuCorpus, gpu_score_batch

    gc = GpuCorpus()
    corpus = gc.cpu
    orders = list(traversals(lex_only))
    heap: list[tuple[float, int, int, int, int, list[int]]] = []
    count = 0
    t0 = time.time()
    for order_id, (axes, mask, order) in enumerate(orders):
        rows = []
        labels = []
        for a in range(1, M):
            for b in range(M):
                rows.append(conjugate_affine(order, a, b))
                labels.append((a, b))
                if len(rows) >= batch_size:
                    bases = np.stack(rows)
                    scores = gpu_score_batch(
                        torch.tensor(bases, dtype=torch.long, device="cuda"), gc)
                    for score, (aa, bb), base in zip(scores.tolist(), labels, bases):
                        item = (float(score), order_id, aa, bb, mask, base.tolist())
                        if len(heap) < keep:
                            heapq.heappush(heap, item)
                        elif item > heap[0]:
                            heapq.heapreplace(heap, item)
                    count += len(rows)
                    rows.clear()
                    labels.clear()
        if rows:
            bases = np.stack(rows)
            scores = gpu_score_batch(
                torch.tensor(bases, dtype=torch.long, device="cuda"), gc)
            for score, (aa, bb), base in zip(scores.tolist(), labels, bases):
                item = (float(score), order_id, aa, bb, mask, base.tolist())
                if len(heap) < keep:
                    heapq.heappush(heap, item)
                elif item > heap[0]:
                    heapq.heapreplace(heap, item)
            count += len(rows)
        print(f"traversal {order_id + 1}/{len(orders)}; candidates={count:,}; "
              f"best={max(heap)[0]:.2f}", flush=True)

    top = []
    for score, order_id, a, b, mask, base_list in sorted(heap, reverse=True):
        row = {
            "score": score,
            "order_id": order_id,
            "axes": list(orders[order_id][0]),
            "traversal_rule": mask,
            "a": a,
            "b": b,
        }
        row.update(diagnostics(np.array(base_list, dtype=np.int64), corpus))
        top.append(row)
    return {
        "family": "base5_geometry_affine_conjugates",
        "device": "cuda",
        "traversals": len(orders),
        "candidates": count,
        "seconds": time.time() - t0,
        "top": top,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--keep", type=int, default=30)
    parser.add_argument("--gpu", action="store_true")
    parser.add_argument("--lex-only", action="store_true",
                        help="scan only the 48 non-serpentine traversals")
    parser.add_argument("--output", type=Path,
                        default=HERE / "checkpoints" / "base_scan_geometry.json")
    args = parser.parse_args()
    result = (scan_gpu(args.batch_size, args.keep, args.lex_only) if args.gpu
              else scan(args.batch_size, args.keep, args.lex_only))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    for row in result["top"][:10]:
        print(f"{row['score']:8.2f} aligned={row['aligned_equalities']:3}/266 "
              f"repeat={row['repeat_group_equalities']} axes={row['axes']} "
              f"rule={row['traversal_rule']} a={row['a']} b={row['b']}")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
