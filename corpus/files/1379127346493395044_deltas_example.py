import itertools
from sympy.combinatorics import Permutation, PermutationGroup

ca = 'YPVHQFXCNKLUEOATZBWMGJRISD'
green = Permutation([ca.index(image) for image in 'OATZBWMGJRISDYPVHQFXCNKLUE']) # ca[i] -> image[i], e.g. Y -> O
blue = Permutation([ca.index(image) for image in 'PVHQFXCNKLUEYDOATZBWMGJRIS'])
group = PermutationGroup([green, blue])
assert group.order() == 26
assert blue * green * blue * green == group.identity

elements = group.elements

def follow_arrow(el: Permutation, src: str) -> str:
    return ca[el(ca.index(src))]

assert follow_arrow(blue, 'Y') == 'P'
assert follow_arrow(blue, 'P') == 'V'
assert follow_arrow(blue ** 2, 'Y') == 'V'
assert follow_arrow(blue * green, 'Y') == 'A'
assert follow_arrow(blue * green * blue, 'Y') == 'O'

def infer_arrow(a: str, b: str) -> Permutation:
    """Arrow from a to b"""
    match = [el for el in elements if follow_arrow(el, a) == b]
    assert len(match) == 1
    return match[0]

assert infer_arrow('Y', 'O') == blue * green * blue
assert infer_arrow('B', 'F') == green * blue

def repr_state(state: Permutation) -> str:
    return ca[state(0)]

def infer_state(letter: str) -> Permutation:
    return infer_arrow(ca[0], letter)

for state in elements:
    assert infer_state(repr_state(state)) == state

def infer_delta(a: str, b: str) -> Permutation:
    """Plain letter represented by b"""
    return infer_state(b) * (infer_state(a) ** -1)

for (a, b), (c, d) in itertools.pairwise(['TQ', 'GE', 'SN', 'UJ', 'EG']):
    assert infer_delta(a, b) == infer_delta(c, d)

cts = [
    'TQED GQ                                                                                XOY MWZNW GEZW IFON UKQZW',
    'GECB DE                                                           PWN BURS OXRS KMT IY VBK IRGQR SNGR APBQ CFYGR',
    'SNHJ ZN                                          LRQ PAZ WPAZ EPD AFJ QSKU YMKU RXV LO TQR LKCBK UJCK PAQB GWOCK',
    'UJZN HJ                      IKB PAZ WPAZ FYGYOK UJF VOT BVOT YVS OXG FILE PWLE JCH UD AFJ ULNZL EGNL VOFZ MBDNL',
    'EGTK QG RLZ XFR SNGR ODRMAEI DCM EZW GEZW HURUTC KIH YTB MYTB UYO TQR HDNL EGNL IFP KA ZHI KNXWN LRXN YTHW JMAXN',
]

state = repr_state(group.identity)
for ct in cts:
    pt_builder = []
    for c in ct:
        if c in ca:
            delta = repr_state(infer_delta(state, c))
            pt_builder.append(delta)
            state = c
        else:
            pt_builder.append(c)
    pt = ''.join(pt_builder)
    print(pt)

# Then solve the substitution, e.g. quipquip
