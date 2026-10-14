"""Divergence-signature test + hit-event fingerprint for one-swap GAK.

Theory: inside a shared-plaintext region between messages A and B whose earlier
plaintext differs only at position 0, write c_i = P_{a0}(w_i) with w_i shared.
For the minimal family P_a = B o (0 r_a), P_A and P_B disagree only on
{0, r_A, r_B}, so a ciphertext divergence at position i is FORCED to one of:

  case W0 : c_A[i] == c_A[0] and c_B[i] == c_B[0]   (w_i = 0)
  case WRA: c_B[i] == c_A[0] and c_A[i] == B(0)      (w_i = r_A)
  case WRB: c_A[i] == c_B[0] and c_B[i] == B(0)      (w_i = r_B)

with B(0) one global constant across all events in all message pairs. Each such
event is an exact equation on B — a ciphertext signal not subject to the
blind-key cancellation of aligned anchors.

Verdict on real data (2026-07-11): the test validates on synthetic (9/17
divergences tagged, B(0) recovered exactly) but is VACUOUS on the real corpus:
the pure shared regions contain zero divergences. Quantified as a fingerprint,
one-swap GAK synthetics produce zero hit events with probability ~0.10
(mean 7.3, 500 trials) — soft tension, not a rejection.

    python divergence_signature.py signature    # synthetic validation + real read
    python divergence_signature.py fingerprint  # hit-event count null distribution
    python divergence_signature.py swapcount    # P(0 events) vs swaps-per-letter
"""

import random
import sys

import numpy as np

import gak
import isomorphs
from gak_attack import gak_key_and_corpus
from eyedata import load_real

# Pure regions: earlier plaintext differs only at position 0 (community-established
# shared-prefix structure), so the three-case algebra above applies exactly.
PURE_REGIONS = [
    ([0, 1, 2], range(1, 25)),
    ([3, 4, 5, 6, 7, 8], range(1, 6)),
    ([4, 6, 7, 8], range(6, 10)),
    ([6, 7, 8], range(10, 21)),
]


def spans_from_shared(msgs, minrun=2, maxgap=6):
    """Bridge same-position shared runs over short gaps; under a continuous-
    shared-plaintext hypothesis the gaps are candidate divergence positions."""
    spans = []
    runs = {}
    for r in isomorphs.shared_sections(msgs, minrun=minrun):
        runs.setdefault((r["m1"], r["m2"]), []).append(
            (r["start"], r["start"] + r["length"] - 1))
    for (a, b), rr in sorted(runs.items()):
        rr.sort()
        cur_lo, cur_hi = rr[0]
        for lo, hi in rr[1:]:
            if lo - cur_hi - 1 <= maxgap:
                cur_hi = hi
            else:
                spans.append((a, b, cur_lo, cur_hi))
                cur_lo, cur_hi = lo, hi
        spans.append((a, b, cur_lo, cur_hi))
    return spans


def classify_divergences(msgs, b0=None):
    """Find divergences inside bridged spans and tag the forced signatures."""
    out = []
    for a, b, lo, hi in spans_from_shared(msgs):
        A, B = msgs[a], msgs[b]
        for i in range(lo, min(hi + 1, len(A), len(B))):
            if A[i] == B[i]:
                continue
            tags = []
            if A[i] == A[0] and B[i] == B[0]:
                tags.append("W0")
            if B[i] == A[0]:
                tags.append(f"WRA(B0cand={A[i]})")
            if A[i] == B[0]:
                tags.append(f"WRB(B0cand={B[i]})")
            if b0 is not None and b0 in (A[i], B[i]):
                tags.append("==B(0)")
            out.append((a, b, i, A[i], B[i], tags))
    return out


def report_signature(msgs, title, b0=None):
    rows = classify_divergences(msgs, b0=b0)
    tagged = [r for r in rows if r[5]]
    print(f"=== {title}: {len(rows)} divergence positions, {len(tagged)} tagged "
          f"(chance ~{len(rows) * 4 / gak.M:.1f}) ===")
    for a, b, i, va, vb, tags in tagged:
        print(f"  m{a}/m{b} @ {i:3}: cA={va:2} cB={vb:2} "
              f"first=({msgs[a][0]},{msgs[b][0]})  {tags}")
    return rows


def hit_events(cts):
    detail = [(g[ai], g[bi], i)
              for g, span in PURE_REGIONS
              for ai in range(len(g)) for bi in range(ai + 1, len(g))
              for i in span
              if cts[g[ai]][i] != cts[g[bi]][i]]
    return len(detail), detail


def signature():
    rng = random.Random(11)
    Btrue, _, _, _, cts = gak_key_and_corpus(rng)
    print(f"synthetic B(0) = {int(Btrue[0])}")
    report_signature(cts, "synthetic (B known)", b0=int(Btrue[0]))
    report_signature([list(map(int, m)) for m in load_real()], "REAL")


def fingerprint(trials=500):
    n_real, detail = hit_events([list(map(int, m)) for m in load_real()])
    print(f"REAL hit events in pure regions: {n_real} {detail}")
    counts = []
    for seed in range(trials):
        rng = random.Random(10_000 + seed)
        _, _, perms = gak.rand_key(rng)
        cts = [gak.encrypt(perms, p) for p in gak.make_plaintexts(rng)]
        counts.append(hit_events(cts)[0])
    counts = np.array(counts)
    print(f"one-swap GAK ({trials} trials): mean {counts.mean():.2f} "
          f"median {np.median(counts):.0f} max {counts.max()}")
    print(f"P(count <= {n_real}) = {(counts <= n_real).mean():.3f}")


def rand_key_kswap(rng, k, nletters=26):
    """Deck-cipher key with k transpositions per letter: first is (0 r_a) as in
    the minimal family, the remaining k-1 are free random transpositions."""
    B = np.array(rng.sample(range(gak.M), gak.M), dtype=np.int64)
    bad = int(np.where(B == 0)[0][0])
    slots = [x for x in range(1, gak.M) if x != bad]
    rs = rng.sample(slots, nletters)
    perms = []
    for a in range(nletters):
        T = np.arange(gak.M)
        T[0], T[rs[a]] = rs[a], 0
        P = B[T]
        for _ in range(k - 1):
            u, v = rng.sample(range(gak.M), 2)
            P[u], P[v] = P[v].copy(), P[u].copy()
        perms.append(P)
    return perms


def swapcount(trials=300):
    """Observed 0 hit events in the pure regions bounds swaps-per-letter:
    likelihood of a zero count under k = 1..5 transpositions per letter."""
    n_real, _ = hit_events([list(map(int, m)) for m in load_real()])
    print(f"REAL hit events: {n_real}")
    print("k(swaps/letter)  mean events  P(events == 0)")
    for k in range(1, 6):
        counts = []
        for seed in range(trials):
            rng = random.Random(60_000 + 1000 * k + seed)
            perms = rand_key_kswap(rng, k)
            cts = [gak.encrypt(perms, p) for p in gak.make_plaintexts(rng)]
            counts.append(hit_events(cts)[0])
        counts = np.array(counts)
        print(f"{k:15}  {counts.mean():11.2f}  {(counts == 0).mean():.3f}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "signature"
    if cmd == "signature":
        signature()
    elif cmd == "fingerprint":
        fingerprint(int(sys.argv[2]) if len(sys.argv) > 2 else 500)
    elif cmd == "swapcount":
        swapcount(int(sys.argv[2]) if len(sys.argv) > 2 else 300)
    else:
        raise SystemExit(f"unknown command: {cmd}")
