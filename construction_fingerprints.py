"""Compare candidate deck constructions against ciphertext-only fingerprints.

This is a model-selection harness, not a key search.  It asks whether a proposed
mechanism makes unusual properties of the eyes (especially the lag-4 equality
excess) typical across random keys, rather than merely allowing a hand-picked
example to reproduce them.

Usage:
    python construction_fingerprints.py --trials 500
    python construction_fingerprints.py --trials 2000 --output checkpoints/fingerprints.json
"""

from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

import numpy as np

import gak


N = 83
MAX_LAG = 50
HERE = Path(__file__).resolve().parent


def fingerprints(messages: list[list[int]]) -> dict:
    """Return label-invariant statistics for a list of ciphertext messages."""
    lags = [
        sum(sum(a == b for a, b in zip(msg, msg[d:])) for msg in messages)
        for d in range(1, MAX_LAG + 1)
    ]
    flat = [x for msg in messages for x in msg]
    counts = np.bincount(flat, minlength=N)
    pairs = len(flat) * (len(flat) - 1)
    aligned_equal = 0
    shared_runs = []
    for i, a in enumerate(messages):
        for b in messages[i + 1:]:
            eq = [x == y for x, y in zip(a, b)]
            aligned_equal += sum(eq)
            run = 0
            for same in eq + [False]:
                if same:
                    run += 1
                elif run:
                    if run >= 2:
                        shared_runs.append(run)
                    run = 0
    return {
        "lags": lags,
        "doubles": lags[0],
        "used": int(np.count_nonzero(counts)),
        "ioc_x83": float(N * np.dot(counts, counts - 1) / pairs),
        "aligned_equal": aligned_equal,
        "shared_run_count": len(shared_runs),
        "shared_run_chars": sum(shared_runs),
        "max_shared_run": max(shared_runs, default=0),
    }


def structured_plaintexts(rng: random.Random) -> list[list[int]]:
    """English-like plaintext with the known shared/repeated-section geometry."""
    return gak.make_plaintexts(rng)


def iid_plaintexts(rng: random.Random, alphabet: int = 26) -> list[list[int]]:
    """Control: same message lengths, without language or shared sections."""
    return [[rng.randrange(alphabet) for _ in range(n)] for n in gak.LENGTHS]


def shuffled_plaintexts(rng: random.Random) -> list[list[int]]:
    """Control: preserve each structured message's unigram counts only."""
    pts = structured_plaintexts(rng)
    for msg in pts:
        rng.shuffle(msg)
    return pts


def encrypt_move_top_to_k(mapping: list[int], messages: list[list[int]]) -> list[list[int]]:
    """XGAK candidate discussed in Discord: read at k, move top card to k."""
    out = []
    for msg in messages:
        deck = list(range(N))
        ct = []
        for letter in msg:
            k = mapping[letter]
            ct.append(deck[k])
            top = deck.pop(0)
            deck.insert(k, top)
        out.append(ct)
    return out


def move_top_to_k(rng: random.Random, messages: list[list[int]], alphabet: int = 26):
    # k=0 would permit doubles; distinct indices make the action reversible.
    mapping = rng.sample(range(1, N), alphabet)
    return encrypt_move_top_to_k(mapping, messages)


def minimal_gak(rng: random.Random, messages: list[list[int]], alphabet: int = 26):
    _, _, perms = gak.rand_key(rng, nletters=alphabet)
    return [gak.encrypt(perms, msg) for msg in messages]


def _top_swap(k: int) -> np.ndarray:
    t = np.arange(N)
    t[0], t[k] = t[k], t[0]
    return t


TOP_SWAPS = [_top_swap(k) for k in range(N)]


def shared_base_swaps(
    rng: random.Random,
    messages: list[list[int]],
    alphabet: int = 26,
    swaps: int = 3,
):
    """GAK actions made from one random base plus n top-card transpositions."""
    base = np.array(rng.sample(range(N), N), dtype=np.int64)
    perms: list[np.ndarray] = []
    targets: set[int] = set()
    for _ in range(alphabet):
        for _attempt in range(10_000):
            p = base.copy()
            for _ in range(swaps):
                p = p[TOP_SWAPS[rng.randrange(1, N)]]
            target = int(p[0])
            if target and target not in targets:
                targets.add(target)
                perms.append(p)
                break
        else:
            raise RuntimeError("could not construct distinct nonzero GAK actions")
    return [gak.encrypt(perms, msg) for msg in messages]


def ciphertext_shuffle(rng: random.Random, messages: list[list[int]]):
    out = [msg.copy() for msg in messages]
    for msg in out:
        rng.shuffle(msg)
    return out


def summarize(samples: list[dict], real: dict) -> dict:
    lag_matrix = np.array([s["lags"] for s in samples], dtype=float)
    means = lag_matrix.mean(axis=0)
    stds = lag_matrix.std(axis=0, ddof=1)
    real_lags = np.array(real["lags"])
    z = np.divide(real_lags - means, stds, out=np.full(MAX_LAG, np.nan), where=stds > 0)
    real4 = real["lags"][3]
    real_like = np.array([
        s["doubles"] == real["doubles"]
        and s["used"] == real["used"]
        and abs(s["ioc_x83"] - real["ioc_x83"]) <= 0.15
        for s in samples
    ])
    conditioned = lag_matrix[real_like, 3]
    return {
        "trials": len(samples),
        "lag4": {
            "real": real4,
            "mean": float(means[3]),
            "sd": float(stds[3]),
            "real_z": float(z[3]),
            "p_ge_real": float(np.mean(lag_matrix[:, 3] >= real4)),
        },
        "largest_real_z": [
            {"lag": int(i + 1), "z": float(z[i]), "real": int(real_lags[i]),
             "model_mean": float(means[i])}
            for i in np.argsort(np.nan_to_num(z, nan=-math.inf))[-5:][::-1]
        ],
        "doubles": {
            "real": real["doubles"],
            "mean": float(np.mean([s["doubles"] for s in samples])),
            "p_zero": float(np.mean([s["doubles"] == 0 for s in samples])),
        },
        "real_like_filter": {
            "definition": "doubles=0, used=83, abs(IoC*83-real)<=0.15",
            "accepted": int(real_like.sum()),
            "fraction": float(real_like.mean()),
            "lag4_mean": float(conditioned.mean()) if len(conditioned) else None,
            "lag4_p_ge_real": float(np.mean(conditioned >= real4)) if len(conditioned) else None,
        },
        "used_mean": float(np.mean([s["used"] for s in samples])),
        "ioc_x83_mean": float(np.mean([s["ioc_x83"] for s in samples])),
        "aligned_structure": {
            name: {
                "real": real[name],
                "mean": float(np.mean([s[name] for s in samples])),
                "p_ge_real": float(np.mean([s[name] >= real[name] for s in samples])),
            }
            for name in ("aligned_equal", "shared_run_count", "shared_run_chars", "max_shared_run")
        },
    }


def run(trials: int, seed: int) -> dict:
    real_messages = list(json.loads((HERE / "trigrams.json").read_text()).values())
    real = fingerprints(real_messages)
    models = {
        "ciphertext_shuffle": lambda r, p: ciphertext_shuffle(r, real_messages),
        "move_top_to_k": move_top_to_k,
        "minimal_gak_1_swap": minimal_gak,
        "shared_base_3_swaps": lambda r, p: shared_base_swaps(r, p, swaps=3),
        "shared_base_5_swaps": lambda r, p: shared_base_swaps(r, p, swaps=5),
    }
    regimes = {
        "structured_english": structured_plaintexts,
        "shuffled_unigrams": shuffled_plaintexts,
        "iid_26": iid_plaintexts,
    }
    results = {"seed": seed, "real": real, "models": {}}
    for model_index, (model_name, model) in enumerate(models.items()):
        results["models"][model_name] = {}
        # The ciphertext shuffle null does not consume a hypothetical plaintext.
        active_regimes = {"observed_messages": lambda r: real_messages} if model_name == "ciphertext_shuffle" else regimes
        for regime_index, (regime_name, make_pt) in enumerate(active_regimes.items()):
            samples = []
            stream_seed = seed + 1_000_003 * model_index + 10_007 * regime_index
            rng = random.Random(stream_seed)
            for _ in range(trials):
                pt = make_pt(rng)
                samples.append(fingerprints(model(rng, pt)))
            results["models"][model_name][regime_name] = summarize(samples, real)
    return results


def print_report(result: dict) -> None:
    real = result["real"]
    print(f"real: lag4={real['lags'][3]} doubles={real['doubles']} "
          f"used={real['used']} IoC*83={real['ioc_x83']:.3f} "
          f"aligned={real['aligned_equal']} shared-run-chars={real['shared_run_chars']}")
    print("model / plaintext                 lag4 mean+/-sd   z(real)  P(>=26)  real-like  cond.P")
    for model, regimes in result["models"].items():
        for regime, s in regimes.items():
            x = s["lag4"]
            f = s["real_like_filter"]
            cp = "n/a" if f["lag4_p_ge_real"] is None else f"{f['lag4_p_ge_real']:.4f}"
            print(f"{model[:22]:22} / {regime[:18]:18} "
                  f"{x['mean']:5.2f}+/-{x['sd']:<5.2f} {x['real_z']:8.2f}  "
                  f"{x['p_ge_real']:7.4f}  {f['accepted']:4}/{s['trials']:<4} {cp:>7}")
    print("\naligned shared-section structure (mean; P >= real)")
    for model, regimes in result["models"].items():
        for regime, s in regimes.items():
            a = s["aligned_structure"]
            print(f"{model[:22]:22} / {regime[:18]:18} "
                  f"eq {a['aligned_equal']['mean']:6.1f};{a['aligned_equal']['p_ge_real']:.3f} "
                  f"run-chars {a['shared_run_chars']['mean']:6.1f};{a['shared_run_chars']['p_ge_real']:.3f} "
                  f"max {a['max_shared_run']['mean']:4.1f};{a['max_shared_run']['p_ge_real']:.3f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=500)
    ap.add_argument("--seed", type=int, default=20260711)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    result = run(args.trials, args.seed)
    print_report(result)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
