# Isomorph / shared-section / superimposition extractor for the eye messages.
# Verifies the community's published isomorph sets (docs/) machine-checkably and
# dumps everything as constraints for the GAK attack.
#
#   python isomorphs.py            # report to stdout, write isomorphs_out.json
#
# Terminology: an isomorph pair is two equal-length windows whose internal
# equality patterns (which offsets hold equal values) are identical and
# non-trivial, but whose values differ (identical values = shared section).

import json, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
MINLEN = 8
MINLINKS = 3
MAXWIN = 45


def load():
    with open(os.path.join(HERE, "trigrams.json")) as f:
        d = json.load(f)
    return [d[str(m)] for m in range(9)]


def pattern_tuple(seq, x, d, cap):
    # offsets e<d within the window where seq[x+e] == seq[x+d]
    v = seq[x + d]
    return tuple(e for e in range(max(0, d - cap), d) if seq[x + e] == v)


def match_len(A, x, B, y, maxlen):
    # length of the longest prefix where the equality patterns agree
    L = 0
    va, vb = {}, {}   # value -> list of offsets
    for d in range(maxlen):
        pa = tuple(va.get(A[x + d], ()))
        pb = tuple(vb.get(B[y + d], ()))
        if pa != pb:
            break
        va.setdefault(A[x + d], []).append(d)
        vb.setdefault(B[y + d], []).append(d)
        L += 1
    return L


def links_of(seq, x, L):
    pos = defaultdict(list)
    for d in range(L):
        pos[seq[x + d]].append(d)
    return [tuple(v) for v in pos.values() if len(v) > 1]


def find_isomorphs(msgs):
    # global position space
    flat, mid, loc = [], [], []
    for m, s in enumerate(msgs):
        flat += s
        mid += [m] * len(s)
        loc += list(range(len(s)))
    n = len(flat)
    found = []
    ml = {}
    for i in range(n):
        for j in range(i + 1, n):
            if mid[i] == mid[j] and j - i < MINLEN:
                continue  # same-message windows must not overlap (checked below too)
            cap = min(MAXWIN, len(msgs[mid[i]]) - loc[i], len(msgs[mid[j]]) - loc[j])
            if mid[i] == mid[j]:
                cap = min(cap, j - i)  # non-overlapping
            if cap < MINLEN:
                continue
            L = match_len(flat, i, flat, j, cap)
            if L >= MINLEN:
                ml[(i, j)] = L
    for (i, j), L in ml.items():
        # maximality: skip if contained in the (i-1, j-1) window
        if ml.get((i - 1, j - 1), 0) >= L + 1:
            continue
        lk = links_of(flat, i, L)
        npairs = sum(len(t) * (len(t) - 1) // 2 for t in lk)
        if npairs < MINLINKS:
            continue
        identical = flat[i:i + L] == flat[j:j + L]
        found.append(dict(
            m1=mid[i], p1=loc[i], m2=mid[j], p2=loc[j], length=L,
            links=sorted(lk), npairs=npairs, identical=identical,
            v1=flat[i:i + L], v2=flat[j:j + L]))
    found.sort(key=lambda r: (-r["npairs"], -r["length"]))
    return found


def shared_sections(msgs, minrun=2):
    out = []
    for a in range(9):
        for b in range(a + 1, 9):
            A, B = msgs[a], msgs[b]
            i, n = 0, min(len(A), len(B))
            while i < n:
                if A[i] == B[i]:
                    j = i
                    while j < n and A[j] == B[j]:
                        j += 1
                    if j - i >= minrun:
                        out.append(dict(m1=a, m2=b, start=i, length=j - i))
                    i = j
                else:
                    i += 1
    return out


def superimpositions(msgs, minrun=5):
    out = []
    for a in range(9):
        for b in range(9):
            if a == b:
                continue
            A, B = msgs[a], msgs[b]
            for shift in range(1, len(A)):   # A[i] vs B[i-shift]
                run = 0
                for i in range(shift, min(len(A), len(B) + shift)):
                    if A[i] == B[i - shift]:
                        run += 1
                        if run >= minrun:
                            pass
                    else:
                        if run >= minrun:
                            out.append(dict(mA=a, mB=b, shift=shift,
                                            endA=i, length=run))
                        run = 0
                if run >= minrun:
                    out.append(dict(mA=a, mB=b, shift=shift,
                                    endA=min(len(A), len(B) + shift), length=run))
    return out


def main():
    msgs = load()
    iso = find_isomorphs(msgs)
    shared = shared_sections(msgs)
    sup = superimpositions(msgs)

    print(f"== isomorph/identical window pairs (len>={MINLEN}, links>={MINLINKS}): {len(iso)}")
    for r in iso[:40]:
        tag = "IDENT" if r["identical"] else "ISO  "
        print(f"{tag} {NAMES[r['m1']]}@{r['p1']:<3} ~ {NAMES[r['m2']]}@{r['p2']:<3} "
              f"len {r['length']:<3} pairs {r['npairs']:<2} links {r['links']}")
        if not r["identical"]:
            print(f"      {r['v1']}")
            print(f"      {r['v2']}")

    print(f"\n== same-position shared runs (len>=2): {len(shared)}")
    for r in shared:
        print(f"  {NAMES[r['m1']]}~{NAMES[r['m2']]} @ {r['start']}..{r['start']+r['length']-1} (len {r['length']})")

    print(f"\n== shifted superimposition runs (len>=5): {len(sup)}")
    for r in sup:
        print(f"  {NAMES[r['mA']]} vs {NAMES[r['mB']]} shift {r['shift']}: "
              f"run len {r['length']} ending at {NAMES[r['mA']]}[{r['endA']-1}]")

    with open(os.path.join(HERE, "isomorphs_out.json"), "w") as f:
        json.dump(dict(isomorphs=iso, shared=shared, superimpositions=sup), f, indent=1)
    print("\nwrote isomorphs_out.json")


if __name__ == "__main__":
    main()
