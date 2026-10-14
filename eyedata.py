# Shared ciphertext loader and bigram-scoring corpus for the attack scripts.
#
# Scoring: sum of n*ln(n) over plaintext bigram counts (entropy minimization,
# invariant to symbol relabeling). Bigrams inside regions duplicated across
# messages are counted once, so duplicated text cannot fake structure.

import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
M = 83

# regions duplicated from an earlier message (verified by ciphertext equality):
# shared prefixes + mid-message islands (E1/W1 at 29-49, E4/E5 at 25-40)
DUP_RANGES = {
    1: [(1, 24), (29, 32), (37, 49)],
    2: [(1, 24)],
    3: [(1, 2)],
    4: [(1, 5)],
    5: [(1, 5)],
    6: [(1, 9)],
    7: [(1, 20)],
    8: [(1, 20), (25, 27), (29, 31), (38, 40)],
}


def load_real():
    with open(os.path.join(HERE, "trigrams.json")) as f:
        d = json.load(f)
    return [np.array(d[str(m)], dtype=np.int64) for m in range(9)]


class Corpus:
    def __init__(self, msgs, dup_ranges):
        self.msgs = msgs
        local = np.concatenate([np.arange(len(s)) for s in msgs])
        msgid = np.concatenate([np.full(len(s), k) for k, s in enumerate(msgs)])
        n = len(local)
        same = msgid[:-1] == msgid[1:]
        dup = np.zeros(n - 1, dtype=bool)
        for i in range(n - 1):
            if same[i]:
                for lo, hi in dup_ranges.get(int(msgid[i]), []):
                    if local[i] >= lo and local[i] + 1 <= hi:
                        dup[i] = True
                        break
        self.bigmask = same & ~dup
        v = np.arange(1, n + 2)
        self.NLN = np.concatenate(([0.0], v * np.log(v)))
