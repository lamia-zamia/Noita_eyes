# GAK deck-cipher attack: anneal the base shuffle B (83-perm) only.
#
# Reduction (minimal family P_a = B o (0 r_a)): given B, decoding is
# deterministic — at each step the ciphertext symbol c forces which deck
# position was pulled to the top:
#     p* = position of card c in current deck
#     r  = B^-1[p*]                (the letter's slot; emit as plaintext class)
#     deck <- deck[B o (0 r)]
# True B => r-stream is the plaintext slot sequence (small alphabet, natural
# language). Wrong B => r-stream is ~uniform over 83. Score with eyedata's
# dup-aware bigram entropy (sum n*ln n), invariant to relabeling.
#
#   python gak_attack.py selftest        # reduction sanity + recovery test
#   python gak_attack.py real            # anneal on the real messages

import os, random, sys, time, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from eyedata import Corpus, DUP_RANGES, load_real, M
import gak


def decode(B, msgs, K=None):
    # deck update is a full B-composition per step, but pos only needs updating
    # at the two swapped cards -> O(1) pos maintenance instead of O(M) rebuild.
    Binv = np.empty(M, dtype=np.int64)
    Binv[B] = np.arange(M)
    Bl, Binvl = B.tolist(), Binv.tolist()
    out = []
    for msg in msgs:
        n = len(msg) if K is None else min(K, len(msg))
        deck = list(range(M))
        pos = list(range(M))        # pos[card] = position
        rs = []
        for i in range(n):
            c = int(msg[i])
            r = Binvl[pos[c]]
            rs.append(r)
            newdeck = [deck[b] for b in Bl]
            # T_a = (0 r): undo the swap that B just applied at slots 0 and r
            if r:
                newdeck[0], newdeck[r] = newdeck[r], newdeck[0]
            deck = newdeck
            for p_ in range(M):
                pos[deck[p_]] = p_
        out.append(rs)
    return out


def score_of(B, corpus, K=None, mask=None):
    p = np.concatenate([np.array(x) for x in decode(B, corpus.msgs, K)])
    codes = p[:-1] * M + p[1:]
    counts = np.bincount(codes[mask if mask is not None else corpus.bigmask],
                         minlength=M * M)
    return float(corpus.NLN[counts].sum())


def mask_for(corpus, K):
    # bigram mask over the K-truncated concatenation of messages
    m, oi, ti = [], 0, 0
    total = sum(min(K, len(s)) if K else len(s) for s in corpus.msgs)
    out = np.zeros(total - 1, dtype=bool)
    for s in corpus.msgs:
        n = min(K, len(s)) if K else len(s)
        for j in range(n - 1):
            out[ti + j] = corpus.bigmask[oi + j]
        oi += len(s)
        ti += n
    return out


# tiny-K stages are misleading (true key does NOT dominate below ~K=30 at real
# corpus size), so the ladder starts where the score genuinely favors truth.
STAGES = [30, 45, 60, 80, None]


def anneal(corpus, iters_per_stage, rng, t0=2.0, t1=0.08, B=None, report=False):
    if B is None:
        B = np.array(rng.sample(range(M), M), dtype=np.int64)
    bestB = B.copy()
    best = None
    for K in STAGES:
        mask = mask_for(corpus, K)
        cur = score_of(B, corpus, K, mask)
        sbest = cur
        for it in range(iters_per_stage):
            t = t0 * (t1 / t0) ** (it / iters_per_stage)
            i, j = rng.randrange(M), rng.randrange(M)
            if i == j:
                continue
            B[i], B[j] = B[j], B[i]
            s = score_of(B, corpus, K, mask)
            if s >= cur or rng.random() < np.exp((s - cur) / t):
                cur = s
                if s > sbest:
                    sbest, bestB = s, B.copy()
            else:
                B[i], B[j] = B[j], B[i]
        B = bestB.copy()
        if report:
            print(f"  stage K={K}: best={sbest:8.1f}", flush=True)
        best = sbest
    return best, bestB


def make_corpus(msgs, dup):
    return Corpus([np.asarray(m, dtype=np.int64) for m in msgs], dup)


def selftest():
    rng = random.Random(11)
    B, rs, perms, pts, cts = (lambda t: t)(gak_key_and_corpus(rng))
    corpus = make_corpus(cts, DUP_RANGES)

    dec = decode(B, corpus.msgs)
    truth = [np.array([rs[a] for a in p]) for p in pts]
    ok = all(np.array_equal(d, t) for d, t in zip(dec, truth))
    print(f"reduction sanity (decode(trueB) == plaintext slots): {ok}")

    s_true = score_of(B, corpus)
    rnd = [score_of(np.array(rng.sample(range(M), M), dtype=np.int64), corpus)
           for _ in range(20)]
    print(f"score(trueB) = {s_true:.1f}   random B: mean {np.mean(rnd):.1f} "
          f"max {np.max(rnd):.1f}  -> signal gap {(s_true - np.max(rnd)):.1f}")

    print("progressive recovery anneal (3 restarts x 4k iters/stage):")
    got = 0
    for k in range(3):
        best, bestB = anneal(corpus, 4000, random.Random(100 + k), report=True)
        agree = int((bestB == B).sum())
        print(f"  restart {k}: best={best:.1f} (true={s_true:.1f}) "
              f"B agreement {agree}/83")
        got = max(got, best)
    print(f"verdict: {'RECOVERABLE' if got >= 0.98 * s_true else 'NOT recovered at this effort'}")


def gak_key_and_corpus(rng):
    B, rs, perms = gak.rand_key(rng, nletters=26, fuzz=0.0)
    pts = gak.make_plaintexts(rng)
    cts = [gak.encrypt(perms, p) for p in pts]
    return B, rs, perms, pts, cts


def best_of(corpus, iters, restarts, seed0):
    results = []
    for k in range(restarts):
        t0 = time.time()
        best, bestB = anneal(corpus, iters, random.Random(seed0 + k))
        print(f"  restart {k}: best={best:8.1f}  ({time.time()-t0:.0f}s)", flush=True)
        results.append((best, bestB))
    return max(results, key=lambda r: r[0])


def real(iters=3000, restarts=4):
    msgs = load_real()
    corpus = make_corpus(msgs, DUP_RANGES)

    print("== NULL: annealing shuffled real corpus (overfit ceiling) ==")
    flat = np.concatenate([np.asarray(m) for m in msgs])
    rr = random.Random(2024); flat = flat.copy(); rr.shuffle(list(flat))
    perm = np.array(rr.sample(range(len(flat)), len(flat)))
    sh = flat[perm]
    lens = [len(m) for m in msgs]
    smsgs, k = [], 0
    for L in lens:
        smsgs.append(sh[k:k + L]); k += L
    nullcorpus = make_corpus(smsgs, DUP_RANGES)
    null_best, _ = best_of(nullcorpus, iters, restarts, 777)

    print("== REAL: annealing actual messages ==")
    best, bestB = best_of(corpus, iters, restarts, 111)

    print(f"\nRESULT  real best = {best:.1f}   null ceiling = {null_best:.1f}   "
          f"(true GAK key on synthetic ~1600)")
    with open(os.path.join(HERE, "checkpoints", "gak_real.json"), "w") as f:
        json.dump(dict(score=best, null=null_best, B=bestB.tolist()), f)
    rs = decode(bestB, corpus.msgs)
    ncols = len(set(int(x) for m in rs for x in m))
    print("best r-stream, message 0 (first 40):", rs[0][:40])
    print(f"distinct r values used: {ncols}/83  (low = language-like, ~83 = noise)")
    verdict = ("CRACK-LIKE (investigate)" if best > null_best + 300
               else "no signal above overfit floor -> not cracked (data-starved, "
                    "consistent with community assessment)")
    print("VERDICT:", verdict)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if cmd == "selftest":
        selftest()
    elif cmd == "real":
        real()
