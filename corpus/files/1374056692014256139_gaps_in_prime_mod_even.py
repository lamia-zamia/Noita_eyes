import numpy as np
import sympy as sp
from collections import Counter

n = 84
pa = np.array(list(sp.primerange(2, n)))
pt = np.random.choice(pa, 1000000)
ct = np.cumsum(pt) % n
gap_counter = Counter()
for code in range(n):
    indices = np.where(ct == code)[0]
    gaps = indices[1:] - indices[:-1]
    gap_counter.update([int(gap) for gap in gaps])