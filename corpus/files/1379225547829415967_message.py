import numpy as np
import sympy as sp
from sympy.combinatorics import Permutation, PermutationGroup

n = 26
# units = [-1] # Dihedral
units = [u for u in range(1, n) if sp.gcd(u, n) == 1] # AGL

def agl_perm(a: int, b: int) -> Permutation:
    return Permutation([(a * x + b) % n for x in range(n)]) ** -1

normal_gens = [agl_perm(1, 1)]
hidden_gens = [agl_perm(unit, 0) for unit in units]
group = PermutationGroup(normal_gens + hidden_gens)
hidden_subgroup = group.subgroup(hidden_gens)

# Above generates AGL group, but you can replace it with explicit permutation representation of group and hidden group inside it

coset_reps = group.coset_transversal(hidden_subgroup) # or choose manually
cosets = [hidden_subgroup * coset_rep for coset_rep in coset_reps] # right cosets for left action
coset_lut = {el: idx for idx, coset in enumerate(cosets) for el in coset.as_list()}

# np.random.seed(0)
pt = np.random.randint(1, len(coset_reps), 40).tolist()

# encryption
ct = []
state = group.identity
for p in pt:
    state = coset_reps[p] * state
    c = coset_lut[state]
    ct.append(c)

# decryption
rt = []
state = group.identity
for c in ct:
    p = next((idx for idx, coset_rep in enumerate(coset_reps) if coset_lut[coset_rep * state] == c))
    state = coset_reps[p] * state
    rt.append(p)

print(pt)
print(ct)
print(rt)
