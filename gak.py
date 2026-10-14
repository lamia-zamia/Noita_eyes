# S83 deck-cipher (GAK) forward model + validation battery.
#
# Model (community formalization, docs/ + Lymm's wiki):
#   deck starts as identity (0..82); each plaintext letter a applies a fixed
#   shuffle P_a; ciphertext = top card after the shuffle.
#   Family: P_a = B o T_a where B is a shared base shuffle and T_a is the
#   transposition (0 r_a) [minimal family], optionally + 1 extra fuzz swap.
#
# Generic form (derived): c_i = B^(i+1)(r_{a_i}) unless the evaluation
# trajectory hits a swap point {0, r_k} of an intervening letter ("hit").
# Cross-depth isomorph pairs then satisfy seg2[k] = B^delta(seg1[k]).
#
#   python gak.py battery      # simulate real-corpus-shaped synthetic, verify
#                              # all fingerprint features + delta property

import json, os, random
import numpy as np

M = 83
HERE = os.path.dirname(os.path.abspath(__file__))
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]

TEXT = ("thewinternightwascoldanddarkwhenthetravellerfinallyreachedthegates"
        "ofthecityhehadwalkedformanydaysthroughsnowandwindandhisbootswereworn"
        "thinbeneathhimtheoldroadstretchedbackintotheforestlikeamemoryofall"
        "thethingshehadleftbehindinsidethewallsthelampswerealreadyburningand"
        "thesmellofbreadandsmokehunginthenarrowstreetsnobodyknewhisnameheren"
        "obodyaskedwherehecamefromhefoundaroomabovethebakeryandpaidforitwith"
        "thelastofhissilverinthemorningthebellswokehimandforalongmomenthedid"
        "notrememberwherehewasthelightthroughtheshutterswasgreyandsoftandthe"
        "soundofcartwheelsonstonerosefromthestreetbelowhedressedslowlyandwen"
        "tdowntothesquarewherethemarketwasalreadyfullofvoicesandcolourthefis"
        "hermenshoutedtheirpricesandthefarmersstackedtheircabbagesinneatgree"
        "npyramidsanoldwomansoldhimanappleandsmiledatwhathesawinhisfacegoodl"
        "uckshesaidyouwillneeditwhereyouaregoingandshewasrightofcourseshewas")


def rand_key(rng, nletters=26, fuzz=0.0):
    B = np.array(rng.sample(range(M), M), dtype=np.int64)
    bad = int(np.where(B == 0)[0][0])           # r may not map to top (no doubles)
    slots = [x for x in range(1, M) if x != bad]
    rs = rng.sample(slots, nletters)
    perms = []
    for a in range(nletters):
        T = np.arange(M)
        T[0], T[rs[a]] = rs[a], 0               # (0 r_a)
        P = B[T]                                 # P_a[x] = B[T_a[x]]
        if rng.random() < fuzz:
            u, v = rng.sample(range(1, M), 2)
            P[u], P[v] = P[v].copy(), P[u].copy()
        perms.append(P)
    return B, np.array(rs), perms


def encrypt(perms, letters):
    deck = np.arange(M)
    out = []
    for a in letters:
        deck = deck[perms[a]]
        out.append(int(deck[0]))
    return out


def make_plaintexts(rng, nletters=26):
    # mimic the real corpus structure: 9 messages, real lengths, unique first
    # letter, nested shared prefixes, sibling islands, planted repeated phrases
    src = [ord(c) - 97 for c in TEXT * 3]
    pos = [0]
    def take(n):
        p = pos[0]
        pos[0] += n
        return src[p:p + n]

    first = rng.sample(range(nletters), 9)
    t12 = take(2)
    a3_24 = take(22)        # {0,1,2} positions 3..24 (1..24 incl t12)
    b3_5 = take(3)          # {3..8} positions 3..5
    c6_9 = take(4)          # {4,6,7,8} positions 6..9
    d10_20 = take(11)       # {6,7,8} positions 10..20

    p = []
    for m in range(9):
        body = [first[m]] + t12
        if m <= 2:
            body += a3_24
        else:
            body += b3_5
            body += c6_9 if m in (4, 6, 7, 8) else take(4)
            if m in (6, 7, 8):
                body += d10_20
        body += take(LENGTHS[m] - len(body))
        p.append(body)
    # sibling islands (same plaintext, same positions)
    p[1][29:33] = p[0][29:33]
    p[1][37:50] = p[0][37:50]
    p[8][25:28] = p[6][25:28]
    p[8][29:32] = p[6][29:32]
    p[8][38:41] = p[6][38:41]
    # repeated phrases at different positions (isomorph generators)
    ph1 = p[0][40:51]
    p[0][68:79] = ph1; p[1][40:51] = ph1; p[1][70:81] = ph1
    p[2][45:56] = ph1; p[2][80:91] = ph1
    ph2 = p[3][18:32]
    p[4][24:38] = ph2; p[5][23:37] = ph2
    ph3 = p[6][51:69]
    p[7][53:71] = ph3; p[8][52:70] = ph3
    return p


def ioc83(msgs):
    allv = np.concatenate([np.array(m) for m in msgs])
    _, cnt = np.unique(allv, return_counts=True)
    n = len(allv)
    return float((cnt * (cnt - 1)).sum() / (n * (n - 1) / M))


def battery(seed=7, fuzz=0.0):
    rng = random.Random(seed)
    B, rs, perms = rand_key(rng, fuzz=fuzz)
    pts = make_plaintexts(rng)
    cts = [encrypt(perms, p) for p in pts]

    doubles = sum(a == b for m in cts for a, b in zip(m, m[1:]))
    used = len(set(v for m in cts for v in m))
    print(f"doubles={doubles} (real: 0)   values used={used}/83 (real: 83)   "
          f"IoC*83={ioc83(cts):.3f} (real: 1.066)")

    # gap-1 self repeats (A.A) etc.
    for g in (2, 3, 4):
        n = sum(m[i] == m[i + g] for m in cts for i in range(len(m) - g))
        print(f"self-repeat at gap {g}: {n}")

    # shared-section structure: does msg0 vs msg1 reproduce
    # diverge/reconverge (real: share 1-24, 29-32, 37-49)?
    eq = ["=" if a == b else "." for a, b in zip(cts[0], cts[1])]
    print("msg0 vs msg1 equality map:", "".join(eq))

    # generic-form accuracy: c_i == B^(i+1)(r_a) ?
    ok = tot = 0
    Bp = np.arange(M)
    hits_by_depth = []
    for i in range(max(LENGTHS)):
        Bp = B[Bp]  # B^(i+1)
        for m in range(9):
            if i < LENGTHS[m]:
                tot += 1
                ok += int(cts[m][i] == Bp[rs[pts[m][i]]])
                if i < 30:
                    hits_by_depth.append(int(cts[m][i] != Bp[rs[pts[m][i]]]))
    print(f"generic form c_i=B^(i+1)(r) holds: {ok}/{tot} = {ok/tot:.1%} "
          f"(first 30 positions: {1-np.mean(hits_by_depth):.1%})")

    # delta property on planted phrase pair: msg6@51 vs msg8@52 (delta=1)
    seg1 = cts[6][51:69]; seg2 = cts[8][52:70]
    good = sum(B[seg1[k]] == seg2[k] for k in range(18))
    print(f"delta=1 isomorph pair obeys seg2=B(seg1): {good}/18")

    # extractor cross-check
    import isomorphs
    iso = isomorphs.find_isomorphs(cts)
    niso = sum(not r["identical"] for r in iso)
    print(f"isomorph extractor finds {niso} non-identical pairs "
          f"(real corpus: 46 window pairs incl. staggered)")
    return B, rs, perms, pts, cts


if __name__ == "__main__":
    import sys
    fuzz = float(sys.argv[sys.argv.index("--fuzz") + 1]) if "--fuzz" in sys.argv else 0.0
    battery(fuzz=fuzz)
