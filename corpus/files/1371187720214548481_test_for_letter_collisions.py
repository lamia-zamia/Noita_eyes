import sympy as sp
import numpy as np
from sympy.matrices.normalforms import hermite_normal_form
from collections import defaultdict

# @NOTE: A reference example from "Isomorphs in Classical Ciphers" by codewarrior0
alphaset = r'''ABCDEFGHIJKLMNOPQRSTUVWXYZ''' # @NOTE: Used for sorting and indexing, order does not matter
ignored_symbols = '·' # @NOTE: Use these in isomorphs to mark letters that you want to be ignored
isomorph_groups = [
    [
        r'''USLLMMBEEFQWECSZTGAOMPGCATEUSEILFVKWJSAXGZS''',
        r'''XVAAWWNRRTLCRSVHJUPZWEUSPJRXVRYATBFCOVPDUHV''',
        r'''JGWWHHXVVQMIVYGELTCPHSTYCLVJGVKWQUNIAGCOTEG''',
    ],
]

# # @NOTE: Eye messages from Noita, using alphaset slightly different from ASCII+32 (~ is used instead of <space> for trigram 0)
# alphaset = r'''~!"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_`abcdefghijklmnopqr'''
# ignored_symbols = '·'
# isomorph_groups = [
#     [
#         r'''··········g+jX$j3g$···''',
#         r'''····c&A9`qdN1D-15d-)Nc''',
#         r'''53~9:V4.5fOLPJ3P-O3QL:''',
#         r'''HQn#0X3OHp&-`=Q`_&Q?-0''',
#         r'''····JE>6~+IhY47YaI72hJ''',
#     ],
#     [
#         r'''W]O,5,QVB9D/XW''',
#         r'''[Ip-\-q6CRHG"[''',
#         r'''@+23K3qJ$^)NQ@''',
#     ],
#     [
#         r''')&\%79MJp9,6l4S^5H)I*Li(Afi&?5···''',
#         r'''oY$X6\2kK\[c_JQAHaom'#:^?n:YeH$7:''',
#         r'''_%E3KbOUBb7i?VFmc+_o&65Sej5%1cE=5''',
#         r'''·····Z)f!ZX_d9o'43`"bi>g0,>aE4···''',
#     ],
#     [
#         r'''G1jqG.n~9aKb`Fq78RY>gk:dVYXRgi.·''',
#         r'''V%QPVWT^he*Y6ZPcU'B@>?3:(BN'>gWB''',
#         r'''·················OMZdeo9FMiOdRBM''',
#     ],
# ]

# @NOTE: Using Hermite normal form instead of row-reduced echelon form lets us correctly handle non-prime alphabet sizes.
# @DOC: Hermite normal form in the ABOVE style
#       - https://github.com/sympy/sympy/pull/23271#issuecomment-1077780104
#       - https://github.com/sympy/sympy/issues/23260#issuecomment-1074461529
def ahnf(matrix):
    return hermite_normal_form(matrix[::-1, ::-1].transpose()).transpose()[::-1, ::-1]

def num_digits(max_value):
    assert max_value >= 0, 'Values smaller than 0 are not supported'
    if max_value == 0: return 1
    else: return int(np.floor(np.log10(max_value))) + 1

letter_digits = num_digits(len(alphaset))
group_digits = num_digits(len(isomorph_groups))
arrow_digits = num_digits(max(len(group) - 1 for group in isomorph_groups))
letter_col_id = lambda letter: 'L' + str(alphaset.index(letter)).rjust(letter_digits, '0')
arrow_col_id = lambda group_idx, arrow_idx: 'A' + str(group_idx).rjust(group_digits, '0') + ':' + str(arrow_idx).rjust(arrow_digits, '0')

for group_idx, group in enumerate(isomorph_groups):
    ok = len(set(len(isomorph) for isomorph in group)) == 1
    if not ok:
        raise ValueError(f"Bad input, isomorph group #{group_idx} has isomorphs of different length. Please align an pad the isomorph with one of the ignored symbols.")
    for iso_idx, iso in enumerate(group):
        for letter_idx, letter in enumerate(iso):
            ok = letter in alphaset or letter in ignored_symbols
            if not ok:
                raise ValueError(f"Letter #{letter_idx} from isomorph #{iso_idx} from group #{group_idx} is not present in alphaset and is not in the list of ignored symbols.")

# @SECTION: Find letter partitions (which letters are connected by isomorphs)
connected = defaultdict(set)
for group in isomorph_groups:
    for letters in zip(*group):
        proper_letters = [letter for letter in letters if letter not in ignored_symbols]
        for letter in proper_letters:
            connected[letter].update(proper_letters)
progress = True
while progress:
    progress = False
    for partition in connected.values():
        for letter in partition:
            if len(partition - connected[letter]) > 0:
                progress = True
                connected[letter].update(partition)
partitions = [''.join(sorted(list(fs), key=lambda letter: alphaset.index(letter))) for fs in set([frozenset(s) for s in connected.values()])]

# @NOTE: Run the algorithm for every partition separately
for partition in partitions:
    num_letters = len(partition)

    print(f"# {partition} (len = {len(partition)})")
    print()

    # @SECTION: Gather variables and equations
    equations = []
    equations.append({letter_col_id(partition[0]): 1}) # @NOTE: Account for rotational symmetry
    for group_idx, group in enumerate(isomorph_groups):
        for iso1_idx in range(len(group) - 1):
            for letter_idx in range(len(group[0])):
                iso2_idx = iso1_idx + 1
                if group[iso1_idx][letter_idx] not in partition: continue
                while iso2_idx < len(group) and group[iso2_idx][letter_idx] in ignored_symbols:
                    iso2_idx += 1
                if not iso2_idx < len(group): continue
                letter1 = group[iso1_idx][letter_idx]
                letter2 = group[iso2_idx][letter_idx]
                equation = defaultdict(lambda: 0)
                equation[letter_col_id(letter1)] -= 1
                equation[letter_col_id(letter2)] += 1
                for arrow_idx in range(iso1_idx, iso2_idx):
                    equation[arrow_col_id(group_idx, arrow_idx)] += 1
                equations.append(dict(equation))
    letter_cols = list(sorted(set(col for equation in equations for col in equation.keys() if col[0] == 'L')))
    arrow_cols = list(sorted(set(col for equation in equations for col in equation.keys() if col[0] == 'A')))
    cols = letter_cols + arrow_cols

    # @SECTION: Build and normalize the matrix
    matrix = sp.zeros(len(equations), len(cols))
    for row_id, equation in enumerate(equations):
        for col, value in equation.items():
            matrix[row_id, cols.index(col)] = value
    normal_matrix = ahnf(matrix)

    assert normal_matrix[:num_letters, :num_letters].det() == 1, 'Expected determinant of letter part of the matrix to be 1, but something went wrong'

    # @SECTION: Extract positions and constraints
    letter_positions = normal_matrix[:num_letters, num_letters:]
    arrow_constraints = normal_matrix[num_letters:, num_letters:]
    print('Letter positions in terms of arrows:')
    print()
    print(' ' + ' | ' + ' | '.join(arrow_cols))
    print('--+-' + '-+-'.join('-' * len(col) for col in arrow_cols))
    for letter_idx, letter in enumerate(partition):
        values = letter_positions[letter_idx, :].tolist()[0]
        print(letter + ' | ' + ' | '.join(str(value).rjust(len(col), ' ') for col, value in zip(arrow_cols, values)))
    print()
    if arrow_constraints.rows > 0:
        print('Constraints on arrows (weighted sums across lines should be 0):')
        print()
        print(' | '.join(arrow_cols))
        print('-+-'.join('-' * len(col) for col in arrow_cols))
        for constraint_idx in range(arrow_constraints.rows):
            values = arrow_constraints[constraint_idx, :].tolist()[0]
            print(' | '.join(str(value).rjust(len(col), ' ') for col, value in zip(arrow_cols, values)))
    else:
        print('No further constraints on arrows')
    print()

    # @SECTION: Assemble the alphabet and test for letter collisions
    alphabet = defaultdict(set)
    for letter_idx, letter in enumerate(partition):
        position_key = tuple(letter_positions[letter_idx, :].tolist()[0])
        alphabet[position_key].add(letter)
    colliding_letter_sets = [letters for letters in alphabet.values() if len(letters) > 1]
    if len(colliding_letter_sets) > 0:
        print('There are direct conflicts, these letter sets are colliding:')
        for letters in colliding_letter_sets:
            print('- ' + ''.join(letters))
    else:
        print('No direct conflicts!')
    print()