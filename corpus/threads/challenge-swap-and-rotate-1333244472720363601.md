# Challenge: Swap and Rotate

- category: silmä-secrets-storehouse
- channel id: 1333244472720363601
- messages: 10

---

[2025-01-27 01:17] simplesmiler  (edited)
The cipher mechanism is given. The challenge is to find a security flaw in the mechanism and exploit it to recover as much plaintext as you can. Extra credits if you can recover the plain alphabet keyphrase. Extra extra credits if you can provide complete plaintext.

Challenge ciphertext (presented as Z85, words are separated by spaces, plain alphabet is `A..Z0..9` mixed by a keyphrase, cipher alphabet is essentially random):
```
7! 7 ^qcgr Trg cq^ 7rQ!3m 3 VNfNm ZyQfs /7 2S!QVTw P!P1S2T! T^K1k 1 vw-wk Vl^-j vw PVBF lj GjU0
7M 7 ^qcgr TRIM gcq aq!s ! t=k=s ^ZakJ uc IJ b5b2kaI5 Q=ZjP2 P Oidi2 h8Zde Oi aQ CezE6P=
74 7 ^qcgr +m+iX rgc Ac3O 3 VQfQO q=Afs OQJ XO NOq^ATp JN JvO vrgjk j x^-^k ZAr-Y x^ NO WOob!:
n! n ^qcgr TRI! qUH! Tmz7nM sJdcn !z rn OT5Tr Hmb5I2 s90cSm 6+nNp fbOd +Ivo9W *dCG2 09dFHLnC YZ0m dQW OH2BZ pZw
nM n ^qcgr :e nVXMAMgBz eX RAotBd 1TO SoK5KOn9 :1uRn 8u rd1PJS OdwK*k 1iOzR Kr:sPB uR:LUL+rdB uCz w:snr SrQ
n4 n ^qcgr +m+iX VgJ*Eg WNiF JQ!vmC 4XJK /gDgJ v/s4LTp8pG0 ZKT64CDX Ge/X AC G=D FHXIXA6 GL: 0DBJX 8X7
=! = ^qcgr TRI! j9gc:yT rIM g4T n*cCr6ns9 s7 3rpR pm PcI5 K+pR6YPmKR GAhy KmP 0GyonD5K 280E yIA 6nPz8 yo cZ=PyG RG+
=M = ^qcgr :e zUYB=JTx LB*cq^ YJA B.^ t1=Vq7qM pVkc3+ LMPcW r3 GLj4^ vM3/3Gm j=C p^oB3 j4 1ZFojL +L7
=4 = ^qcgr +m+iX x:9jB3Js mXE jogGgJ3EuEL 23GbwXJuw u^ +YW/ WI K^y/f 9W EKJs 9f/ aEsQVQ+J1/ a.W Is9XJ aE u:f9aq RqM
```
Mechanism:
- Plain alphabet of length `n`, in positions `0 .. n-1`.
- Cipher alphabet of length `2n-1` in positions `0 .. 2n-2`.
- To encrypt a plain letter, find its position `i` in plain alphabet, output the cipher letter that is in position `i` in cipher alphabet, then swap letters in positions `0` and `i` in cipher alphabet, and finally rotate the cipher alphabet right by `n` (so that letter in position `0` ends up in position `n`).
  (react: eyeglyph_up×1)

[2025-01-27 01:18] simplesmiler
Hints:
- Hint 0: Encrypt some plaintext and look for patterns.
- Hint 1: ||Did you check gap distribution?||
- Hint 2: ||When specific gap occurs, what can you say about the plain letter that was encrypted?||
- Hint 3: ||Word THE appears 7 times and word NOT appears 6 times.||

[2025-01-27 01:20] simplesmiler  (edited)
Encryption example for reference:
```
PA:    ABCD    | p -> c
---------------+-------
CA[0]: ABCDEFG | B -> B
CA[1]: DEFGBAC | A -> D
CA[2]: GBACDEF | D -> C
CA[3]: GDEFCBA | C -> E
CA[4]: FCBAEDG | A -> F
CA[5]: AEDGFCB | B -> E
```

[2025-01-27 01:20] simplesmiler  (edited)
Cipher implementation for reference:
```py
from collections import deque

def encrypt(pt, pa, initial_ca):
    n = len(pa)
    assert len(initial_ca) == 2 * n - 1, 'Length of cipher alphabet should be 2x - 1 the length of plain alphabet'
    ca = deque(initial_ca)
    ct_builder = []
    for p in pt:
        if p in pa:
            i = pa.index(p)
            c = ca[i]
            ct_builder.append(c)
            ca[0], ca[i] = ca[i], ca[0] # swap
            ca.rotate(n) # rotate right by n
        else:
            ct_builder.append(p)
    ct = ''.join(ct_builder)
    return ct

def decrypt(ct, pa, initial_ca):
    n = len(pa)
    assert len(initial_ca) == 2 * n - 1, 'Length of cipher alphabet should be 2x - 1 the length of plain alphabet'
    ca = deque(initial_ca)
    pt_builder = []
    for c in ct:
        if c in initial_ca:
            i = ca.index(c)
            if i < n:
                p = pa[i]
            else:
                p = '·' # something went wrong
            pt_builder.append(p)
            ca[0], ca[i] = ca[i], ca[0] # swap
            ca.rotate(n) # rotate right by n
        else:
            pt_builder.append(c)
    pt = ''.join(pt_builder)
    return pt

pa = 'ABCD'
ca = 'ABCDEFG'
pt = 'BAD CAB'
ct = encrypt(pt, pa, ca)
rt = decrypt(ct, pa, ca)

print('PT:', pt) # PT: BAD CAB
print('CT:', ct) # CT: BDC EFE
print('RT:', rt) # RT: BAD CAB
```

[2025-01-27 01:20] simplesmiler  (edited)
Like the eyes, this cipher demonstrates lack of doubles (just used cipher letter moves to position `n`, which does not have a corresponding plain letter), aligned resyncs (the state is dominated by rotation, and diverges slowly upon text variation) and isomorphs (relative change to the state depends solely on the local plaintext).

Unlike the eyes, this cipher... Well, that's part of the challenge.

[2025-01-27 01:39] simplesmiler  (ChannelNameChange)
Changed the channel name: Challenge: Swap and Rotate

[2025-01-28 14:30] Randomiser
Fun challenge. The main step is realising ||the fact that a ciphertext letter swaps into slot 0 after it's used essentially negates the randomness of the cipher alphabet. Knowing when a character is in position 0, you still know where it is after the alphabet is rotated since rotation is contant. So the next time the same character appears in the ciphertext, you can subtract how far its rotated from 0 to find which position in the PT alphabet it currently corresponds to. In other words, the same gap distance always corresponds to the same PT character.||

From there, ||I treated the gap distances as a substitution cipher, with CT characters' first appearances as unknowns. This allowed me to recover most plaintext (and therefore the PT alphabet). Next, I worked backwards with the known plaintext and ciphertext to reconstruct the cipher alphabet and find any remaining words.||

[2025-01-28 14:30] Randomiser
Plaintext:
||1A A ROBOT MAY NOT INJURE A HUMAN BEING OR THROUGH INACTION ALLOW A HUMAN BEING TO COME TO HARM
1B A ROBOT MUST NOT HARM A HUMAN BEING OR BY INACTION PERMIT A HUMAN BEING TO BE INJURED
1C A ROBOT SHALL NOT HARM A HUMAN BEING NOR BY FAILING TO ACT ALLOW A HUMAN BEING TO BE HARMED
2A A ROBOT MUST OBEY ORDERS GIVEN IT BY HUMAN BEINGS EXCEPT WHERE SUCH ORDERS WOULD CONFLICT WITH THE FIRST LAW
2B A ROBOT IS OBLIGATED TO FOLLOW THE COMMANDS GIVEN BY PEOPLE UNLESS THOSE ORDERS CONTRADICT THE FIRST LAW
2C A ROBOT SHALL COMPLY WITH ORDERS FROM HUMAN INDIVIDUALS PROVIDED THEY DO NOT VIOLATE THE FIRST LAW
3A A ROBOT MUST PROTECT ITS OWN EXISTENCE AS LONG AS SUCH PROTECTION DOES NOT CONFLICT WITH THE FIRST OR SECOND LAW
3B A ROBOT IS REQUIRED ENSURE ITS OWN SURVIVAL UNLESS DOING SO WOULD VIOLATE THE FIRST OR SECOND LAW
3C A ROBOT SHALL PRESERVE ITS OPERATIONAL INTEGRITY AS LONG AS DOING SO DOES NOT CONTRADICT THE FIRST OR SECOND LAW||

[2025-01-28 15:14] simplesmiler  (edited)
Stellar work! Indeed the main observation is that, with some caveats, ||gaps correspond to plain letters, even for variants with other cipher alphabet sizes and rotation rates. Caveats appear when a cipher letter manages to reach position 0 without being used.||

If the eyes were this kind of cipher, then ||the plain alphabet would have to be implausibly large. It is possible to get more distinct gaps if the permutation is not just 2 letter swap, but involves more letters. But more complicated permutation also diverts the state faster, making resync even less likely. This simple variant only managed a resync `3 VNfNm ZyQfs` / `3 VQfQO q=Afs` comparable to the M7/M9, and did not manage a resync comparable to M1/M2, although this is highly dependent on the plain alphabet arrangement.||

[2025-01-28 15:28] simplesmiler  (edited)
Another observation regarding this cipher is that, ||due to the nature of gaps||, apparent isomorphs stretch to the left far longer that actual plaintext repeats. The same thing could conceivably be true for the eye cipher.
