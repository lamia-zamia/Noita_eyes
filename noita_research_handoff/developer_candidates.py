"""Source-derived candidate generator, not a claim about the eyes' cipher.

Requires PyTorch. Works on CPU or CUDA. Slot->card / slot->slot convention
matches Noita_eyes/base_family_scan_gpu.py: deck = deck[:, B].
See HANDOFF.md and search_queue.json for evidence, coverage and stop rules.
"""
from __future__ import annotations
import argparse, json, hashlib
import torch

M = 2147483647
A = 16807
N = 83
INV_A = pow(A, -1, M)
MASK31 = (1 << 31) - 1
FAMILIES = (
    'poro_2020', 'poro_2020_inverse', 'poro_2020_reseed_twice',
    'poro_2020_shared_initial', 'poro_global_draw_remove',
    'poro_round_legacy', 'msvc1', 'msvc2', 'msvc1_inverse', 'msvc2_inverse',
    'msvc1_shared_initial', 'msvc_reject1', 'msvc_reject2',
)

def _pm(s):
    # Schrage reduction used by original source. Positive integer state domain.
    hi = s // 127773
    lo = s - hi * 127773
    t = 16807 * lo - 2836 * hi
    return torch.where(t <= 0, t + M, t)

def _pm_shuffle(seeds, *, warm, rounded=False, halve=True, draw_order=False):
    s = seeds.clone()
    if halve:
        s = torch.where(s >= M, s // 2, s)
    if bool(((s <= 0) | (s > M)).any()):
        raise ValueError('Park-Miller state must be in [1, 2147483647] after seed handling')
    if warm:
        s = _pm(s)
    b = torch.arange(N, device=s.device).expand(s.numel(), N).clone()
    rows = torch.arange(s.numel(), device=s.device)
    for i in range(N-1, -1, -1):
        s = _pm(s)
        u = s.to(torch.float64) * 4.656612875e-10
        j = (i*u + 0.5 if rounded else (i+1)*u).to(torch.long)
        # Valid state M is a fixed point and literal source rounds the result
        # according to its approximate scale. Reject unexpected invalid index.
        j = j.clamp(max=i)  # same safeguard as existing scanner
        vi = b[:, i].clone(); vj = b[rows, j].clone()
        b[:, i] = vj; b[rows, j] = vi
    return b.flip([1]) if draw_order else b

def _lcg_shuffle(seeds, passes, reject=False):
    # Bit 31 is invisible to every rand15 output; canonicalize immediately.
    s = seeds.clone() & MASK31
    b = torch.arange(N, device=s.device).expand(s.numel(), N).clone()
    rows = torch.arange(s.numel(), device=s.device)
    for _ in range(passes):
        for i in range(1, N):
            s = (214013*s + 2531011) & MASK31
            x = (s >> 16) & 32767
            if reject:
                # Explicit speculative unbiased-modulo variant. NOT established
                # as the native VC9 or VC12 STL algorithm; verify with native probe.
                lim = 32768 - 32768 % (i+1)
                bad = x >= lim
                while bool(bad.any()):
                    s = torch.where(bad, (214013*s+2531011) & MASK31, s)
                    x = (s >> 16) & 32767
                    bad = x >= lim
            j = x % (i+1)
            vi = b[:, i].clone(); vj = b[rows, j].clone()
            b[:, i] = vj; b[rows, j] = vi
    return b

def generate(family: str, seeds, device=None):
    """Return (B,S), each int64 [batch,83]; S=None means identity initial deck.

    Family names are frozen. Seeds are raw integer inputs, NOT candidate indices.
    All poro families except rounded legacy accept [1, 2**32-1]; rounded legacy
    accepts [1,M-1]. MSVC accepts [0,2**32-1], with bit 31 folded.
    """
    if family not in FAMILIES: raise ValueError(f'unknown family {family}')
    s = torch.as_tensor(seeds, dtype=torch.long, device=device)
    if s.ndim != 1 or not s.numel(): raise ValueError('nonempty 1-D seeds required')
    if bool(((s < 0) | (s >= (1<<32))).any()): raise ValueError('seed outside uint32 domain')
    if family == 'poro_round_legacy' and bool(((s < 1)|(s >= M)).any()):
        raise ValueError('legacy domain is [1,M)')
    if family.startswith('poro'):
        b = _pm_shuffle(s, warm=family not in ('poro_global_draw_remove','poro_round_legacy'),
                        rounded=family=='poro_round_legacy',
                        halve=family!='poro_round_legacy', draw_order=family=='poro_global_draw_remove')
    else:
        passes = 2 if family in ('msvc2','msvc2_inverse','msvc_reject2') else 1
        b = _lcg_shuffle(s, passes, reject=family.startswith('msvc_reject'))
    if family.endswith('_inverse'):
        b = torch.argsort(b, dim=1)
    elif family.endswith('_reseed_twice'):
        b = torch.gather(b, 1, b)
    return b, b.clone() if family.endswith('_shared_initial') else None

def legacy_equivalent_warm_seed(seed):
    """No-warm raw seed s -> warm raw seed t on ordinary PM states [1,M)."""
    if not 1 <= seed < M: raise ValueError('ordinary PM states only')
    return (seed * INV_A) % M

def score_initial_decks(bases, initial_decks, gc):
    """Drop-in generalization of existing gpu_score_batch for arbitrary S.
    gc is base_family_scan_gpu.GpuCorpus (or same fields on CPU).
    Uses the existing exact deduplicated bigram objective. No pruning.
    No CUDA-specific dependency beyond PyTorch; run planted and null tests first.
    """
    q = bases.shape[0]; dev = bases.device
    ident = torch.arange(N, dtype=torch.long, device=dev)
    rows = torch.arange(q, device=dev)
    inv = torch.empty_like(bases)
    inv.scatter_(1, bases, ident.expand(q, N))
    parts = []
    for msg in gc.msgs:
        deck = ident.expand(q,N).clone() if initial_decks is None else initial_decks.clone()
        pos = torch.empty_like(deck)
        pos.scatter_(1, deck, ident.expand(q,N))
        decoded = torch.empty((q, len(msg)), dtype=torch.long, device=dev)
        for i, c in enumerate(msg):
            r = inv[rows, pos[:, c]]
            decoded[:, i] = r
            deck = torch.gather(deck, 1, bases)
            pos = torch.gather(inv, 1, pos)
            card0 = deck[:,0].clone(); cardr = deck[rows,r].clone()
            deck[:,0]=cardr; deck[rows,r]=card0
            pos[rows,card0]=r; pos[rows,cardr]=0
        parts.append(decoded)
    plain = torch.cat(parts, dim=1)
    codes = (plain[:, :-1]*N+plain[:, 1:])[:, gc.bigmask]
    flat = codes+(rows*(N*N)).unsqueeze(1)
    counts = torch.bincount(flat.reshape(-1), minlength=q*N*N).reshape(q,N*N)
    return gc.NLN[counts].sum(dim=1)

def selftest(fixtures=None, device="cpu"):
    """Test independent C++ fixtures, aliases and general initial-deck decode."""
    from pathlib import Path
    from types import SimpleNamespace
    if fixtures is None: fixtures = Path(__file__).with_name('reference_vectors.json')
    vectors = json.loads(Path(fixtures).read_text())
    for family, data in vectors.items():
        b,s = generate(family, [r['seed'] for r in data], device=device)
        assert b.tolist() == [r['base'] for r in data], family
        if s is not None: assert s.tolist() == [r['initial_deck'] for r in data]
    seeds=[1,2,12,42,83,100000000,1603065600,M-1]
    b,_=generate('poro_2020', [legacy_equivalent_warm_seed(s) for s in seeds], device=device)
    draw,_=generate('poro_global_draw_remove', seeds, device=device)
    assert torch.equal(b.flip([1]),draw)
    for family in ['msvc1','msvc2','msvc_reject1','msvc_reject2']:
        x,_=generate(family,[0,1,42,1234567], device=device); y,_=generate(family,[s+(1<<31) for s in [0,1,42,1234567]], device=device)
        assert torch.equal(x,y)
    a,_=generate('poro_2020',[1073741824,2147483648,2147483649,4294967294,4294967295],device=device)
    assert torch.equal(a[0],a[1]) and torch.equal(a[1],a[2]) and torch.equal(a[3],a[4])
    # Independent forward encryption and scalar scoring for planted key.
    import math, random
    rng=random.Random(9384)
    b,s=generate('poro_2020_shared_initial',[123,456], device=device)
    plain=[rng.choices(range(8),k=40),rng.choices(range(8),k=33)]
    msgs=[]
    for p in plain:
        deck=s[0].tolist(); B=b[0].tolist(); ct=[]
        for r in p:
            deck=[deck[x] for x in B]
            deck[0],deck[r]=deck[r],deck[0]
            ct.append(deck[0])
        msgs.append(torch.tensor(ct, device=device))
    n=sum(map(len,msgs)); mask=torch.ones(n-1,dtype=torch.bool,device=device);mask[len(msgs[0])-1]=False
    gc=SimpleNamespace(msgs=msgs,bigmask=mask,NLN=torch.tensor([k*math.log(k) if k else 0 for k in range(n+1)],dtype=torch.float64,device=device))
    scores=score_initial_decks(b,s,gc)
    from collections import Counter
    counts=Counter((x,y) for p in plain for x,y in zip(p,p[1:]))
    expected=sum(k*math.log(k) for k in counts.values())
    assert abs(float(scores[0])-expected)<1e-8
    # An independent scalar decoder for the other candidate.
    pp=[]
    for msg in msgs:
        deck=s[1].tolist(); B=b[1].tolist(); rs=[]
        for c in msg.tolist():
            deck=[deck[x] for x in B]; r=deck.index(c); rs.append(r)
            deck[0],deck[r]=deck[r],deck[0]
        pp.append(rs)
    counts=Counter((x,y) for p in pp for x,y in zip(p,p[1:]))
    assert abs(float(scores[1])-sum(k*math.log(k) for k in counts.values()))<1e-8
    print(f'PASS: {sum(map(len,vectors.values()))} independent C++ permutation fixtures; PM alias; MSVC high-bit alias; planted/scalar initial-deck scores')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('family',choices=(*FAMILIES,'selftest'))
    p.add_argument('seeds',type=int,nargs='*')
    p.add_argument('--device',default='cpu')
    a=p.parse_args()
    if a.family=='selftest': selftest(device=a.device)
    else:
        b,s=generate(a.family,a.seeds,device=a.device)
        print(json.dumps([{'seed':seed,'base':x,'initial_deck':None if s is None else s[i].tolist()} for i,(seed,x) in enumerate(zip(a.seeds,b.tolist()))]))
