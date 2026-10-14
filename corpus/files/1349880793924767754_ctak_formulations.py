
def encrypt_ctak_one(pt, pa, ca):
    ct_builder = []
    s = 0
    for p in pt:
        i = pa.index(p)
        c = ca[(s + i) % len(ca)] # map p -> c via state
        ct_builder.append(c)
        s = (s + i) % len(ca) # update
    return ''.join(ct_builder)

def encrypt_ctak_two(pt, pa, ca):
    ct_builder = []
    s = 0
    for p in pt:
        i = pa.index(p)
        s = (s + i) % len(ca) # update
        c = ca[s] # output state
        ct_builder.append(c)
    return ''.join(ct_builder)

def encrypt_ctak_oops(pt, pa, ca):
    ct_builder = []
    s = 0
    for p in pt:
        i = pa.index(p)
        s = (s + i) % len(ca) # update
        c = ca[(s + i) % len(ca)] # map p -> c via state
        ct_builder.append(c)
    return ''.join(ct_builder)