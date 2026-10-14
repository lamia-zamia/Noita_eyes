"""GPU (torch/CUDA) port of base_family_scan: exhaustive seeded-shuffle base
permutation scans at ~10-100x CPU throughput. Same decode+entropy objective;
a genuine base scores ~1600, the overfit floor is ~147-152.

Run with a CUDA-enabled torch environment:
    <venv python> base_family_scan_gpu.py selftest
    <venv python> base_family_scan_gpu.py msvc1 0 4294967296 [--gpu-load 0.5]
    <venv python> base_family_scan_gpu.py msvc2 START STOP
    <venv python> base_family_scan_gpu.py poro 1 2147483647

Checkpoints to checkpoints/base_scan_gpu_<family>.json after every chunk and
resumes from it if family+range match.
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from base_family_scan import msvc_shuffle, poro_shuffle, score_batch
from gak_attack import make_corpus
from eyedata import DUP_RANGES, load_real

N = 83
DEV = "cuda"
HERE = Path(__file__).resolve().parent


def gen_msvc(seeds: torch.Tensor, times: int) -> torch.Tensor:
    """Vectorized MSVC srand+std::random_shuffle for a batch of seeds."""
    q = seeds.numel()
    state = seeds.to(torch.int64) & 0xFFFFFFFF
    out = torch.arange(N, dtype=torch.int64, device=DEV).repeat(q, 1)
    rows = torch.arange(q, device=DEV)
    for _ in range(times):
        for i in range(1, N):
            state = (state * 214013 + 2531011) & 0xFFFFFFFF
            j = ((state >> 16) & 0x7FFF) % (i + 1)
            vi = out[:, i].clone()
            vj = out[rows, j]
            out[:, i] = vj
            out[rows, j] = vi
    return out


def gen_poro(seeds: torch.Tensor) -> torch.Tensor:
    """Vectorized poro CLGMRandom + VectorShuffle (Park-Miller minstd)."""
    q = seeds.numel()
    state = seeds.to(torch.int64)
    state = torch.where(state >= 2147483647, state // 2, state)

    def nxt(state):
        hi = state // 127773
        lo = state - hi * 127773
        s = 16807 * lo - 2836 * hi
        return torch.where(s <= 0, s + 2147483647, s)

    state = nxt(state)  # SetSeed warm-up
    out = torch.arange(N, dtype=torch.int64, device=DEV).repeat(q, 1)
    rows = torch.arange(q, device=DEV)
    for i in range(N - 1, -1, -1):
        state = nxt(state)
        # Random(0,i): int((i+1) * state * 4.656612875e-10), clamped to i
        j = ((i + 1) * state.to(torch.float64) * 4.656612875e-10).to(torch.int64)
        j = torch.clamp(j, max=i)
        vi = out[:, i].clone()
        vj = out[rows, j]
        out[:, i] = vj
        out[rows, j] = vi
    return out


class GpuCorpus:
    def __init__(self):
        corpus = make_corpus(load_real(), DUP_RANGES)
        self.msgs = [torch.tensor(np.asarray(m), dtype=torch.long, device=DEV)
                     for m in corpus.msgs]
        self.bigmask = torch.tensor(np.flatnonzero(corpus.bigmask), device=DEV)
        self.NLN = torch.tensor(corpus.NLN, dtype=torch.float32, device=DEV)
        self.cpu = corpus


def gpu_score_batch(bases: torch.Tensor, gc: GpuCorpus) -> torch.Tensor:
    q = bases.shape[0]
    rows = torch.arange(q, device=DEV)
    inv = torch.empty_like(bases)
    inv.scatter_(1, bases, torch.arange(N, device=DEV).repeat(q, 1))
    identity = torch.arange(N, dtype=torch.long, device=DEV)
    decoded_parts = []
    for message in gc.msgs:
        deck = identity.repeat(q, 1)
        pos = identity.repeat(q, 1)
        decoded = torch.empty((q, len(message)), dtype=torch.long, device=DEV)
        for i in range(len(message)):
            c = message[i]
            r = inv[rows, pos[:, c]]
            decoded[:, i] = r
            deck = torch.gather(deck, 1, bases)
            pos = torch.gather(inv, 1, pos)
            card0 = deck[:, 0].clone()
            cardr = deck[rows, r]
            deck[:, 0] = cardr
            deck[rows, r] = card0
            pos[rows, card0] = r
            pos[rows, cardr] = 0
        decoded_parts.append(decoded)
    plain = torch.cat(decoded_parts, dim=1)
    codes = plain[:, :-1] * N + plain[:, 1:]
    codes = codes[:, gc.bigmask]
    flat = codes + (rows * (N * N)).unsqueeze(1)
    counts = torch.bincount(flat.reshape(-1), minlength=q * N * N).reshape(q, N * N)
    return gc.NLN[counts].sum(dim=1)


def selftest():
    gc = GpuCorpus()
    seeds = list(range(1, 129))
    for family, cpu_fn, gpu_fn in (
            ("msvc1", lambda s: msvc_shuffle(s, 1),
             lambda t: gen_msvc(t, 1)),
            ("msvc2", lambda s: msvc_shuffle(s, 2),
             lambda t: gen_msvc(t, 2)),
            ("poro", poro_shuffle, gen_poro)):
        cpu_bases = np.stack([cpu_fn(s) for s in seeds])
        gpu_bases = gpu_fn(torch.tensor(seeds, device=DEV)).cpu().numpy()
        gen_ok = np.array_equal(cpu_bases, gpu_bases)
        cpu_scores = score_batch(cpu_bases, gc.cpu)
        gpu_scores = gpu_score_batch(torch.tensor(gpu_bases, device=DEV), gc).cpu().numpy()
        diff = np.abs(cpu_scores - gpu_scores).max()
        print(f"{family}: generation parity={gen_ok}  score max|diff|={diff:.4f}")
        assert gen_ok and diff < 0.5


def scan(family, start, stop, batch_size, gpu_load, keep=20, checkpoint=None):
    gc = GpuCorpus()
    ckpt = (Path(checkpoint) if checkpoint else
            HERE / "checkpoints" / f"base_scan_gpu_{family}_{start}_{stop}.json")
    ckpt.parent.mkdir(parents=True, exist_ok=True)
    top = []
    next_seed = start
    if ckpt.exists():
        prev = json.loads(ckpt.read_text(encoding="utf-8"))
        if prev.get("start") == start and prev.get("stop") == stop:
            next_seed = prev["next_seed"]
            top = [(r["score"], r["seed"]) for r in prev["top"]]
            print(f"resuming at seed {next_seed:,}")
    t0 = time.time()
    scanned_now = 0
    while next_seed < stop:
        chunk_end = min(next_seed + batch_size, stop)
        seeds = torch.arange(next_seed, chunk_end, device=DEV)
        if family == "poro":
            seeds = seeds.clamp(min=1)
        bases = gen_msvc(seeds, int(family[-1])) if family.startswith("msvc") else gen_poro(seeds)
        t_work = time.time()
        scores = gpu_score_batch(bases, gc)
        work = time.time() - t_work
        best_idx = int(torch.argmax(scores))
        for sc, sd in zip(scores.tolist(), range(next_seed, chunk_end)):
            if len(top) < keep:
                top.append((sc, sd))
                top.sort()
            elif sc > top[0][0]:
                top[0] = (sc, sd)
                top.sort()
        scanned_now += chunk_end - next_seed
        next_seed = chunk_end
        if (scanned_now // 1_000_000) != ((scanned_now - batch_size) // 1_000_000):
            rate = scanned_now / (time.time() - t0)
            eta = (stop - next_seed) / rate / 3600
            print(f"seed {next_seed:,}; best={top[-1][0]:.1f}; "
                  f"{rate:,.0f}/s; eta {eta:.1f}h", flush=True)
            ckpt.write_text(json.dumps({
                "family": family, "start": start, "stop": stop,
                "next_seed": next_seed,
                "top": [{"score": s, "seed": d} for s, d in sorted(top, reverse=True)],
            }, indent=2), encoding="utf-8")
        if gpu_load < 1.0:
            time.sleep(work * (1.0 - gpu_load) / gpu_load)
    ckpt.write_text(json.dumps({
        "family": family, "start": start, "stop": stop, "next_seed": next_seed,
        "done": True,
        "top": [{"score": s, "seed": d} for s, d in sorted(top, reverse=True)],
    }, indent=2), encoding="utf-8")
    for s, d in sorted(top, reverse=True)[:10]:
        print(f"{s:8.2f}  seed={d}")
    print(f"wrote {ckpt}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("family", choices=("selftest", "msvc1", "msvc2", "poro"))
    ap.add_argument("start", type=int, nargs="?")
    ap.add_argument("stop", type=int, nargs="?")
    ap.add_argument("--batch-size", type=int, default=16384)
    ap.add_argument("--gpu-load", type=float, default=0.5)
    ap.add_argument("--checkpoint", type=Path,
                    help="explicit resumable checkpoint path")
    args = ap.parse_args()
    if args.family == "selftest":
        selftest()
        return
    if args.start is None or args.stop is None or args.stop <= args.start:
        ap.error("need START STOP with START < STOP")
    scan(args.family, args.start, args.stop, args.batch_size, args.gpu_load,
         checkpoint=args.checkpoint)


if __name__ == "__main__":
    main()
