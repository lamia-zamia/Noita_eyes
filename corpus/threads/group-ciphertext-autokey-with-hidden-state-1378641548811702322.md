# Group Ciphertext-Autokey with Hidden State

- category: silmä-secrets-storehouse
- channel id: 1378641548811702322
- messages: 213

---

[2025-06-01 08:49] Lymm
## Overview

Group ciphertext-autokey ciphers are an extremely general class of ciphers where the internal state of the cipher is a mathematical group, where the state gets updated based on the current plaintext letter, and the ciphertext output is based on the resulting state.

One of the key insights we've made is that non-commutative groups are able to produce the kinds of chaining conflicts that we see in the eyes (and commutative groups are generally chainable using the graph chaining method smiler discovered), and group-based ciphers with a hidden state are able to produce the direct ciphertext conflicts between isomorphs that we see in the eyes.

The recent discovery (really proof) is that the hidden state forms a subgroup of the full state group, where the ciphertext symbols are assigned to cosets of that hidden state group, and the subgroup is not "normal" (which is a badly named technical term in group theory), and this guarantees that isomorphs will form consistently. This gives us a set of cipher mechanisms that are able to reproduce all of the significant properties of the eyes (no doubles, consistent isomorphs, chaining conflicts, direct CT conflict between isomorphs), and these mechanisms are so general that these are equivalent to many different possible implementations of ciphers.

(There are a couple of possible alternatives that could produce the conflict properties like typos, but there would have to be a lot of them)
  (react: eyeglyph_up×12 fire×9)

[2025-06-01 08:49] Lymm
## Precise definition of the method

A group CTAK cipher consists of the following information:
The state group G
The plaintext alphabet P
The ciphertext alphabet C
The plaintext mapping p, a function which assigns an element of the state group to each plaintext letter
p: P -> G
The ciphertext mapping c, a function which assigns a ciphertext letter to each element of the state group
c: G -> C
An initial state (optional, usually just the identity)
Optionally, a hidden state subgroup H contained in G, if there are multiple elements of G which map to the same ciphertext letter. Choosing these based on a subgroup allows for the hidden state to be consistent with the full state group.

The encipherment updates the state cumulatively.
If the current state is `g_i`, and the current PT letter is `a_i`, then the state update to get the next state `g_(i+1)` acting by left multiplication is:
`g_(i+1) = p(a_i) * g_i`
And the CT output is:
`c_i = c( p(a_i) * g_i )`

(Equivalently, you can also act by right multiplication)
Note that `g_0` is the initial state.

For the cipher to be well-behaved, the PT mapping must be injective, and the CT mapping must be surjective, at least. For reversibility the conditions are stronger.

[2025-06-01 08:49] Lymm
Simple explanation of why non-commutative ciphers cause chaining conflicts:

When you're doing classical chaining, each pair of messages has an associated distance, and this distance is just a number, mod alphabet size. This is because the group is cyclic and cyclic groups can be represented with numbers mod n. 

With more general state groups, the distance between a pair of isomorphs is a group element. This element is computed as the cumulative state changes of all of the plaintext letters in between the occurrences of the two isomorphs (you can also do it between messages, and that's equivalent to adding some termination element to the end of the message to reset the state).

When the chaining graph is produced, each arrow is assigned a color, depending on which pair of isomorphs it is going between, and these colors correspond to unknown group elements. All powers of a single element commute with each other, in every group, so when building chains from two isomorphs, there can't be any commutativity issues.

When you build chains from more than 2 isomorphs, there are at least 2 colors of arrows in the chaining graph. If you start at a particular letter and apply both colors (group elements) in a different order, and those two elements don't commute, then you land on a different letter, and that causes the chaining conflict.

[2025-06-01 08:49] Lymm
A simple example of a cipher with a hidden state is one with the state group being the dihedral group (which has rotations and reflections of some regular n-gon). One way to set this up with a hidden state, as a physical realization rather than an abstract group, is to have a ciphertext alphabet disk representing the state, where each plaintext letter rotates the disk by some fixed amount, but with a (non-commutative) twist that some of the plaintext letters (completely arbitrary choice of which ones, you could choose vowels for example) cause the disk to flip over and future rotations to go in reverse until it flips back. The hidden state here is whether the disk is flipped or not.

(Note that Ww don't know what form the hidden state group takes yet for the eyes. This binary option is the simplest case for explaining the concept, but the hidden state could be any group. We'd want to eliminate the simpler ones before moving to the more complex ones, so first we'll look at the dihedral case and see what we're missing for trying to solve it.)

[2025-06-01 08:49] Lymm
Some funny history:

As crazy as it sounds, some of the HS craziness might have inspired me to work more on the group CTAK stuff. People were talking about ideas for ciphers based on the meditation cube (nearly all of which were just substitutions with extra steps lol), and that got me thinking about ciphers based on rotations of cubes and other geometric ciphers, and with my math background I related that to group theory and all the other kinds of non-commutative transformations that could be done. I had created some group-based ciphers prior to the HS events, though; the first one I made was in September 2022 (which was about a year after I noticed the isomorphs and about 4 months before HS), and this was already using a non-commutative group.

It took a lot longer for me to try more variations on group CTAK that led to these recent discoveries in the last year or so. Simplesmiler and Naugam also worked on these ideas a lot in the eye mimic cipher forum thread. We're constantly figuring out more of the technical details, so sorry we haven't made any kind of documentation about it yet.

[2025-06-01 08:50] Lymm
Let's look at a simple example.
G = S3 = D6 = C3 ⋉ C2 = AGL(1, 3)
(I'll use AGL elements because I think it's kind of easy to compose them)
P = {0, 1} binary sequences
C = {0, 1, 2} or {A, B, C}
p(0) = x + 1
p(1) = -x + 2
c(ax + b) = b

Note for this example I'll use right multiplication (not left), so the state update and CT output is like this:
```
g_(i+1) =  g_i * p(a_i)
c_i = c( g_i * p(a_i) )
```

These are the left cosets formed from this CT mapping:
coset 0 = {x, -x} = H
coset 1 = {x + 1, -x + 1} = (x + 1) . H
coset 2 = {x + 2, -x + 2} = (x + 2) . H
These are cosets of the subgroup H = {x, -x} = C2 in AGL(1, 3), which is not a "normal" subgroup.

The subgroup H is called the hidden state group, because only the "b" component of these elements is visible in the CT output, and the ciphertext letters are identified with the left cosets of H in G.

In the case that the hidden state group is a normal subgroup, or equivalently that the ciphertext mapping is a homomorphism, then the cipher actually reduces to something simpler.

For example, if we use C = {0, 1} in the above example and CT mapping:
`c(ax + b) = 1 * (a == 0)`
Then the cosets formed are these:
coset 0 = {x, x + 1, x + 2} = H
coset 1 = {-x, -x + 1, -x + 2} = -x . H
And H is a normal subgroup. This hidden state ends up being completely obscured here and the entire state group reduces to effectively being C2.

[2025-06-01 08:50] Lymm
Normally with a hidden state the problem is that elements which act the same on the visible state can have different effects on the hidden state, but when the state group can be reduced in this way, the hidden state no longer affects the behavior of the cipher and can effectively be discarded. The result is that you end up with just the quotient group G/H as the effective state group. Taking the quotient like this only makes sense if the subgroup is normal.

Another example is if you have a cyclic group state of C52, and a PT and CT size of 26, and the CT mapping is x % 26, then the hidden state of C2 becomes irrelevant and it's as if the cipher is just using a state group of C52 / C2 = C26.

[2025-06-01 08:50] Lymm  (edited)
## Proofs

Given a group ciphertext-autokey cipher with group G, plaintext alphabet P, ciphertext alphabet C, injective plaintext mapping p: P -> G, and surjective ciphertext mapping c: G -> C, (with p . c also injective to ensure reversibility) where the state update happens via left multiplication:
(state `g_i`, next state `g_(i+1)`, plaintext `a_i`, ciphertext `c_i`)
```
g_(i+1) = p(a_i) * g_i
c_i = c( p(a_i) * g_i )
```

Call the hidden state subgroup H (in the case that there is no hidden state, H is the trivial subgroup containing only the identity). This subgroup needs to be chosen in a particular way for it to be viable, in particular it needs to not be a normal subgroup, otherwise the effective state group will reduce to something smaller and you could just consider the cipher to use a simpler group. The ciphertext mapping needs to assign different CT symbol labels to each right coset of the hidden state subgroup. Note that these need to be right cosets for a left multiplication action and left cosets for a right multiplication action. I know this is a little confusing, but it's just how it works out. The PT mapping needs to choose one representative from each of these cosets except for the one containing the identity. Choosing the PT and CT mapping functions in this way will ensure isomorphs, no doubles, and reversibility. Here are the proofs of these properties:

[2025-06-01 08:50] Lymm
### Proof of perfect isomorphism

Suppose the ciphertext mapping c partitions the group into right cosets of a subgroup H in G, so that c(h) = c(k) if and only if h and k are in the same right coset, i.e. Hh = Hk. We say a cipher method has perfect isomorphs if encryption of the same plaintext from every initial state will have all of those ciphertexts as simple substitutions of each other, which means that any repeated letters will repeat in the same pattern. To define this mathematically, for every context g (cumulative state change between two points in the ciphertext) and pair of initial states a and b, c(ga) = c(a) if and only if c(gb) = c(b).
If c(ga) = c(a), then Hga = Ha because c partitions the group into right cosets of H. Right multiplying by a^-1 gives Hg = H. Right multiplying by b gives Hgb = Hb. So gb and b are in the same right coset, and c(gb) = c(b). Starting from c(gb) = c(b) implies c(ga) = c(a) in the same way by symmetry. 
(Proving the same thing for a right multiplication action with the ciphertext mapping partitioning the group into left cosets goes the same way.)

Therefore, when the ciphertext mapping partitions the group into cosets of some subgroup (with the coset direction being the opposite of the group multiplication action used in the cipher), the group ciphertext-autokey cipher produces perfect isomorphs.

[2025-06-01 08:50] Lymm
### Proof that we can avoid doubles

To avoid doubles when using group CTAK with a hidden state, the only requirement is to select PT mappings such that none of them are in the hidden state subgroup. Intuitively, if the mapping element was within the hidden state subgroup, then the effect on the cipher would be to change the hidden state without changing the visible state label, directly causing a double. Here's a proof.
Say the group is G and the hidden state subgroup is H, and the current state is g, while the PT mapping associated with the plaintext letter to be encrypted is p. If you're using a left multiplication action, the next state will be pg, and the CT output will be the label assigned to the right coset containing pg. We want to show that pg and g must be in different right cosets. We will prove this by contradiction, showing that if pg and g are in the same coset, then it violates the conditions for how we selected PT mapping elements.
By definition, each coset is of the form Hk for some k in G. If pg and g are in the same coset, then Hpg = Hg. Right multiplying by g^-1 gives Hp = H, so p would be in the same coset as the identity, which would be a contradiction as we choose PT mapping elements specifically avoiding the coset containing the identity. The proof goes the same way for a right multiplication action using left cosets. So we can always prevent doubles by choosing PT mapping elements avoiding the coset containing the identity, or equivalently that no PT mapping elements are in H.
This also works in the case that there is no hidden state, which really means the hidden state subgroup is the trivial subgroup containing only the identity, and the requirement to prevent doubles just becomes that none of the PT letters can act on the state group by the identity.

[2025-06-01 08:50] Lymm
### Proof of reversibility

Selecting exactly one representative from each coset other than the coset containing the identity will also ensure reversibility. To prove this, the definition of cipher reversibility in this context is that given the current cipher state g and next ciphertext letter b, there must be exactly one plaintext letter a which produces this ciphertext letter from the current state. Using the PT mapping function p and the CT mapping function c, this means c(p(a) g) = b for exactly one plaintext letter a.
By definition of the mapping function c partitioning the group into right cosets of H with different labels for each coset, c(h) = c(k) if and only if g and h are in the same right coset, so Hh = Hk.
To prove by contradiction, suppose c(p(a) g) = b and c(p(a') g) = b for different plaintext letters a and a'. Since these have the same value after applying the c function, p(a) g and p(a') g must be in the same coset, so H p(a) g = H p(a') g. Right multiplying by g^-1 gives  H p(a) = H p(a'), so p(a) and p(a') must also be in the same coset. But we required the PT mapping elements to be selected such that there was only one representative from each coset, and this contradicts that requirement, proving that this selection criterion ensures reversibility.

We can always select PT mapping elements in this way if the plaintext alphabet is smaller than the ciphertext alphabet.

[2025-06-01 08:51] Lymm
# Examples

As examples of this kind of method, I've constructed a set of group-CTAK based ciphers of increasing levels of difficulty using the same cumulative tale that we've used for testing various other ciphers in the past, because the repetitive nature of the text makes it easily show isomorphs. 

Note that in these examples, I am using a right multiplication action, so the state updates are of the form `next state = current state * PT mapping element associated with current plaintext letter`. I'm taking advantage of the fact that it's easy to work with subgroups of AGL(1, n) (functions of the form ax+b mod n, with the group operation being function composition), which can have a multiplicative subgroup mod n for the a values as the hidden state, and the b values directly as the visible state, due to the fact that the the CT mapping function c(ax+b) = b partitions the group into left cosets of the multiplicative subgroup.

Plaintext:
||
```
THIS IS                                                                                THE HOUSE THAT JACK BUILT
THIS IS                                                           THE MALT THAT LAY IN THE HOUSE THAT JACK BUILT
THIS IS                                          THE RAT THAT ATE THE MALT THAT LAY IN THE HOUSE THAT JACK BUILT
THIS IS                      THE CAT THAT KILLED THE RAT THAT ATE THE MALT THAT LAY IN THE HOUSE THAT JACK BUILT
THIS IS THE DOG THAT WORRIED THE CAT THAT KILLED THE RAT THAT ATE THE MALT THAT LAY IN THE HOUSE THAT JACK BUILT
```
||

All of these ciphers use a randomly shuffled ciphertext alphabet order, and plaintext alphabet A-Y generally (skipping over Z just because it's not used in the plaintext and we need the plaintext alphabet smaller than the ciphertext alphabet to easily avoid doubles), with one exception for level 2 that is just a matter of how 26 factors.

(Imagine level 0 is a substitution cipher, I guess.)

[2025-06-01 08:51] Lymm
## LEVEL 1 - Cyclic C26
CT alphabet: ||XNHSMYQKCIWOZEVGDUFARLTPJB||
PT mapping (rotation amounts): ||{'X': 21, 'N': 7, 'H': 18, 'S': 19, 'M': 24, 'Y': 3, 'Q': 20, 'K': 25, 'C': 2, 'I': 5, 'W': 13, 'O': 17, 'E': 22, 'V': 12, 'G': 1, 'D': 10, 'U': 16, 'F': 6, 'A': 15, 'R': 4, 'L': 14, 'T': 8, 'P': 9, 'J': 23, 'B': 11}||
or PT alphabet (rotation amount = index): ||_GCYRIFNTPDBVWLAUOHSQXEJMK||

```
CXYJ ST                                                                                MTF WNUWQ VQLS XGUD NUTWF
XFPD LV                                                           TVW CPOA NACD MAT NC DCM TESTF XFKG ZNSH ESCTM
ZMIH KX                                          CXT XGP YPZR IUE LEI KTWF XFKG SFL XK GKS LZHLU BUQV OXHN ZHKLS
OSCN QB                      KBL PZR HRIU DLIPAS OSB SFX CXGP ZRD JDZ WBEL SLWF QLJ SW FWQ JGYJR HRIU VSYM GYWJQ
VQOM IH WHJ CBX CXGP WNYIVWR HRD FKG PGMZ ODMFVJ QJR JEL SLWF KGO AOK YRCD JDYE NDA JY EYN AWXAG PGMZ IJXB WXYAN
```

[2025-06-01 08:51] Lymm
This is the simplest case, where the group is cyclic. This corresponds to CTAK on a regular cipher disk, and alphabet chaining works with no issues at all. The last two lines here are enough to reconstruct the entire alphabet up to shift+decimation, but you should also be able to construct it if you ignore the last line here.

The last 2 lines give this giant chain directly:
||UZKHPFECSJAVIMBRGWYXLDOQN||
There's only one letter missing (||T||) so you can just place it at the end and the alphabet is recovered, up to shift+decimation. If you want a bit more challenge you can ignore this last line and combine chains from other pairs of isomorphs.

From the 3rd and 4th line here you can make these chains:
||TBHYCOVURPXSQIZGFLJ, KWED, NM||
The 2nd and 3rd lines give chains:
||AFU, CKQ, MSHNXB, DGVEZOWI, PTL||
These can be combined by observing that ||each chain link for 2->3 is at a distance of -9 in the chains from 3->4||:
||TBHYCOVURPXSQIZGFLJ..K.... (from PTL + CKQ)||
||TBHYCOVURPXSQIZGFLJ..KWED. (adding KWED)||
||TBHYCOVURPXSQIZGFLJNMKWED. (adding NM because there's only one gap of 2 letters, or from MSHNXB)||
||TBHYCOVURPXSQIZGFLJNMKWEDA (remaining letter, or from AFU)||
This recovers the full ciphertext alphabet, up to shift+decimation.

From here, knowing the CT alphabet, you can solve this one by computing the deltas of the ciphertext in the alphabet order you obtained (it doesn't matter which of the many equivalent alphabet orders you use).

[2025-06-01 08:51] Lymm
Using the above alphabet obtained from the first 4 lines, the first line has deltas:
(ignoring the initial state for now, so unknown delta for the first character)
CXYJ ST MTF WNUWQ VQLS XGUD NUTWF
||? 6 19 15 19 15 20 6 16 6 23 14 15 16 20 6 5 20 25 5 18 17 21 14 19 22 20||
Then if you convert these deltas into letters (with just A-Z -> 0-25) you get:
||?GTPTPUGQGXOPQUGFUZFSRVOTWU||
And this is a substitution of the actual plaintext, so you can use any substitution solver to solve it at this point (with the full text and not just one line of course).

[2025-06-01 08:51] Lymm
## LEVEL 2 - Commutative but not cyclic - C5 × C5
(This doesn't work for 26 because C13 × C2 = C26, so using 25 for this demo, with plaintext alphabet removing Q as well)
CT alphabet: ||PLQWFGBXDIHVMJAKCSRUEYNOT||
PT mapping (rotation amounts in each C5 component): ||{'A': (4, 3), 'B': (4, 4), 'C': (3, 0), 'D': (4, 2), 'E': (2, 2), 'F': (0, 2), 'G': (2, 0), 'H': (4, 1), 'I': (1, 0), 'J': (0, 1), 'K': (1, 1), 'L': (4, 0), 'M': (3, 1), 'N': (1, 4), 'O': (2, 1), 'P': (0, 4), 'R': (2, 4), 'S': (3, 4), 'T': (1, 3), 'U': (3, 2), 'V': (3, 3), 'W': (2, 3), 'X': (0, 3), 'Y': (1, 2)}||
or PT alphabet table:
||
```
_IGCL
JKOMH
FYEUD
XTWVA
PNRSB
```
||

```
DFIO WS                                                                                ECW TGNVO LNKO TSXJ XTFTQ
GLBE PU                                                           NRP CAIM KVIM XPX MC TKQ OIYHN PYUN OCBM BOWOL
IPGT FR                                          YSF JBA SJBA XHN PYD TSMK OUMK HDH KT QOG LMFRP DFNP LTAK ALBLI
MDJQ XY                      FEX NKO LNKO FIFTBW BQA OCT QOCT SEX HBR IQNP DFNP ERE PI MDK VNAWH RAXH VITP TVCVU
NROM SB AGS AEG JIQG RFJNQAB AGS XPD VXPD AUAICJ CMT DLI MDLI QGS ECW UMXH RAXH GWG HU NRP YXTJE WTSE YUIH IYLYF
```

[2025-06-01 08:52] Lymm
When taking a product of two (or more) cyclic groups which are not relatively prime, the result is a non-cyclic commutative group. Alphabet chaining in one dimension doesn't work here, but 2D alphabet chaining to place letters on a square/rectangular grid of letters does work, and you can use similar higher dimensional chaining for products of more than two cyclic groups (though I won't show examples of those here)

To chain this, again ignoring the last line because it's not needed:
Lines 3 and 4 give chains:
||YBC, SQMNXS, IUFATI, JODRW, GKPHE, LV||
and lines 2 and 3 give chains:
||WBAS, XHRYF, KOLIMK, VUNPD, CTQG||
The chains ||IUFATI and KOLIMK|| both contain I and have the same implied distance by being 5-cycles in a length 25 alphabet. This would be incompatible, except that you can place them on a 2D grid instead:
||
```
IUFAT
M....
K....
O....
L....
```
||
Then you can fill in more from the other chains, knowing that each isomorph pair has a specific direction:
||
```
IUFAT
MNXSQ
KPHEG
ODRWJ
LVYBC
```
||
This completes the ciphertext alphabet, just using ||the isomorphs from 2->3 for the vertical direction and 3->4 for the horizontal direction||. Again, this matches the "true" choice of alphabet order up to shift+decimation, but keep in mind that decimation here can be by any nonzero element.

To recover the PT alphabet mappings for this example, you can take deltas in the same way as the level 1 example, except that the deltas are now 2D vectors mod 5 in each direction. Assigning each distinct delta to some PT letter gives a substitution of the original plaintext.

[2025-06-01 08:52] Lymm
## LEVEL 3 - Non-commutative but no hidden state - D26
CT alphabet: ||OWITGDBRAMSZJCVLFYNHUXPKQE||
PT mapping (as elements in AGL(1, 13)): ||{'O': 1x+5, 'W': 1x+6, 'I': 1x+12, 'T': 1x+3, 'G': 12x+9, 'D': 12x+10, 'B': 1x+11, 'R': 1x+2, 'A': 12x+1, 'M': 12x+12, 'S': 12x+7, 'J': 1x+1, 'C': 12x+3, 'V': 1x+9, 'L': 12x+0, 'F': 12x+6, 'Y': 1x+7, 'N': 12x+2, 'H': 12x+8, 'U': 1x+10, 'X': 1x+4, 'P': 1x+8, 'K': 12x+5, 'Q': 12x+11, 'E': 12x+4}||

```
TQED GQ                                                                                XOY MWZNW GEZW IFON UKQZW
GECB DE                                                           PWN BURS OXRS KMT IY VBK IRGQR SNGR APBQ CFYGR
SNHJ ZN                                          LRQ PAZ WPAZ EPD AFJ QSKU YMKU RXV LO TQR LKCBK UJCK PAQB GWOCK
UJZN HJ                      IKB PAZ WPAZ FYGYOK UJF VOT BVOT YVS OXG FILE PWLE JCH UD AFJ ULNZL EGNL VOFZ MBDNL
EGTK QG RLZ XFR SNGR ODRMAEI DCM EZW GEZW HURUTC KIH YTB MYTB UYO TQR HDNL EGNL IFP KA ZHI KNXWN LRXN YTHW JMAXN
```

[2025-06-01 08:52] Lymm
A geometric interpretation of this cipher is one where you have a cipher disk of 13 symbols which is 2-sided, and the labels are different on the two sides (so you can tell which side it's on based on the label/ciphertext). Each plaintext letter either just rotates the disk or rotates it and then flips it over. This is the first example which can produce chaining conflicts directly, and these conflicts can't be resolved by using a grid of letters like the previous level. These conflicts are caused by the non-commutativity directly. For example, here, rows 2, 3, and 4 are conflicting, while rows 3, 4, and 5 are not. This is because the pairs of elements corresponding to the state change between the rows don't commute with each other.

When you do chaining on this, the lengths of the cycles changes depending on the order of the element of the state group associated with the cumulative change in state between a pair of isomorphs. This group contains order 13 and order 2 elements, making cycles of length 13 and 2. For example, messages 2 and 3 make order 2 cycles when chained, while messages 3 and 4 make length 13 chains. With how repetitive these messages are, you can still successfully chain to find the CT alphabet order as two length 13 chains if you ignore the conflicting isomorphs that don't commute with this order 13 cyclic subgroup. Again, the last pair of lines here is enough to make the whole alphabet (as two 13-cycles), but you can also use the previous messages to get enough of it.

[2025-06-01 08:52] Lymm
Lines 3 and 4 give chains:
||RJGMWBZTAODSI (13-cycle), QFXCN, KLUEYPVH (these two also directly combine into the other 13-cycle)||
So you can combine these two chains by interleaving them, since they have order 13:
||R.J.G.M.W.B.Z.T.A.O.D.S.I. + .Q.F.X.C.N.K.L.U.E.Y.P.V.H -> RQJFGXMCWNBKZLTUAEOYDPSVIH||
With the even letters on the front of the cipher disk and the odd ones on the back, for example.
Relative position of the two sides might be wrong, but we can correct for that.
To find the PT mapping elements from here, since we don't have a hidden state, we can again take deltas, noting that if a pair of letters comes from opposite sides of the disk, we need to treat them differently. If you change the signs when calculating the deltas for pairs in opposite halves of the alphabet, that should help.
Using that approach with the above alphabet, keeping track of the state (+/-1), taking deltas as `(state*(ct_index[i+1] - ct_index[i]))%26`, where the state is initialized as 1 and multiplied by -1 whenever a pair of letters occurs with different parity, i.e. if `(ct_index[i+1] - ct_index[i])%2 == 1`.
Taking deltas keeping track of the state in this way causes the deltas to be a substitution of the plaintext, which solves this level of the puzzle.

In this example, you can use the known structure of the group to take deltas in a special way after figuring out the ciphertext alphabet. When the group gets more complicated this becomes harder to do. It also doesn't really work if there is any hidden state.

[2025-06-01 08:52] Lymm
The following ciphers use a non-commutative group (so still causing the same chaining conflicts as above) with a hidden state. One of the characteristic features of these hidden state ciphers are the ability to have the same ciphertext symbol at the same position within a pair of isomorphs, while the other letters are different. An example in the eyes is the `q` in this isomorph pair in messages East 3 and West 3:
```
[Ip-\-q6CRHG"[
@+23K3qJ$^)NQ@
```
We don't yet know any methods to solve ciphers with hidden states.
Note that hidden states are only possible with non-commutative groups. The reason for this has to do with how the full state group reduces to a quotient group when the hidden state group is a normal subgroup, and commutative groups have only normal subgroups, so when considering groups with a hidden state, the hidden state can be assumed to not be a normal subgroup.

[2025-06-01 08:52] Lymm
## LEVEL 4 - Non-commutative with binary hidden state - D52 = C26 ⋊ C2
CT alphabet: ||MCWVZHSNAKFQYJDPRELBXOIGTU||
PT mapping: ||{'M': 1x+9, 'C': 1x+14, 'W': 25x+3, 'V': 25x+12, 'H': 25x+19, 'S': 1x+10, 'N': 1x+7, 'A': 1x+6, 'K': 25x+18, 'F': 25x+8, 'Q': 1x+2, 'Y': 25x+5, 'J': 25x+1, 'D': 1x+15, 'P': 25x+13, 'R': 1x+23, 'E': 1x+17, 'L': 25x+25, 'B': 1x+16, 'X': 1x+24, 'O': 1x+11, 'I': 25x+21, 'G': 1x+4, 'T': 25x+20, 'U': 1x+22}||

```
XCIY EC                                                                                OWB YCHOZ FVGV ZTFL AZUMX
MBTA VB                                                           ULC LYJN JSMS HUX PA DNR GAZDH USYS HQUE CHFKP
KRQC SR                                          FEA HQH QZTZ FZJ BYO YSNC NMXM UBD KW ACF EWTAU BMSM UHBQ OUZVK
VFHO MF                      ZQW RIR IPKP NYQYVL YBF NJN JSMS YSP ODG DAKV KWIW COR QZ FVY BZMFC OWAW CNOJ GCSHQ
HYNG WY SJZ BZA WKPK SEDQSPM SUA XDX DOCO VTUTNL TEM VGV GZFZ TZO PIJ IWCN CADA KPX US MNT ESFMK PAWA KVPG JKZHU
```

[2025-06-01 08:52] Lymm
A geometric interpretation of this cipher is a 26 cipher disk where the disk is able to flip over, causing rotations to go in the opposite direction until it flips back. The labels on the back of the disk are exactly the same as those on the front, so you can't tell which side it's on by just looking at the current ciphertext. Whether the disk is flipped or not is the hidden state. Each plaintext letter either just rotates the disk or rotates it and then flips it. Trying to guess the hidden state change associated with each plaintext mapping element here multiplies the number of possible options by 2^(PT alphabet size).
A direct conflict can be seen in this particular example with the two `H` in the second to last column, in the last two rows, though it's not the only one.

For the following examples, more hidden states are added, going through the subgroups of AGL(1, 26) (mostly because I have code set up to generate ciphers based on AGL pretty easily right now). Since there are 12 numbers relatively prime to 26 (mod 26), and the multiplicative group of units mod 26 is cyclic C12, all the subgroups are cyclic with 2, 3, 4, 6, and 12 elements. I don't have any geometric interpretation for these, but if you can think of one for e.g. the trinary hidden state, let me know.

[2025-06-01 08:53] Lymm
## LEVEL 5 - Non-commutative with trinary hidden state - C26 ⋊ C3
CT alphabet: ||HJBCGESFXDQZPAUOTLKVYIMNRW||
PT mapping: ||{'H': 9x+19, 'J': 3x+12, 'B': 9x+24, 'C': 3x+2, 'G': 3x+10, 'E': 3x+9, 'S': 3x+23, 'F': 3x+7, 'X': 9x+13, 'D': 9x+17, 'Q': 1x+3, 'P': 1x+14, 'A': 9x+6, 'U': 3x+22, 'O': 1x+16, 'T': 9x+21, 'L': 9x+11, 'K': 1x+8, 'V': 9x+1, 'Y': 9x+15, 'I': 9x+5, 'M': 1x+18, 'N': 3x+4, 'R': 9x+25, 'W': 3x+20}||

```
IQWM ZX                                                                                VPO XMPDQ LMBD VIJI CLQLP
VRCB FS                                                           JTL NWSJ XAVH FAK FZ MOK ZWOPA YWEP MRGR SYAYO
MJSE QD                                          GVY ZCR EQTN OQA XNR GSAX OYHF UYW UK CMW KSMVY JSPV CEZE AJYJM
CXAP LT                      ZHJ VWS LQPN EQEPIY OGE MUD TIJX HIR VXD OLRV HEZK WEQ WC UFQ CLFGE PLNG UTMT RPEPF
UVRN BJ MZP DED TIJX TGIKNHL RCP KYE HOFB MOMFQJ XAM VWS LQPN CQZ KNS XHZK CMRD YMO YG WUO GHUAM FHBA WLVL ZFMFU
```

The trinary hidden state here acts by shuffling the alphabet in a way that multiplies all the indices by 3 or 9, mod 26. Note that 3^3 = 27 = 1 mod 26, so applying this shuffle 3 times returns to the original alphabet order. This is combined with the usual rotations. Trying to guess the PT mapping hidden states would be 3^(PT alphabet size), and so on with the following groups with larger hidden states.

[2025-06-01 08:53] Lymm
## LEVEL 6 - Non-commutative with 4 hidden states - C26 ⋊ C4
CT alphabet: ||TSCFNZGVBYQRHOMAJELDXKUWPI||
PT mapping: ||{'T': 25x+12, 'S': 21x+9, 'C': 25x+19, 'F': 21x+2, 'N': 21x+17, 'G': 1x+22, 'V': 21x+15, 'B': 21x+5, 'Y': 25x+20, 'Q': 21x+6, 'R': 21x+1, 'H': 25x+4, 'O': 21x+7, 'M': 25x+18, 'A': 1x+24, 'J': 25x+3, 'E': 1x+25, 'L': 21x+21, 'D': 5x+8, 'X': 25x+14, 'K': 1x+13, 'U': 1x+11, 'W': 21x+23, 'P': 1x+10, 'I': 25x+16}||

```
HBPA EP                                                                                HJE OXEPI OEDV QHDG RBGVD
VRKN CK                                                           VFC XUSY SKZW PUJ TE YFB MWBEU MBLQ IYLZ NAZQL
QNCK RC                                          QJR JMT MLXB GLD VRH XLOZ ODYE JLP MW ZRG TEGWL TGUN AZUY QIYNU
NQHD FH                      NPF HCQ CUGP ROHEHT MLD LBJ BCHN XCV IDP HCFA FVYW LCG BS ADX JWXSC JXUQ OAUY MRYQU
QMPV ZP QGZ OUL NTPQ OUWLCSY EWL YDR DIAW QBYNYK VFC FOZ ODYE SDM UCW YDLG LMHP FDA OX GCS ZPSXD ZSIR BGIH VQHRI
```

Note that 5^4 = 625 = 1 mod 26, so the hidden state actions here shuffle the alphabet by multiplying the indices by 5 or its powers.

[2025-06-01 08:53] Lymm
## LEVEL 7 - Non-commutative with 6 hidden states - C26 ⋊ C6
CT alphabet: ||IONTWKGXJHYABMCFEDVSLUQZRP||
PT mapping: ||{'I': 3x+24, 'O': 17x+22, 'N': 25x+20, 'T': 25x+12, 'W': 1x+5, 'K': 23x+7, 'G': 3x+2, 'X': 25x+15, 'J': 17x+16, 'H': 3x+23, 'Y': 3x+13, 'A': 3x+25, 'B': 1x+14, 'M': 25x+1, 'C': 3x+6, 'F': 23x+18, 'E': 3x+19, 'D': 3x+21, 'V': 9x+9, 'S': 17x+17, 'L': 25x+8, 'U': 1x+10, 'Q': 25x+4, 'R': 9x+3, 'P': 1x+11}||

```
BFUR VF                                                                                KQA JQBUY QPNR BFMG QILCY
CFDV EF                                                           TIK CZFO FBHM SYZ DF AYT LYGXI YSNE GFHC YQWBI
BFUR VF                                          KQA CKD KNPT BIS TBZ QUSH SNAP XJU MS KJT WJLDB JXGE LSAQ JRINB
NSOV YS                      ZRK MQY QPNR HAMAGP MYF EMD MBAU RLH URS YOHZ HBFA KCO XH MCU WCVDR CKQJ VHFY CNLBR
BHTI GH SNM VWG EPJQ OZQMFYT DCS ULW LANC XOUOEA UWF BUH UROZ CIX ZCT WKXD XRFO SVK MX UVZ QVGHC VSLY GXFW VNIRC
```

17^6 = 1 mod 26. Not sure what to say about this one, though it looks like there ended up being one exact repeat rather than an isomorph for the "THIS IS" part of the message. This is just a coincidental alignment of states, but it might give a bit of additional information that could be useful.

[2025-06-01 08:53] Lymm
## LEVEL 8 - Non-commutative with 12 hidden states - C26 ⋊ C12 = AGL(1, 26)
CT alphabet: ||QEVMTZLJSUFGXWIKHONCYBPARD||
PT mapping: ||{'Q': 3x+9, 'E': 3x+16, 'V': 25x+10, 'M': 21x+7, 'T': 25x+15, 'L': 15x+25, 'J': 3x+8, 'S': 7x+21, 'U': 3x+23, 'F': 11x+18, 'G': 25x+4, 'X': 15x+6, 'W': 11x+3, 'I': 1x+2, 'K': 1x+12, 'H': 7x+20, 'O': 7x+19, 'N': 7x+13, 'C': 17x+11, 'Y': 1x+14, 'B': 3x+17, 'P': 1x+1, 'A': 15x+22, 'R': 11x+24, 'D': 15x+5}||

```
KBJH PJ                                                                                FLY IOQCD RSYB OAHV CFVCH
CKJI FJ                                                           NXY GKTU TVFK RNS IE TQI SGYWC NVIK GOFP WTPWF
WUES TE                                          XLI RFG FYLJ UYF MBA RXCT CDEX GMJ KV CZK JRANQ MDKX RLEO NCONE
NTVJ CV                      BWK RNG NQYW MAQCUR AJG MUH UEJI VEU XSP MAYC YFRA HXI NZ YQN IMPWO XFNA MJRL WYLWR
WCZI YZ STN APQ GZMN KIXHRFZ IVN DMX MKCV QTKRPD TLX QPW PFLA ZFP JEU QTCR CODT WJA MH CKM AQUVS JOMT QLDG VCGVD
```

7^12 = 1 mod 26. Given that this one has a state group larger than the total amount of ciphertext here, it probably isn't solvable with this message. This example is mostly here to show how bad it can get rather than being something I expect people to actually try to solve. We don't know how many hidden states the eyes have, just that it's most likely more than one. Hopefully not too many.

There are groups that would make ciphers that are even more difficult to solve that could be considered above all of these levels but this is a lot already. For example, S26, the group of all permutations of 26 objects, with 26! elements, with 25! hidden states, could be considered level infinity on a 26 alphabet...

[2025-06-01 08:54] Lymm
For some groups, it becomes impossible to even consistently assign hidden state values to elements of the full state group, in the sense that they don't agree with the group operation (more precisely, the labeling of hidden states is not a homomorphism), so even trying to visualize them by highlighting them like this doesn't quite work. The reason for this comes down to the state group not being factorizable as a semidirect product of visible and hidden state subgroups. The simplest such group is A4 = e.g. <(123), (12)(34)> with hidden state subgroup C2 = <(12)(34)>. This group has 12 elements, but it doesn't have any subgroups with 6 elements, so the 6 element visible state can't correspond to any subgroup. Despite this, A4 has a geometric interpretation as rotational symmetries of a tetrahedron, where the visible state corresponds to labels on the edges, while the hidden state corresponds to the orientation of the edges. A cipher based on this would have the plaintext letters cause rotations through particular vertices/faces (order 3) or edges (order 2), but this particular case only has 6 letters in the ciphertext alphabet. There are two elements which can take one given edge to another given edge, with different orientations. Thanks simplesmiler for this visualization.

[2025-06-01 08:54] Lymm
(Visualization of hidden states for levels 4-8)
  📎 hidden_state_visualizations.png (109483 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1378642877394980984/hidden_state_visualizations.png?ex=6a529f7b&is=6a514dfb&hm=5d71ec14785c87ffc2f3ceb1b2143256d6cf4e835aa192593c7fb08a3c5a56aa&

[2025-06-01 08:56] Lymm
(Visualization made by simplesmiler of the tetrahedral cipher, hopefully you don't mind me sharing here)
Also feel free to add more info about these mechanisms
  📎 tetrahedron_hidden_state_visualization.png (341211 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1378643434541289502/tetrahedron_hidden_state_visualization.png?ex=6a52a000&is=6a514e80&hm=2d0a7c9c6bb401a394528cc9406757c7bc9a49cbd6beef477a6c77e7e369d4d9&
  (react: thumbsup×3)

[2025-06-01 13:56] simplesmiler  (edited)
I will say that graphical method of chaining is not novel, it is described in MILCRYP (https://archive.org/details/41752229079148/page/n128/mode/1up, https://archive.org/details/41752229079148/page/n155/mode/1up). But extending it to non-commutative group ciphers seems novel, as well a cipher themselves. Group theory in cryptographic literature seems to be mentioned mostly in relation to asymmetric cryptography. Likely this family of ciphers is underexplored because it is obviously weak due to isomorphs. Similar in spirit, but more complicated in nature ciphers (e.g. Chaocipher, Hutton cipher) have been explored, but they are not isomorphic.

[2025-06-01 13:56] simplesmiler  (edited)
Over the last year I've developed several chaining attacks on group ciphers:
- Group ciphers without hidden state are susceptible to graph chaining. Graph circuits can be translated to equations of arrows, and letters can be expressed as combinations of arrows.
- Group ciphers with hidden state are susceptible to geometric chaining. Arrows are associated with even elements of a triangle group, and letters are labels of points moved by the action of the arrow. Multiple points can be labeled with the same letter. Graph circuits can be translated to equations of points moving under geometric transformations of arrows. I'm yet to successfully execute this attack without knowing something about alphabet structure upfront.
- AGL ciphers are susceptible to affine attack. Arrows can be described as `ax + b mod n`, and graph circuits translate to a system of polynomial equations mod n, which can be solved via brute force. This requires knowing the `n` upfront, or going through every conceivable option.
- If the structure of group and hidden subgroup are known upfront, then we can recover the association of group elements to cipher letters via brute force. If it's not, then GAP software has exhaustive list of transitive actions on up to 31 points, and exhaustive list of groups with order less than 1024, so it can be used to set some bounds.
  (react: fire×3 entity_heart_health×4)

[2025-06-01 13:59] simplesmiler  (edited)
Examples:
- Graph chaining:
  - Level 3: https://discord.com/channels/453998283174576133/1378641548811702322/1379085855163154432
  - Level 4, starts to break down: https://discord.com/channels/453998283174576133/1378641548811702322/1379202896176087093
  - Spherical group: https://discord.com/channels/453998283174576133/1378641548811702322/1384490900415184976
  - TODO: Hyperbolic group
- Geometric chaining:
  - Level 6, euclidean group: https://discord.com/channels/453998283174576133/1378641548811702322/1387037941951365251
  - Level 7, disconnected "euclidean" components: https://discord.com/channels/453998283174576133/1378641548811702322/1401693382882885672
  - Level 8, commutative subgroups: https://discord.com/channels/453998283174576133/1378641548811702322/1402613341989376064
  - TODO: Hyperbolic group
  - TODO: Group with non-spherical Schreier graph
  (react: eyeglyph_up×1)

[2025-06-02 14:14] simplesmiler  (edited)
Here is an example of graph chaining of level 3 (https://discord.com/channels/453998283174576133/1378641548811702322/1378642262019276921, D26 without hidden state).

I will use right multiplication for arrows, so `a * b` means `follow arrow a then follow arrow b`, `a^2` means `follow arrow a twice`, `a^-1` means `follow arrow a in reverse`, and `1` means `stay in place`.

1. Assume that cipher is perfectly isomorphic, has no hidden state, and isomorphs are perfect (no typos or overextensions).
2. Plot the isomorph graph and 2-arrow circuits (image 1).
3. Notice that `green^2 = 1`, thus green arrow has order 2.
4. Notice that `orange * blue^2 = 1`, thus `orange = blue^-2`.
5. Notice that `purple = orange^2`, thus `purple = blue^-4`.
6. Substituting `purple = blue^-4` into blue-purple circuit `QYKF` gives `(blue^-4)^3 * blue^-1 = 1`, simplifying to `blue^-13 = 1`. Thus blue arrow has order 13.
7. Purple and orange are powers of blue, so all three commute with each other, chaining them classically gives two cycles. Connecting then by green reveals overall structure (image 2).

This did not exhaust the technique, so I will do a more involved example later.
  📎 image.png (286412 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379085854365974548/image.png?ex=6a52ea89&is=6a519909&hm=60ed38a8183fa463f547e76b095cb4c1367551af2de45d5dcf5de2ed4b5a7c4f&
  📎 image.png (31276 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379085854756175974/image.png?ex=6a52ea89&is=6a519909&hm=74590b59acb734c6ea05d50583ab2139ab08a2d460bb391a9b8dcdf9476c9a81&
  (react: entity_heart_health×4 Squidward×1)

[2025-06-02 16:59] simplesmiler  (edited)
My current implementation for taking deltas stream is very unintuitive (I was pressing random keys until asserts passed), and requires knowing complete alphabet, but hopefully somebody else can be a better job.
  📎 deltas_example.py (2506 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379127346149195827/deltas_example.py?ex=6a53112e&is=6a51bfae&hm=008efaa9b089a53dc69db6de389f166b3a5699fbc010d2ee7c52395621ab3558&

[2025-06-02 21:59] simplesmiler  (edited)
Here is example of how graph chaining starts to break down on level 4 (https://discord.com/channels/453998283174576133/1378641548811702322/1378642429455892490, D52 with hidden C2).

1. Orange arrow takes H to H, which implies that orange is order 1. Yet it clearly has order 2 for other letters. Let's ignore it for now.
2. We see `blue * green = green * blue` multiple times (e.g. circuit `UCOB`), thus we conclude that they commute.
3. If we consider a red arrow between (0, 0) and (0, 4), we see that it also commutes with green and blue, and also it bridges two disconnected component of blue-green circuits. Red, green and blue arrows are more then enough to chain out the complete cycle classically.

Looking at how orange and purple act on the classical cycle we can conclude what the structure is. A geometric way to model what is happening with H is to label 26 points on the equator of a sphere. Then orange arrow is half-rotation of the sphere around a line that passes through H and L, and purple arrow is half-rotation around a line that passes through midpoints between [H, Z] and [L, E]. Last images visualize the sphere in stereographic projection from different points (excuse some rendering bugs).
  📎 image.png (329166 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379202894972063744/image.png?ex=6a52aeca&is=6a515d4a&hm=debb831304bd156df76021732d4031e8d05fe6d2d60f2a20b54784d58b3bce7c&
  📎 image.png (56451 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379202895240495154/image.png?ex=6a52aeca&is=6a515d4a&hm=a9e7efed907ea235b43a2854772dcbb60822da49fac4eaa66a4a9d5bf55b0912&
  📎 image.png (241614 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379202895546945566/image.png?ex=6a52aeca&is=6a515d4a&hm=8b93eeab3a2f6f1d89e8283ec7d4d2e261a1fb458eca47ccb18697d95b923bad&
  📎 image.png (225386 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379202896008183818/image.png?ex=6a52aeca&is=6a515d4a&hm=e628999700257235c6c16b7bb2a68c3c4ea50b8b1938d9498a5814247784eb20&
  📎 image.png (174998 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379202896331149322/image.png?ex=6a52aeca&is=6a515d4a&hm=f4ce551ef3410bbde1adf67fd097b92b78678221e836034cfcbc216d79f403a2&
  (react: txt_nice×2)

[2025-06-03 13:51] simplesmiler  (edited)
Level 5 (https://discord.com/channels/453998283174576133/1378641548811702322/1378642489073991781, C26⋊C3 with hidden C3).

By chance it happens to have purple commute with green and blue commute with green. This does not necessarily imply that purple and blue commute (there are no circuits between them to say one way or the other). But there is a circuit `purple * green^7 = 1`, so presumably purple is a power of green, and therefore commutes with blue. In fact these three are enough to classically chain the 26-cycle. I don't have a nice geometric interpretation for this case (the one I have is not nice, and I would rather give more understandable examples first).
  📎 image.png (241852 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1379442327726194810/image.png?ex=6a52e507&is=6a519387&hm=6d7289718c57c30e415dd34a6cde8a456c563f317e9ba9c29e961b898138bafe&

[2025-06-03 20:15] Naugam
What open questions are there? Do we already regard the cipher classification as sufficiently complete? And, as a first question, should we be looking at how to automate and generalize attacks on level-3 and level-4 ciphers?

[2025-06-03 20:57] Lymm  (edited)
There are a few things I still want to prove when I get a chance, like ~~how exactly the state group reduces when the hidden state subgroup is normal or if it contains a normal subgroup.~~
Edit: Proof done! It's in a later post in this thread. The state group reduces exactly when |Core(G, H)| > 1.

The definitions are reasonably complete, I think. There are other variations on it, but the idea of having the internal state of the cipher update using group operations should be very general. The actual mechanisms could look very different while still ending up with this same structure though.

The biggest open question is how to approach solving the level 4+ examples here (and potentially other groups that could be considered beyond these levels that I just didn't include in these examples).

There are maybe 4 different problems here (and more I'm not thinking of at the moment):
- Determining the underlying group and hidden subgroup if it's not known
- Figuring out the ciphertext mapping, as labels of cosets of the hidden state subgroup, which could be considered finding the ciphertext alphabet order (except that the idea of it being sequential doesn't make nearly as much sense as if the group was just cyclic)
- Figuring out the plaintext mapping, the main problem being how a given plaintext letter changes the hidden state, essentially giving (hidden state size)^(PT alphabet size) options even if you know/assume how each PT letter updates the visible state
- Figuring out how the hidden state changes over the course of an isomorph, or if it's even possible to determine this without knowing the full PT mapping

Creating automation for graph chaining for the level 3 kinds of ciphers to try to find the group structure and CT alphabet would be helpful, yeah, but I think it's not yet clear how to resolve the issues the hidden state introduces
  (react: thumbsup×1)

[2025-06-04 01:24] Lymm
Copying the conflict rate statistics over from the main chat so it doesn't get lost:

Each pair of isomorphs has an associated group element giving the change in state between them (as the cumulative product of elements from the plaintext between the starts of the two isomorphs). I'm calling these "contexts." In the chaining graph, each distinct context has a different color of arrow. The conflicts happen when you look at 3 isomorphs and the context between 1 and 2 and the context between 2 and 3 don't commute with each other.

Minor detail: Pairs of letters within an isomorph won't always have the same context (they always do for commutative groups), instead in general all the letter pairs in an isomorph pair are conjugates of each other (conjugating g by h in group theory meaning `g^-1 * h * g`), specifically conjugating by the sequence of plaintext from the start of the isomorph to that point.

[2025-06-04 01:24] Lymm
If you want to find statistics on conflicts, first there needs to be enough letters present in the isomorphs to make a short chain that could conflict or not. Having the right repeated symbols among a set of three isomorphs for a conflict to be visible or not is a prerequisite, and after that condition is met, you can calculate the chance of conflicts by looking at all pairs of elements and counting how many pairs don't commute, which measures the probability that a random pair of elements don't commute. This isn't too difficult to calculate for small groups.

For a triplet of isomorphs with n distinct symbols (remove the repeated letters) with a ciphertext alphabet length m, the chance of having the right repeated letters for visibility of a conflict or not, which requires a column to have isomorphs 2 and 3 containing symbols from isomorph 1, is `1 - (1 - (n/m)^2)^n)`. If you have a long enough ciphertext with lots of repeats this approaches 1. Really this just means that there needs to be enough repeated text in the messages that you can see these, like one long phrase repeated three times is usually enough.

[2025-06-04 01:24] Lymm
Once that condition is met, here are the chances that a random triplet of isomorphs causes a chaining conflict for some particular groups:

Any commutative group: 0%

Small groups:
D6 or S3 (smallest possible non-commutative group): 50%
D8: 37.5%
Q8: 37.5%
D10: 60%
D12: 50%
A4 (12 elements): 67%
D14: 64%
D16: 56%
D18: 67%
D20: 60%
AGL(1, 5) (20 elements): 75%
C7 ⋊ C3: 76%
S4 (24 elements): 79%
A5 (60 elements): 92%
S5 (120 elements): 94%

From the example levels:
D26 (the level 3 example): 69%
D52 (the level 4 example): 69%
C26 ⋊ C3 (the level 5 example): 82%
C26 ⋊ C4 (the level 6 example): 87%
C26 ⋊ C6 (the level 7 example): 90%
C26 ⋊ C12 = AGL(1, 26) (the level 8 example): 92%

83-relevant groups (specifically groups that are transitive on 83 objects):
D166 (subgroup of AGL(1, 83) with 2 hidden states): 74%
C83 ⋊ C41 (subgroup of AGL(1, 83) with 41 hidden states): 98.73%
C83 ⋊ C82 = AGL(1, 83) (82 hidden states): 98.78% (after quite a long calculation 😅)
A83 and S83: I'm not gonna actually try to calculate this obviously but it might as well be 100% (but the fact that the eyes have a commutative circuit at all gives me some hope that it's not S83)

[2025-06-04 01:25] Lymm
84-relevant groups...
All non-commutative groups with 84 elements, this would imply no hidden state though:
C7 ⋊ C12: 83%
C4 × (C7 ⋊ C3): 76%
C7 × (C3 ⋊ C4): 50%
C3 × (C7 ⋊ C4): 64%
C21 ⋊ C4: 71%
C2 × (C7 ⋊ C6): 83%
S3  × D14: 82%
C2 × C2 × (C7 ⋊ C3): 76%
C7 × A4: 67%
(C14 × C2) ⋊ C3: 86%
C6 × D14: 64%
C14 × S3: 50%
D84: 71%
One of the better options for 84 with hidden state:
PSL(2, 7) (168 elements): 96.4%
(I don't think we've thought too much about other options for 84 with hidden state)

37.5% seems to be the smallest chance among all non-commutative groups. In general the chances for even-sided polygons are lower than for odd-sided polygons, and it looks like doubling the sides for an odd polygon actually gives the same rate, e.g. a triangle and hexagon rotation and reflection symmetries, D6 and D12, have the same conflict rate, 50%.

[2025-06-04 01:25] Lymm
So I guess commutation conflicts aren't just a once-in-a-while thing, they're pretty much the norm, and with larger groups it just becomes more frequent... Which kind of makes me feel like we should be calling them something other than "conflicts," which makes it sound like something is broken, when it's really just how these groups operate and the "conflict" is the assumption that state changes between isomorphs commute with each other.

[2025-06-09 20:04] Naugam  (Reply)
Does this look relevant?
  📎 problem.pdf (141957 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1381710662455136276/problem.pdf?ex=6a5293d4&is=6a514254&hm=98dccfbb23687489b3f17968bc524c49dda786b0bb4004a6afbecbad934bafc7&

[2025-06-10 01:06] Lymm  (edited)
Seems close, I think the permutation would be a left action if the hidden subgroup cosets are right cosets though, minor detail. Also I think there's some nuance to the colors because the set of all matched letter pairs in an isomorph pair won't necessarily be the exact same permutation action on the cosets, but they will all be conjugates of some base permutation for the isomorph pair. If you're labeling these all with different colors then it's fine, but then you'd have a ton of colors.

The action of a particular group element on the set of vertices (cosets of the hidden state) is different depending on the current hidden state, and you can't really tell what the current hidden state is, so I think that might cause issues...
For example, with S3 as the group, C2 = <(12)> as the hidden subgroup, with CT labels {A, B, C} as right cosets of the subgroup, if you look at the action of the group element (123), in hidden state 0 this induces a permutation (ABC), while in hidden state 1 it induces a permutation (ACB). These are conjugates of each other.

Edit: This is based on looking at how one plaintext letter acts on the state, but for isomorph pairs the action does make a permutation of the cosets, sorry

[2025-06-10 08:00] Lymm
I want to dive a bit deeper into this example because it's the simplest possible case that has a hidden state. It's so simple that it wouldn't really offer any security since you could brute force the tiny number of options easily, but it might be good for building up to more relevant examples. Need to make sure any method works for this scenario first.

## S3, the minimal group CTAK cipher with hidden state

### State group:
`G = S3 = {e, (123), (132), (12), (13), (23)}`
This is the symmetry group of a triangle, with rotations and reflections. The 2 rotations are order 3 and the 3 reflections are order 2. The 1, 2, and 3 here are labels for the points of the triangle, and the elements here are written in cycle notation, so (123) means move 1 to 2, 2 to 3, and 3 to 1 (so it's a rotation by 120 degrees), while (12) means move 1 to 2, 2 to 1, and leave 3 unchanged (so it's a reflection through point 3).

[2025-06-10 08:00] Lymm
### Hidden state subgroup:
`H = {e, (12)} = C2`
This is a subgroup that consists of just the identity and one of the reflections. There are 3 subgroups like this with the same structure, but the symmetry of the group means that it doesn't really matter which one we pick as the hidden state.
This is not a normal subgroup, but S3 can still be factored as a semidirect product of C3 (rotations) and C2 (this reflection group).

S3 = C2 ⋉ C3
I'm going to write it this way because the subgroup H left multiplies here, given that we use right cosets of H for a left action. Confusing names.

This factorization means we can consider elements of S3 as ordered pairs (h, v) where each h in H = {e, (12)} and v in V = {e, (123), (132)} maps to a unique element of S3 with h * v.
The group V = C3 here is the visible state subgroup. What this means is that all actions of the group on the CT symbols (cosets of the hidden state subgroup) will look like order 3 rotations. Which rotation will vary with the hidden state, even for the same plaintext acting by the same group element.

Not every group with a hidden state subgroup can be factorized in this way. A4 is the smallest example with a hidden state subgroup that can't be factored as a semidirect product. Not sure what to do in these cases, trying to assign labels to the current hidden state doesn't even make sense anymore. The cipher still works fine and has all the same desired properties, and it's still reversible if you know the PT mapping, you just can't keep track of the visible and hidden state as separate groups anymore.

[2025-06-10 08:00] Lymm
### Alphabets
Plaintext alphabet {0, 1}
Ciphertext alphabet {A, B, C}
Plaintext can be written in binary sequences to make ASCII or something, while the outputs are in trinary, however you want to present it. Here I'm using A, B, C but you could also use red, green, blue or 0, 1, 2 or whatever other labels you like.

### CT mapping function:
Partition G into right cosets of H.
Note:
(12) * (123) = (23)
(12) * (132) = (13)
c( e ) = c( (12) ) = A
c( (123) ) = c( (23) ) = B
c( (132) ) = c( (13) ) = C
(You can relabel these and it will just be a substitution of the ciphertext alphabet.

[2025-06-10 08:01] Lymm
### PT mapping function:

One of four choices, up to substitutions of the PT alphabet.

#### Trivial case:
```
p(0) = (123)
p(1) = (132)
```
This reduces the state group to just the cyclic C3 subgroup, which is easily chainable, so we don't care too much about this mapping.

#### Periodic case:
```
p(0) = (23)
p(1) = (13)
```
Both PT letters invert rhe hidden state, so this reduces to periodic behavior (with period 2). Whether rotations are positive or negative flip with the parity of the step, but if you look at just the even steps or just the odd steps, you can classically chain this.

#### The other more interesting cases:
```
p(0) = (123) (no action on hidden state)
p(1) = (13) (inversion of hidden state)
```
or
```
p(0) = (23) (inversion of hidden state)
p(1) = (132) (no action on hidden state)
```
These are similar and may be equivalent up to substitutions of the PT and CT. They're interesting because these are the only cases where the hidden state matters and can't be reduced to a smaller state nor expressed as something periodic. At each step of the cipher, the state can freely change to either of the two hidden states, depending on whether the current plaintext binary is 0 or 1.

[2025-06-10 08:01] Lymm
### Graph chaining

For the graph, the permutation action of a group element on {A, B, C} is different depending on the current hidden state.
(123) * (12) = (13), so if a PT letter acts by (123), it sends A to B (making permutation (ABC)) in hidden state 0 but A to C in hidden state 1 (making permutation (ACB))

Given a pair of isomorphs (which might be very prone to false positives with this tiny alphabet size but we'll assume they have the same underlying plaintext here), there is a base context between them, which is the cumulative product of the group elements you get when you apply the PT mapping function to each of the plaintext letters from the start of one isomorph to the start of the other.
To shift this context by one letter, you delete one letter on the left and add the same letter on the right. This multiplies by the inverse on the left and the normal element on the right, which is what conjugation by that element is. So each aligned letter pair for the isomorph pair has its own arrow, with a color defined by being the base element conjugated by the plaintext mapping element.

Notably, conjugation in this group is able to send elements to different cosets. e.g. if the base context is (23), then (12) is a conjugate of this because (123)^-1 * (23) * (123) = (12). What this means is that after this conjugation, the action for a particular letter pair could be (12), which is in the hidden state subgroup, so the action in this case appears to be doing nothing, though it's actually swapping the hidden state.

[2025-06-10 08:07] Lymm
Multiplication table for S3, row * column, each element highlighted with a different color
  📎 Screenshot_20250610-000349.png (193462 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1381892629817458798/Screenshot_20250610-000349.png?ex=6a52948d&is=6a51430d&hm=9c40e6adf96968c48095eb5412eb2f0ac422b40daa9b3817e677b93577242f15&

[2025-06-10 08:10] Lymm
Cosets of the hidden state subgroup, factorized as `h * v` (row * column again). So whenever you see a character A, you know the state was either e or (12) but not which, unless you keep track of the hidden state while decrypting
  📎 Screenshot_20250610-000404.png (43304 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1381893173487468574/Screenshot_20250610-000404.png?ex=6a52950e&is=6a51438e&hm=0723b80a7738c229528d69a490373090da289335bf90e7f7854369c9757be3ad&

[2025-06-10 08:12] Lymm
Multiplication table after the hidden state, two different views of the same structure. The second one shows better how the components can be factored (too bad this doesn't work for every group). With the hidden state, you can see the letter A/B/C (colored red, green, blue here), but not the hidden state number 0/1, and the behavior of the cipher is different depending on the hidden state.
  📎 Screenshot_20250610-000429.png (134576 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1381893866139160586/Screenshot_20250610-000429.png?ex=6a5295b4&is=6a514434&hm=24a3e88ab14a3801807213207b664885b69719c2df44b6af343e429b04e5235f&
  📎 Screenshot_20250610-000502.png (111783 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1381893866361327720/Screenshot_20250610-000502.png?ex=6a5295b4&is=6a514434&hm=fc3fefbf72c33d4c74c3da663bc2a655e3bf05441dd4b5a4f6a9ddd3755273df&

[2025-06-10 08:14] Lymm
Showing the 4 different PT mappings possible here, filtering to only the relevant rows (since only one of those rows will be used to act on the state at each step).
  📎 Screenshot_20250610-000629.png (196152 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1381894307950235689/Screenshot_20250610-000629.png?ex=6a52961d&is=6a51449d&hm=f1fa118b5a66d1781e586caac3946ef6819ecdf9f9d5502dd1cac8f620a3dac9&

[2025-06-10 09:31] Lymm  (edited)
Here's an example ciphertext, just using ascii binary as the plaintext. Hidden states are visualized with red/blue. Observe here that all 6 initial states occur for the letter e (this is by design with this message). Each letter has its own gap pattern and its own sequence of hidden state changes. ~~m happens to have the same gap pattern as e (just likely to happen when the CT alphabet is this small)~~ actually nvm I completely ignored the first 3 bits, and including that they are different, also all letters have A.A at the beginning just from shared ascii components. (Honestly using 8 bits is redundant and I could have used 5 bits or something but I just wanted to show an example)
  📎 s3_cipher_example.png (12221 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1381913776797909032/s3_cipher_example.png?ex=6a52a83f&is=6a5156bf&hm=8a8d9fb95c8518904b8940d26ae586dd22a731fbffb24ed8d61ad6d102f65ed2&
  (react: 🫡×1)

[2025-06-10 09:38] Lymm
Anyway, using just the first 6 `e`s here, you could generate the entire chaining graph (assuming you can magically see the hidden state like this), and get all the information about state transitions for this group. Without the hidden states colored though, I wonder where building that graph runs into issues.

[2025-06-10 10:01] Lymm
Oh, I should specify that the 4 PT mapping options here are specifically the ones that avoid doubles. If you allow doubles then there are more options, 24 total that are reversible.

[2025-06-10 22:22] Lymm  (Reply)
Thinking about this some more, I think the action of a group element on the cosets of the hidden state does not form a permutation of the cosets in general. It would if the hidden state subgroup was normal, but it's not.

In the case that the group G factorizes as a semidirect product of some (necessarily normal) visible state subgroup V and the hidden state subgroup H, then the action of some element of G on the cosets of H does form a permutation of the elements of V, but only when you restrict to one particular element of H being multiplied with all the elements of V (which would mean one coset of V in G, this time a left coset for a left multiplication action).

In the S3 example I gave above, this factorization does work, so the action of a particular group element on the set of visible state values with hidden state 0 or hidden state 1 is a permutation of those visible states, but with different permutations depending on the hidden state value. Luckily dihedral groups factor like this.

In the case where the state group cannot be factorized into a semidirect product of some visible state subgroup and the hidden state subgroup, though, this falls apart, and the action of an element on the cosets of the hidden state subgroup does not form a permutation, even if you restrict to some set of representatives (since you cannot choose a set of representatives in a way that forms cosets of another normal subgroup, basically), except maybe for some particular individual elements.

Despite this, these cases where you can't consistently label the hidden state value still work fine as reversible ciphers, forming perfect isomorphs in the same way.

[2025-06-10 23:17] Lymm
As the simplest example where this factorization fails, we can look at G = A4, the group of even permutations of 4 objects, with a hidden state subgroup of order 2.
G = A4 = {e, (123), (132), (124), (142), (134), (143), (234), (243), (12)(34), (13)(24), (14)(23)}
H = {e, (12)(34)} (a non-normal C2 subgroup of A4)
This group is also equivalent to the group of rotational symmetries of a tetrahedron. Label the points 1, 2, 3, 4, and the 8 order 3 permutations are 120°  or 240° rotations through each vertex (i.e. (123) is a rotation of 120° through vertex 4, (132) has the same axis but rotates 240°), and the 3 order 2 permutations are 180° rotations through pairs of opposite edges. Smiler gave a geometric interpretation of this cipher earlier, with the coset labels being identified with edges of the tetrahedron.

We know that A4 does not factorize as A4 = H ⋉ V for some normal subgroup V, because... Since H has 2 elements and A4 has 12 elements, V would need to have 6 elements. However, A4 has no subgroups with 6 elements! So this is not possible.
(There are no elements of order 6, and if you try to generate a subgroup using an order 3 and an order 2 element, they will always generate all of A4)

Since this factorization fails, attempting to label the hidden state independently of the visible state will always be inconsistent. For each visible state, there are two elements of the group in that coset, but you can't call the first one "hidden state 0" and the second one "hidden state 1", and any attempt to label them like that will have an inconsistency where you can e.g. multiply two elements with hidden state 0 and end up with hidden state 1.
Instead, there are just two different hidden states possible for a given visible state, and you have to use the full multiplication table of the A4 group to understand how they relate to each other.

[2025-06-10 23:18] Lymm
Here is the full multiplication table for A4. 12 colors is a bit crowded, sorry.
  📎 Screenshot_20250610-143122.png (532021 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382121688875012187/Screenshot_20250610-143122.png?ex=6a52c121&is=6a516fa1&hm=b03c3822f753d0da5837705032c41d7fa61a09df98c834bb1f0f004429d72f31&

[2025-06-10 23:18] Lymm
Here's an assignment of hidden state values 0 and 1 to the elements of the cosets. This fails to be consistent because e.g. (123) * (142) = (143) means 0B * 0E = 1C. Despite this, we can still use any arbitrary labeling of the elements to build a multiplication table, since we know the group structure.
  📎 Screenshot_20250610-1431442.png (53061 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382121754658607247/Screenshot_20250610-1431442.png?ex=6a52c130&is=6a516fb0&hm=061d9a99a8ce244055043bd92194432464f7302a14a597f3547659db886ee13d&

[2025-06-10 23:18] Lymm
Here's the full multiplication table relabeled using the cosets. The labels A, B, C, D, E, F are the 6 visible states, with different colors, and the 0/1 prefixes are the arbitrary assignments for indices in the cosets. Even though these don't factor, we can still use these indices for reference in the table. Note that the same visible state can often go to two different visible states depending on which of the two hidden states was used. The pairs of rows here with the exact same action on visible states are the choices for PT mapping elements. You pick one element from each coset, excluding the identity (if you want to avoid doubles). Selecting one element from each coset ensures reversibility.
  📎 Screenshot_20250610-143217.png (226822 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382121858039808112/Screenshot_20250610-143217.png?ex=6a52c149&is=6a516fc9&hm=4674e0960532c0c86c3c99f0cb9359d330a9d9dd7d10e26660a8d7ff82e849e9&

[2025-06-10 23:19] Lymm  (edited)
Here is an example PT mapping selection. Here I chose the index 0 representative from each coset, yet the structure did not reduce to something simpler like it did for the S3 example above when the hidden state 0 representative was chosen for every PT mapping.
In this table, even if you restrict to one set of coset representatives for the initial state, like the index 0 or index 1 ones, a particular row here will not give you a permutation of the visible states. For example, in the first row (PT mapping element 0B), states 0A and 0F both map to the same visible state B, and states 0B and 0E both map to the same visible state C.
However, the last row (PT mapping 0F) has the same effect on both coset representatives, and in this case it really does give a permutation of the cosets, (AF)(BE)(CD). So some elements can still give permutations. I think the reason this one does is because it's a conjugate of the hidden state subgroup generator (12)(34).
This cipher is still reversible no visible states (colors) are repeated in any given column, so from some initial full state (knowing the hidden state) and final visible state, you can uniquely determine which PT letter was used for that transition. You would have to keep track of the full state through the message, not just the visible state, but that's as simple as following this table and keeping track of the 0 and 1 indices.

Edit: Side note, even though the rows don't form permutations, the columns here do, and these correspond to the permutations found in the chaining graph between isomorphs.
  📎 Screenshot_20250610-143235.png (113571 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382121977673810070/Screenshot_20250610-143235.png?ex=6a52c166&is=6a516fe6&hm=db42dbfcc5f493324902d8f0daf8668bc08c39b6d6a22895479bf32ae1e37f42&

[2025-06-11 10:37] Lymm
Chaining graph for S3... I think in this case even if the hidden state wasn't visible, you could figure it out based on the types of cycles made. The pairs of isomorphs with different initial hidden states have order 2 elements, while those with the same initial hidden state have order 3 elements. This tells you the difference in hidden states between isomorphs, but not what the hidden state value is at the beginning of any particular isomorph. However, this might be good enough... I think above I was focusing on the change between adjacent letters in the ciphertext (thinking it's equivalent because the context between isomorphs is also a group element), but I wasn't thinking about what happens when building the chaining graph for different positions within the isomorphs, so really I think I need to look at whether _conjugation_ leads to a permutation here. Though I'm still not sure how to figure out the sequence of hidden state values during an isomorph.
  📎 s3_chaining_graph.png (39383 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382292558004224030/s3_chaining_graph.png?ex=6a52b783&is=6a516603&hm=3ee822463f974ee996af8ab0fdc603b10bf2ec31b2e13b36d93792cf69956081&

[2025-06-11 19:05] Lymm
Hmm... Okay, I think I see it. When the base element of context between two isomorphs is one of the order 3 elements (red and yellow arrows here), the arrows between individual characters in that isomorph will be conjugates of this element. But conjugates of (123) are (123) when the hidden state value is 0 and (132) when the hidden state value is 1. Likewise conjugates of (132) are (132) when the hidden state value is 0 and (123) when the hidden state value is 1. But when the actual arrow should be (132), the hidden state is 1, which reverses the order of the letters, which cancels out and makes it look like the permutation is still (123). That's why you see the same A -> B, B -> C, C -> A arrows between the first two isomorphs here regardless of the current hidden state. The actual change is reversed on the blue ones but so is the alphabet order, and that cancels out.

Maybe this happens in general and I just missed it, because it seems to happen for the ones where the base context has hidden state 1 as well. If it does then maybe a permutation does still form in every case, and the hidden state just exactly cancels with the conjugation..?

I guess that would be good news for finding the group structure from the chaining graph but (still) bad news for trying to recover the hidden state.

Sorry if this is confusing, it's confusing for me too

[2025-06-11 21:01] Lymm  (Reply)
Okay, I think I was overthinking it a little 😅

If you define the outer context to be the base context between a pair of isomorphs (start letter to start letter), and the inner context to be the context from the start of an isomorph to somewhere in the middle, then the links in the chaining graph are given by `c(inner * initial) -> c(inner * outer * initial)` (for a left multiplication action), where outer and initial are fixed for a given isomorph pair, and inner can vary.

Looking at this table again, if you say the initial state is the identity, the rows correspond to the inner context, and the columns correspond to the outer context. So varying the inner context means looking at one column here, and all of the actions are the same regardless of which hidden state is used, which I think is exactly what would be expected. So this does make a permutation of the coset labels, even in the A4 example, I was just looking at the wrong thing (the rows of the table rather than the columns, honestly probably just mixing up the multiplication directions again), and getting too caught up on how the context when shifted to start and end at the same place within the isomorph would be given by conjugation.

[2025-06-11 21:11] Lymm
I guess I need to edit the stuff I wrote above to make sense, I think a lot of it is still relevant, but it's looking at the action of a fixed PT letter as the state varies, which isn't really related to the chaining graph, which doesn't really care about what plaintext is used as long as it's the same in the two isomorphs

[2025-06-11 21:16] Naugam  (Reply)
Attempt to fix
  📎 problem_v2.pdf (135715 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382453399412408331/problem_v2.pdf?ex=6a52a48f&is=6a51530f&hm=2834b3e2cb3c2fdd26ec0740fa35badb6be36d127747a13b2ef4852d45d140f5&

[2025-06-11 21:22] Lymm
Sorry, I've been getting confused, I think when building the chaining graph you can't actually distinguish the conjugates I was talking about, I was thinking in terms of the action of one PT letter rather than the difference in states between two isomorphs... I think the way you had it before was actually fine now
  (react: thumbsup×1)

[2025-06-11 21:44] Lymm
(Note that this is for a left multiplication action)
This is what I mean by the inner and outer context, and the conjugation. The chaining graph (for a particular color) is built from looking at all inner contexts for a fixed outer context, and that makes a permutation of the cosets. The induced permutation is the same regardless of how the hidden state changes in the isomorph. 
Looking at all outer contexts for a fixed inner context (the most important case being action of a single PT letter) is where it fails to make a permutation unless you restrict to a subset of them, and that only works when the group is factorizable into a semidirect product.
  📎 inner_and_outer_context.png (16071 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382460472070111252/inner_and_outer_context.png?ex=6a52ab25&is=6a5159a5&hm=c8f9a54796f89f33cefd24f34c382af16c443653397371ed7f41f27ac31577bb&

[2025-06-12 12:38] Lymm
Graph chaining for S3 and A4 with C2 hidden state... Outer context is labeled above each graph.
Every isomorph pair would form a subgraph of one of these, up to some swapping around of labels.
This is from the identity as the initial state, things do get swapped around a bit if you start in different initial states (looks like as conjugates of these permutations).
Something interesting I noticed though is that with the A4 graphs, the order 2 elements consistently divide the graph into ABC/DEF (bipartite other than the self-loops), even when you start in different initial states. The places the self-loops happen can change for the same outer context with a different initial state though. In any case this means you can identify these two clusters of CT labels as having distinct behavior somehow, which might be useful
  📎 s3_graph_chaining.png (56332 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382685597579350046/s3_graph_chaining.png?ex=6a52d40f&is=6a51828f&hm=58240f34d7ba9952a50536909b1e3e46195c368661cf00a2dd8d8ccd666cc2bc&
  📎 a4_graph_chaining.png (144420 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1382685597801381958/a4_graph_chaining.png?ex=6a52d40f&is=6a51828f&hm=689ee32f3e9f28ee60c7b55dbf40b4b8321d1bfbb01fc5323692e7187a460d50&

[2025-06-12 12:44] Lymm
These coset labels may be different from the ones in the tables above, I just threw the graphs together and picked the labels based on index. 
(I think this isn't too important because the outer contexts which are conjugates of each other will have graphs that look the same up to relabeling... isomorphic graphs 😅 )

[2025-06-12 12:51] Lymm  (edited)
Also in both ~~(all)~~ cases the permutation group formed here is isomorphic to the full state group

Edit: nvm, not all, found counterexamples

[2025-06-13 01:24] Torben  (edited)
okay this might be a very stupid question because all of this is flying well above my head. What is currently preventing us from mapping the eye messages and checking if patterns match any of the 83-relevant groups?

[2025-06-13 01:33] Lymm
I will let @simplesmiler answer that, but I think the main problem is that we don't have enough data from the isomorphs in the eyes to narrow it down

[2025-06-13 01:34] Torben
that's a satisfactory answer for me, thank you!

[2025-06-13 11:33] Torben  (edited)
Do we currently have  a script for group ctak enciphering, or are you guys doing it manually?

[2025-06-13 17:20] Lymm
I have a few I've been using depending on the group, since groups can have different operations. Permutation groups work in general. I keep adding little auxiliary functions for exploration though, stuff like cycle notation, cycle types, generating cosets, drawing graphs... For just enciphering though not a lot is required

[2025-06-13 17:40] Lymm
Here's an example for AGL groups
  📎 agl_ciphers.py (11403 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1383123857388605500/agl_ciphers.py?ex=6a531ab8&is=6a51c938&hm=9642542f93e34e8077529f28e0fe86c242973b13a21381978de31b1a42d6beff&
  (react: heart×1)

[2025-06-13 18:00] Lymm
Currently I'm still trying to understand a bit more about the chaining graph and what information about the group structure can be derived from it, to try to solve the problem Naugam wrote up.

One thing I'm doing for that is generating chaining graphs for all small groups with all possible hidden state subgroup. Something that I'm finding while doing that is that while every group works for group CTAK without a hidden state, not every hidden state is possible with every group because some kind of reduction happens sometimes, but I still haven't figured out the exact conditions for when the hidden state causes a reduction in the state group, only a subset of them, and looking at small groups has helped me find counterexamples to my intuition for when the group reduces.

The fact that not every combination of group and hidden subgroup is possible without reducing to something simpler is kind of good news for us, since it means that there are a lot of groups which can just be completely ignored for hidden state group CTAK. Unfortunately this mostly applies to small groups and the 83-relevant ones are less accessible in general. We at least have AGL(1, 83) subgroups as the most likely place to check.

[2025-06-13 18:13] Lymm
Basically what I've found so far on the conditions for reduction are like...
With group G and hidden subgroup H, the induced permutation group on the ciphertext symbols (which becomes the effective state group) reduces to a subgroup of G when:
- H is a normal subgroup of G (this excludes all commutative groups as options for having hidden state, as well as some non-commutative groups like the quaternion group)
- H isn't normal, but contains a subgroup which is normal in G, or the intersection of H with the center of G contains more than just the identity (this excludes a lot as well but it's harder to describe which ones exactly)
- The action of G on n = |G|/|H| cosets (CT symbols) forms a permutation group which is a subgroup of Sn. If G is not a subgroup of Sn then it's not possible to fit all of G inside this permutation group, so it reduces. (This condition I still haven't figured out the exact details for. It covers cases with very large hidden subgroups where you'd need to have an action on a tiny number of CT symbols, but those are also not interesting cases, usually covered by the above condition. However sometimes it also applies in cases where the above condition doesn't apply, and that still surprises me a bit.)
- There are also some other cases where I don't expect any reduction but it happens anyway and I don't know exactly why, sometimes even with non-conjugate but isomorphic hidden subgroups that are inconsistent in whether they cause reductions or not, when they don't seem to fit any of the other conditions and I would normally think such hidden subgroups would be indistinguishable.

[2025-06-13 19:26] Lymm
Regarding the chaining graph, I did figure out that there are at least some cases where if you know the full state group but not the hidden subgroup, some hidden subgroups can be distinguished based on differences in cycle type counts of induced permutations of CT symbols. There are also cases where these cycle type counts are identical; isomorphic but non-conjugate hidden subgroups usually have identical cycle type counts for example, but for these I'm not sure it really matters for the behavior of the cipher anyway (though I should probably test that more).

In practice I think you would need quite a lot of ciphertext to be able to see all the cycle types though, or at least enough of them to distinguish between all the different options.

[2025-06-13 23:32] Lymm
There are also non-isomorphic groups with identical cycle type counts, so that isn't enough to distinguish all of them, but it helps a little at least.

For different groups G, the cycle type counts can be identical, but for a fixed group G, varying the possible hidden subgroups, so far it does look like as long as the resulting state group doesn't get reduced to something simpler, non-isomorphic hidden subgroups are distinguishable by cycle types, though I'm sure I just haven't found a counterexample yet.

Something I am still wondering though is which subgroups of Sn can actually occur as permutation groups made by the action of the group on cosets of the hidden subgroup (in non-reducing cases). Because it doesn't seem like all of them can occur...

[2025-06-13 23:47] Lymm
Here's an example where the hidden state can be distinguished by the chaining graphs: The state group here in both cases is S4, and the hidden subgroup size is 4. The first image is the chaining graphs for hidden state C4, and the second for hidden state C2 x C2. They end up being distinguishable because the C4 in S4 one has elements that act by swapping 3 pairs of CT letters, while the C2 x C2 in S4 one does not have these.
  📎 C4_in_S4.png (298607 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1383216338322849862/C4_in_S4.png?ex=6a52c819&is=6a517699&hm=527dcf25e3c2eabdf12e53ed2d2905c40ba1171da598097287facf6e80f3ddd0&
  📎 V4_in_S4.png (289916 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1383216338805461033/V4_in_S4.png?ex=6a52c81a&is=6a51769a&hm=05debdeabcf8a58bed9b42e938a52ad1c2b4b216cbe5e3762c85d02df3cfb18a&

[2025-06-15 02:19] Lymm
Okay, @Naugam, I got confused about the direction of the permutation action on the cosets but you had it correct, sorry. The induced permutation action on cosets *is* a right multiplication action on right cosets, when the state group update uses a left multiplication action. I think I understand things better now...

My intuition was that if there was a normal subgroup of G contained in H, the cipher would get reduced to something simpler, and this is true, but my implementation of that idea was incorrect. I was using H ∩ Z(G) to try to get the largest normal subgroup in H, but I actually had this backwards, and this is a subgroup of what I was looking for, which is why it worked in a lot of cases but ended up still failing for some groups (mostly highly composite ones). Turns out there is a concept in group theory called the "core" that is *exactly* what I was looking for, and knowing that now, it's enough to prove the piece I was missing before. 

(I hadn't been taught about the core in classes on group theory I took, just about the center, and when I saw core occasionally in literature I thought they might have just been a different word for the center since they might as well be synonyms in English. They are not. Oops.)

[2025-06-15 02:21] Lymm  (edited)
### Proof: A reduction of the state group G (and also the hidden subgroup H) in terms of its induced permutation action on the set of ciphertext symbols happens exactly when |Core(G, H)| > 1. G reduces to G / Core(G, H) and H reduces to H / Core(G, H).

We'll say the state group update in G happens by left multiplication, but we can flip this convention and everything reverses but still works.
The CT mapping function c partitions G into right cosets of H (the set of right cosets is denoted G\H) for a left multiplication action. 

The chaining graph is built by looking at all inner contexts for a fixed outer context. From the diagram above, which uses a left multiplication action to update the state group, we have:
`c(inner) -> c(inner * outer)`
If we say the fixed outer context is g and the varying inner context is x, then since c partitions G into right cosets of H, this edge in the graph (for a single color corresponding to the outer context g), is a map Hx -> Hxg.
The outer context g gets left multiplied by the inner context x. However, if you think of this as an action of g instead, it's clearly a right multiplication action by g.
So yeah, this does actually work out, as confusing as it is that the direction ended up getting swapped.

Denote the set of right cosets G\H. For any g in G, the set of arrows in the chaining graph of a fixed color define a function which maps cosets to cosets by right multiplication by g:
`s_g: G\H -> G\H`
where `s_g(Hx) = Hxg`

[2025-06-15 02:22] Lymm
Each map for fixed g is a permutation of the cosets, which follows from the invertibility of right multiplication by g, so `s_g` is an element of the group of all permutations of these cosets (ciphertext symbols), Sym(G\H). The maps for all g in G define a function
s: G^op -> Sym(G\H)
where `s(g) = s_g`, so s(g)(Hx) = Hxg for all Hx in G\H.
(I will say the domain is the opposite group G^op because the normal action of elements of g is by left multiplication but here we are right multiplying)

Now, the function s is a group anti-homomorphism, if we have the usual convention of left multiplication of elements of the symmetric group via function composition:
s(gh) = Hx -> Hxgh = (Hx -> Hxh) . (Hx -> Hxg) = s(h) . s(g)
Hx goes to Hxg, then Hxg goes to Hxgh.
What this means is that first we right multiply by g, then we right multiply by h, and this is the same as right multiplication by gh. The group operation being preserved in this mapping from the original group to this permutation group is what it means to be a homomorphism.

The "anti-" part is because the order of multiplication got flipped in the process, but this is actually fine because the action of G has also been flipped (using right multiplication instead of left multiplication). An anti-homomorphism from G^op -> Sym(G\H) is equivalent to a homomorphism from G to Sym(G\H), so the reversed orders from the two cancel out, effectively.

[2025-06-15 02:23] Lymm
This is a technical nuance that doesn't matter much, the point is that by being a homomorphism, this function s preserves the structure of G to some extent. The image of G, Im(s) = s(G), is a subgroup of Sym(G\H), and in particular, the kernel (set of elements of G which induce the identity permutation) of this homomorphism must be a normal subgroup of G.

The core (or center?) of the proof is that we'll show that this kernel is exactly the core. (This sounds almost tautological...)

The requirement is that if g is in ker(s), then s(g)(Hx) = Hxg = Hx for all x in G.

Suppose g is in Core(G, H). This core of H in G is defined as the intersection of all conjugates of H, so the intersection of cHc^-1 for all c in G. So by definition, for every c in G, g is in cHc^-1, so g = chc^-1 for some h in H.

Given g is in Core(G, H), we can rewrite Hxg as Hxchc^-1 for any choice of element c. Let's conveniently pick c = x^-1. Then Hxg = Hxx^-1 hx = Hhx = Hx.
So if g is in Core(G, H), then g is in ker(s).

To prove the other direction, suppose g is in ker(s). Then Hxg = Hx for all x in G. If for all x in G, g = x^-1 h x for some h in H, then Hxx^-1 hx = Hx, so this is satisfied. But this is the exact definition of Core(G, H), so g must be in Core(G, H).

Therefore, g is in ker(s) if and only if g is in Core(G, H). So we can precisely say that ker(s) = Core(G, H).
Let's say Core(G, H) = K to avoid writing it out over and over.

[2025-06-15 02:24] Lymm
By the first isomorphism theorem, which says that the image of a homomorphism is isomorphic to a quotient by its kernel, we have:
Im(s) = G/K
This quotient defines a reduction map r: G -> G/K which maps a group element g to its coset (this time the direction of the coset doesn't matter due to normality) of K, r(g) = gK.
This reduction map also naturally applies to H, since H is a subgroup of G and K is a normal subgroup of H. The image of H under the map r is H/K.

If |K| = 1, then G/K = G, so G embeds directly into Sym(G\H), and we say that the hidden state subgroup does not reduce the full state group. To keep this terminology succinct I'll say the cipher has an irreducible hidden state.
If |K| > 1, then G/K embeds as a subgroup of Sym(G\H), and the cipher simplifies to the reduced state group G/K and reduced hidden state subgroup H/K. If K = H then the hidden state reduces completely and the cipher effectively no longer has a hidden state.

To demonstrate that this reduction actually simplifies the cipher: 
For a pair of elements in the same coset of K, the induced permutations of ciphertext symbols are identical. This follows directly from Im(s) being isomorphic to G/K. In particular, the induced permutation on elements of K is the identity, so no ciphertext symbols are permuted by elements of K.
The same thing happens for the effect on the hidden state for elements of the same coset as K, because K is a normal subgroup of H.
For the PT mapping elements, every plaintext letter maps to a group element in a distinct coset of K, because they already had to map to distinct cosets of H for the cipher to be reversible and K is a subgroup of H.

[2025-06-15 02:25] Lymm
For two ciphers, assuming reversibility, one using state group G with hidden subgroup H containing a nontrivial core K, and another using state group G/K with hidden subgroup H/K, with the same CT labels, the cipher outputs are exactly identical for the same plaintext. The PT mapping elements are mapped into G/K by the same reduction map r above.

Short proof:
For the first cipher, current state q at some step, and next PT mapping element p, the next state is p * q and the CT output is c(p * q).
Apply the reduction map r to get the behavior in the reduced cipher.
Current state is r(q), next PT mapping element is r(p). Next state is r(p) * r(q). Since r is a homomorphism, this is equal to r(p * q). 
Since c is equal on cosets of H, and K is a subgroup of H, c(x) = c(r(x)) for all x in G.
So the ciphertext output from the two ciphers will be exactly identical.

This allows us to focus specifically on the cases where the hidden state is irreducible, because the reducing ones can be expressed using smaller groups. This actually greatly decreased the number of possible distinguishable hidden state subgroups that can exist, and allows us to completely skip over a lot of groups which can't have any irreducible hidden subgroups.
  (react: txt_nice×1)

[2025-06-15 02:25] Lymm
Corollary: If G is a simple group (meaning it has no normal subgroups), then for every proper nontrivial subgroup H of G, the state group does not reduce. This follows directly from the fact that G has no normal subgroups, so the largest subgroup of H normal in G is the trivial subgroup.

[2025-06-15 02:29] Lymm  (edited)
That's a lot, but I'm glad I got that proof out of the way, it really cleared up my understanding of how this works.

Aside from that...

I've been running some analysis on possible hidden states for small groups where the hidden subgroup doesn't reduce the full state group, and it really surprised me just how much the irreducibility requirement reduces the number of options for hidden subgroups among small groups, and you have to get to larger group sizes than I expected before some relatively simple subgroups can appear as hidden states. Here's some info I collected about that.

When does the first instance of a particular hidden state subgroup occur? (group size)
C2 - in S3 (6)
C3 - in A4 (12)
C4 - in AGL(1, 5) = C5:C4 (20)
C2xC2 - in S4 and C2xA4 (24)
S3 - in S3xS3 and (C3xC3):C4 (36)
C6 - in AGL(1, 7) = C7:C6 (42)
D8 - in C2xS4 (48)
C5 - in C5xD10 (50)
C7 - in AGL(1, 8) = (C2xC2xC2):C7 (56)
D10 - in A5 (60)
A4 - in A5 (60)
C2xC2xC2 - in SmallGroup(64, 32) = ((C8:C2):C2):C2 and SmallGroup(64, 138) = ((C2xC2xC2xC2):C2):C2 (64)
C8 - in AGL(1, 9) = (C3xC3):C8 (72)
D12 - in SmallGroup(72, 40) = (S3xS3):C2 (72)
Q8 - in SmallGroup(72, 41) = (C3xC3):Q8 (72)
C3 x C3 - in SmallGroup(81, 7) = (C3xC3xC3):C3 (81)
C4 x C2 - in SmallGroup(96, 3) = ((C4xC2):C4):C3 (96)
C10 - in AGL(1, 11) = C11 : C10 (110)
S4 - in S5 (120)
C5 : C4 - in S5 (120)

Edit: Added a few more results looking up to order 120

[2025-06-16 02:09] Naugam
I've tried putting it all together in latex for future work
  📎 part_solution.pdf (171651 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1383976809942749316/part_solution.pdf?ex=6a52e958&is=6a5197d8&hm=02a2aebaf217017ea247c4f7aea1d9ee010a77827d4bcd57d27e7fffd8d2e38d&

[2025-06-16 05:30] Lymm
The cipher state update really is still a left multiplication action, even though it uses right cosets of the hidden subgroup and the resulting permutation actions from the chaining graph are right multiplication actions. I know it's confusing 😅
-# (I'm sure I make it more confusing sometimes by using a right multiplication action for the state update and left cosets, which is an equivalent way of doing it)

[2025-06-16 05:34] Lymm  (edited)
This is where I proved that you have to use these opposite cosets from the cipher state update action.
https://discord.com/channels/453998283174576133/1378641548811702322/1378641885417046046
The thing to prove for perfect isomorphism is c(ga) = c(a) -> c(gb) = c(b), where the initial state a or b gets updated to ga or gb by a left multiplication action. Right cosets make this work because Hga = Ha -> Hg = H -> Hgb = Hb. It actually doesn't work at all if you use left cosets (or right multiplication and right cosets), the resulting ciphers don't have perfect isomorphism and aren't reversible.

[2025-06-16 05:39] Lymm
But this isn't too important for what you have in this document. Anyway, on trying to find the group from the chaining graph, I think one of the main sticking points is that we don't necessarily have the entire permutation, only a subset of the edges in the graph depending on what letters occurred in the pair of isomorphs you're looking at...
  (react: txt_yes×1 thumbsup×1)

[2025-06-16 05:51] Lymm
About the kernel of the map from G to Sym(G\H)... From the chaining graph, state group elements are *completely indistinguishable* modulo this kernel and have an identical effect on the state when they are in the same coset of the kernel. Elements in the kernel all give the identity permutation of the nodes in the chaining graph. There's no way you could tell they came from different elements of the state group in the first place. There's no way to detect the original group in the chaining graph, only the already-reduced one in the cipher output, so no additional quotient step is needed. 

Taking the quotient is more for building a cipher starting with some particular group and seeing what it would reduce to if you tried to build a cipher with a particular hidden subgroup of that group. It's useful for narrowing down which groups are possible to begin with for a particular CTA size and hidden state size.

[2025-06-16 06:31] Lymm
Some things I know about the groups with irreducible hidden states...

Every dihedral group `D_2n` has a C2 hidden state subgroup possible from a reflection. The ones where n is even (order a multiple of 4) have an additional C2 subgroup not conjugate to the usual one that works as a hidden state, but as far as I can tell the chaining graphs for these two may be isomorphic for all group elements. Maybe not too big of an issue, maybe they also have the same result as ciphers, I still need to check that.

AGL(1, p^n), which has a structure like `(C_p)^n : C_{p^n - 1}` (semidirect product) seems to always have subgroups of `C_{p^n - 1}` available as irreducible hidden states. I still need to prove this, I think, but it's a pattern I've observed... This would allow any cyclic group to work as a hidden subgroup, without having to resort to non-abelian simple groups (which work, but they're mostly excessively large for ciphers)

Despite this, not all semidirect products work...
For example, C3 : C4 (a group of order 12 called a dicyclic group), does not have any irreducible hidden subgroups.

(I'm going to stop saying "irreducible" for length but I'm only going to talk about irreducible hidden subgroups in the following for small groups, pretty much all of them also have a lot of reducible subgroups that are isomorphic but not conjugate)

Other than the dihedral groups...

A4 can have C2 or C3 as hidden subgroups.

(C4 x C2) : C2 has 2 different C2 hidden subgroups.
C8 : C2 (the one that *isn't* the dihedral group...) has one C2 (compared to D16 with two C2s...)
QD16 has a C2
C2 x D8 has 4 C2s
The *other* (C4 x C2) : C2 has 3 C2s
(So lots of order 16 examples, but all of them only have C2 possible as the hidden state and act on 8 CT symbols)

C3 x S3 has a C2 and a C3
(C3 x C3) : C2 has a C2
(Two order 18 groups other than the dihedral one)

AGL(1, 5) = C5 : C4 has a C2 and a C4
(Confusingly there is another C5 : C4 that doesn't have any irreducible hidden states lol)

[2025-06-16 07:19] Lymm  (edited)
Something else that surprised me is that for groups that are a multiple of 83, only the C2, C41, and C82 hidden subgroups that come from AGL work as irreducible hidden subgroups (up until A83 and S83). Maybe I should not be surprised, as these are known to be the only transitive actions on 83 points. So all the analysis of these other groups might be pretty unrelated to the eyes but I still find it interesting.

I guess I never actually proved that the hidden states lead to transitive actions on the permutation group of cosets, but they do, and the reasoning is pretty simple. To be transitive, there needs to be an element of G that takes you from one coset Ha to another coset Hb, for all pairs of cosets. Of course you can just right multiply by a^-1 b to get this.

I think something else I should have paid more attention to is that the point stabilizer of the induced permutation group is isomorphic to H. This is a key piece to actually identifying the hidden state (or at least its size) from the graphs. You already pointed this out in your document. 🙂

Basically the hope is that there are enough isomorphs in the ciphertext to be able to see a set of contexts between those isomorphs which span enough of the group to see actions on a particular vertex from multiple elements *conjugate to an element* of H (different elements which fix the state for one letter but not all letters), which might give a lower bound on the hidden state size (assuming no typos and all identified isomorphs are really from repeated plaintext).

I wonder if maybe it's possible to use information about elements from the same coset of H, too, instead of just elements from H. These would be elements which map a particular CT letter in the same way for different isomorphs that map other letters in different ways, if that makes sense.

Edit: Need to look at conjugates of elements of H, not just H itself...

[2025-06-17 01:50] Naugam
Is our graph similar to this? https://en.wikipedia.org/wiki/Schreier_coset_graph
  [embed] Schreier coset graph
  In the area of mathematics called combinatorial group theory, the Schreier coset graph is a graph associated with a group G, a generating set of G, and a subgroup of G. The Schreier graph encodes the abstract structure of the group modulo an equivalence relation formed by the cosets of the subgroup.
  The graph is named after Otto Schreier, who us...
  (react: fire×1)

[2025-06-17 02:35] Naugam
Todd–Coxeter algorithm seems useful

[2025-06-17 03:09] Lymm
Seems to be exactly this, yes

[2025-06-17 12:12] simplesmiler  (edited)
So far graph chaining I showed was only marginally useful, specifically for finding commuting arrows. But there is one more graph chaining trick to show off.

Here is CT from a group CTAK without hidden state.
```
kSrE VA                                                                                K77 HMqGG hFjI ymen QbJ7m
7HEr ub                                                           1kk obxW xuIj LtN pK AWW QBgRR sPOp Txzw H14Wx
WQti X1                                          b99 avU v0iH Fgg Fii fgSt SRzJ 70k 3P qtt Bm6ee 4Ud3 sS8h DFTtS
tB0N pF                      gEE i7m 7HFg GUDGGb 1kk Dl6 lNrQ Pqq Prr SqfE fGe4 WN9 cF gEE MxUzz J62c hfVs aPyEf
EMN0 IP qtt 3WU v0iH jecebbf EMM Ge4 ehfE okAooJ zss ATu TKyX pOO pyy POCM Cob1 mK6 jf EMM c7kWW xuIj 9CNQ npvMC
```
There are more distinct cipher letters, so I will have to use full extent of isomorphs this time.

1. Assume that cipher is perfectly isomorphic, has no hidden state, and isomorphs are perfect (no typos or overextensions). 
2. Notice `blue = purple`. The 2-arrow circuits are drawn after replacing blue with purple.
3. Notice `purple^2 = 1`. This implies that every letter is part of some purple cycle of order 2.
3. Notice `green^3 = 1`. This implies that every letter is part of some green cycle of order 3, e.g. we can infer there is a green arrow from `m` to `Q` (drawn as dotted line).
4. Notice `orange^5 = 1`. This implies that every letter is part of some orange cycle of order 5.
5. Notice `orange * green^-1 * orange * green^-1 = 1`. This implies that order of `orange * green^-1` is 2.
  📎 image.png (367455 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1384490900218187836/image.png?ex=6a52cde1&is=6a517c61&hm=a481095d727b7b06e3b6b007f433561b574e09680dd36be6eac6a782404648f8&

[2025-06-17 16:19] simplesmiler  (edited)
7. The orange-green network that we know of is not fully connected (there are floating fragments `an` and `ryv`), so we will have to consider the purple. Fortunately, orange-green is expansive enough to infer `purple = orange * green * orange * green * orange^2 * green`, which lets us place all available letters with just orange and green.
8. Knowing orders of green, orange and `green * orange^-1` we can draw them geometrically by associating them with elements of triangle group `(2, 3, 5)`, which is spherical (`1/2 + 1/3 + 1/5 > 1`). Here I've drawn the "transformation graph" (like I did for dihedral group earlier) of one fragment of orange-green cycle basis, partial Cayley graph of the same fragment, and partial Cayley graph of the whole orange-green network. Excuse the lack of arrows, orange arrows are intended to be clockwise and green arrows counterclockwise (it might be ambiguous due to projection, so one day I will have to add arrows to my software).
  📎 image.png (119154 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1384553054082174976/image.png?ex=6a5307c3&is=6a51b643&hm=29f5fe1b835b47586c8098c8fcc7f05d5152579543b9d4ac451844a1873f453c&
  📎 image.png (169324 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1384553054396874872/image.png?ex=6a5307c3&is=6a51b643&hm=5bf7067782d68a959ade93cc28d4dd5b45b73a1137d69ebe4bbd333ab8337d9f&
  📎 image.png (104528 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1384553054832955645/image.png?ex=6a5307c4&is=6a51b644&hm=9574258bb86b6c419bebbb413f2282a2c7dbfb2f9f8ce04fc7eee0870545eb4b&
  📎 20250617-1516-28.0122165.mp4 (22695504 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1384553055525277716/20250617-1516-28.0122165.mp4?ex=6a5307c4&is=6a51b644&hm=606042a53247becf71209800200ac558b1f76064b944dc2ea286ee3589598e60&
  (react: entity_heart_health×2)

[2025-06-17 19:17] Lymm
That is really cool. This is with state group A5, right? 
I'm curious what groups can be drawn using triangle groups like this, and whether it could still work with hidden states

[2025-06-17 19:32] Lymm
Thinking about cycles in chaining graphs... I think it's pretty clear that when there is no hidden state, the cycle length is equal to the element order. And when there is a hidden state, the cycle length divides the element order. A single-color graph can have cycles of different sizes, but they're all factors of the element order. In particular it can have 1-cycles (fixed points), and if you look at the set of all elements which fix a particular base point, the point stabilizer subgroup, the permutations of the other elements form a subgroup isomorphic to (and conjugate to) the hidden state subgroup.

An observation I've made from the collection of all chaining graphs for small groups (up to order 60) is that it seems like there might be a slightly stronger condition than just that the cycle length is a factor of the element order. Instead it looks like maybe aside from fixed points, the cycle lengths are all multiples of some base length. I have not seen any examples where the cycle lengths are relatively prime, like ones where there are 2-cycles and 3-cycles in the same graph for a particular element. I would kind of expect order 6 elements to be able to produce these, but I haven't seen any examples of them, but maybe I just haven't seen large enough groups for it to happen. There are plenty of examples with 2- and 4-cycles in the same graph, along with things like 3- and 6-cycles, and even 2- and 6-cycles. Maybe it's true in general and is something that could be proved...

Related to this, I'm wondering how many edges you need to see in the chaining graph for a particular element/color before you can be certain of what its order is.

[2025-06-17 20:04] simplesmiler  (Reply)  (edited)
Yeah, that was A5.

Any group can be drawn like this, with the nuance that the orders of generators determine the curvature of space. If it ends up spherical, then the triangle group is naturally finite, but if it's ends up euclidean on hyperbolic, then the triangle group is infinite, and you end up getting a covering space (which is not a bad thing in itself because it allows us to plot any Caley graph in 2D without intersections, but it might complicate automation).

Hidden state groups can be drawn similarly, with a nuance that there will be multiple copies of every letter. E.g. a dodecahedron with labeled faces gives A5 with hidden C5. The Cayley graph would look like the same as above, but every orange circle would contain 5 copies of the same letter instead of 5 distinct letters. And things get even funnier when the hidden subgroup is not cyclic, e.g. PSL(2, 7) with hidden C7⋊C3 would have in its fundamental domain either 3 heptagons with the same label or 7 triangles with the same label.

I will try a euclidean group with hidden state next (I think level 6 might end up being that, but if not then I'll make up another example).

[2025-06-17 20:30] simplesmiler  (Reply)
Hm, chain orders necessarily all being multiple of a base length does sound implausible. S5 contains a permutation (1, 2, 3)(4, 5), so corresponding arrow would make chains of orders 2 and 3. But maybe some nuance of CTAK mechanism (as opposed to more general permutation cipher) can prevents this.

The question of "how many edges you need to see" is daunting. Generally, for cipher alphabet of n letters, seeing a chain of n-2 edges is not enough, as there are still two options remaining. Hopefully this can be narrowed down for specific assumptions about complexity of the group.
  📎 image.png (28548 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1384616262268616795/image.png?ex=6a5299e1&is=6a514861&hm=4096f4aae92c0fd09bb07ed4b086701848ef5a8b16e5f8e8541c75cc32735da3&

[2025-06-17 20:51] Lymm
Oh, yeah, okay, S5 does work, checking up to order 60 was not enough. 😅 The S3 and S4 hidden subgroups do make both 2 and 3 cycles in the same graph. Alright then.

[2025-06-17 20:55] Lymm  (edited)
None of the other hidden subgroups do though, so it still seems weird to me how rare it seemingly is. The S4 and S3 hidden subgroups that cause it are specifically the ones that are 1 and 2 point stabilizer subgroups of the action of S5 on 5 points. There's another S3 subgroup <(13)(45), (123)> where the chaining graphs don't have any cycle types of this form

[2025-06-17 21:57] Lymm
I'm currently trying to prove that when the state group factors as a semidirect product with the hidden subgroup, the left action on right cosets forms a permutation if you restrict to the elements of the group with one particular hidden state value. (The idea of a set of elements having the same hidden state value doesn't even make sense if it doesn't factor this way)
I've got the proof done at this point for individual elements forming a permutation in this way, but I was wondering if it also forms a homomorphism similar to the way the chaining graph did, I'm having trouble with that part though...

[2025-06-17 23:33] Lymm
Oh, it's because it really isn't a homomorphism unless you restrict to the subgroup which is the other factor of the semidirect product. Well, that explains it.

[2025-06-18 01:10] Lymm
## Proof: When G is factorizable as a semidirect product H ⋉ V, where V is a normal subgroup, if you fix a particular hidden state value by looking at a left coset of V, then left multiplication by an element of G induces a permutation on the set of ciphertext symbols.

G is any group, H is an irreducible hidden subgroup, and C is the set of ciphertext symbols. In previous proofs we established a correspondence between C and G\H (the set of right cosets of H), but here we'll just be using C because the restrictions don't include every element of any particular coset of H.

The coset mapping function c: G -> C as usual labels the cosets G\H such that c(a) = c(b) if and only if Ha = Hb.

[2025-06-18 01:11] Lymm
Call R a set of representatives of cosets of H. Define the function `r_R`: C -> G, where `r_R(t)` = {the unique value of r in R such that c(r) = t}, so that r_R is essentially the inverse of c, but picks the coset representative in R. (R for representative, not to be confused with the r for reduction from an earlier proof... I only have so many letters.)

Then define a function 
`σ_R`: G -> (C -> C)
`σ_R(g)(t) = c(g r_R(t))`
This function takes a CT label, finds the coset representative corresponding to it, left multiplies it by g, then returns the CT label based on the resulting right coset of H. This map from C -> C is not always invertible, but I will show one specific case where it is.

Note that this left multiplication action is the normal cipher state update for a PT letter (or more than one), it's distinct from the right multiplication action that makes the permutation related to the chaining graph. That happens for every group, while this only happens for some of them.

[2025-06-18 01:11] Lymm  (edited)
What I will prove is that if G = H ⋉ V, where V is a normal subgroup, and R is chosen as a left coset of V, hV, which can be thought of as all the group elements where the hidden state has one particular value, then `σ_R(g)` becomes a permutation in Sym(C).

If G = H ⋉ V, there is a homomorphism φ: H -> Aut(V), given by conjugation: `φ_h(v) = h^-1 v h`
Every element of G is of the form (h, v) = hv (isomorphism from H ⋉ V to G) and multiplication in G can be defined by
`(h1, v1) (h2, v2) = h1 v1 h2 v2 = h1 v1 h2 v2 = h1 h2 (h2^-1 v1 h2) v2 = (h1 h2, φ_h2(v1) v2)`
(Note this is slightly different from the usual convention where the semidirect product has the normal subgroup on the left, but it's important here... Every V ⋊ H factorization can be easily converted to an H ⋉ V factorization by having the conjugation happen by the inverse of the element used in the other way)

hV forms a set of representatives of cosets of H. This is pretty obvious from the visual diagram ~~above~~ below showing how the cosets partition the group, but one way to prove it is that the intersection of a right coset of H, Hv, and a left coset of V, hV, contains only one element, hv. So distinct elements of hV are in distinct right cosets of H.

If we use hV as the set of coset representatives for the function σ, and look at a fixed g, we can prove that `σ_hV(g) = c(g r_hV(t))` is a permutation of ciphertext symbols. We can pick t = c(hv) as one of the coset representatives, and work in terms of v in V instead, having the `r_hV` and c functions cancel, giving `σ_hV(g)(c(hv)) = c(ghv)`. Since hV is a complete set of coset representatives of H, the domain covers all of C.

[2025-06-18 01:12] Lymm  (edited)
We need to show `σ_hV(g)` is injective and surjective.
First, I'll show it's surjective. If t is a ciphertext symbol, we need to show that `c(ghv) = t` for some v in V.
Suppose t is the image of the coset `H v_t`, so `c(H v_t) = t`, or `c(h v_t) = t` for all h in H. Then we need to show `ghv = h_t v_t` for some `h_t` in H. Since G factors as a semidirect product, we can rewrite g as h' v', and get `ghv = h' h h^-1 v' h v`. We can say `h' h = h_t`, then we have to pick v such that `h^-1 v' h v = v_t`. This is simple enough, pick `v = h^-1 v'^-1 h v_t` so that the other factors cancel. So an arbitrary ciphertext symbol has an element of V that maps to it, making the function surjective.
To show that `σ_hV(g)` is injective, we need to show it has no collisions, so if `v1 ≠ v2, σ_hV(g)(c(h v1)) ≠ σ_hV(g)(c(h v2))`. So show that `c(g h v1) ≠ c(g h v2)`. We know that the c function partitions the group into right cosets of H, so `c(g h v1) = c(g h v2)` if and only if `H g h v1 = H g h v2`. Again, write g as h' v' using the factorization of G by semidirect product, and rearrange so the h terms are on the left. So `H h' h (h^-1 v' h) v1 = H φ_h(v') v1` and `H h' h (h^-1 v' h) v2 = H φ_h(v') v2`
Since `φ_h(v')` is in V, and H ∩ V = {e}, this is either the identity or the same element of V not contained in H. In either case, `H φ_h(v') v1 = H φ_h(v') v2` if and only if v1 = v2. Another simpler way to show this is that if v1 ≠ v2, v1 and v2 lie in different right cosets of H based on the diagram ~~above~~ below. Maybe I'm overthinking this. Anyway, this shows the function is injective.
Since this makes it a bijection, it's equivalent to a permutation of the set of ciphertext symbols C, or an element of Sym(C), when you look at how it transforms c(hv) to c(ghv) for all v in V, for fixed g and h.

[2025-06-18 01:12] Lymm
So for any h in H, we have a map `σ_hV: G -> Sym(C)`, but this is not a homomorphism like we had for the chaining graphs.
The permutations end up being equal on cosets of H. To show this, say g1 and g2 are in the same right coset of H, so `g1 = h1 u` and `g2 = h2 u` for some shared u in V. Then `σ_hV(g1)(c(hv)) = c(h1 u h v) = c(h1 h (h^-1 u h) v)`, which is in `H (h^-1 u h) v` and `σ_hV(g1)(c(hv)) = c(h2 u h v) = c(h2 h (h^-1 u h) v)`, which is in `H (h^-1 u h) v`, so they are the same after mapping through c.

But then the kernel of `σ_hV` ends up being H, but homomorphisms have to have a normal kernel, and H isn't normal, so it can't be a homomorphism.

However, if you restrict the domain of `σ_hV` to V, then it will be a homomorphism. Proof is easy when it actually works out this way.
```
(σ_hV(v1) . σ_hV(v2))(c(hv))
= σ_hV(v1)(c(v2 h v))
= σ_hV(v1)(c(h (h^-1 v2 h) v))
= c(v1 h (h^-1 v2 h) v)
= c(h (h^-1 v1 h) (h^-1 v2 h) v)
= c(v1 v2 h v)
= σ_hV(v1 v2)(c(hv))
```
In this case the kernel of the homomorphism is H ∩ V = {e}, so by the first isomorphism theorem, the image of `σ_hV` in Sym(C) is isomorphic to V.

[2025-06-18 01:12] Lymm
On the other hand, if the state group cannot be factorized into a semidirect product with the hidden subgroup (e.g. C2 hidden in A4), then the choice of "constant hidden state value" for coset representatives no longer really makes sense, and in general `σ_R` will not form a permutation, but for some specific values choices for R and specific elements of G it might, not sure exactly when...

[2025-06-18 01:14] Lymm
Diagram to go with the proof, just showing how factorization of the group into a semidirect product like this works with the left cosets of V and right cosets of H
  📎 factorization_into_semidirect_product_of_hidden_and_visible_subgroups.png (48190 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1384687702859055124/factorization_into_semidirect_product_of_hidden_and_visible_subgroups.png?ex=6a52dc6a&is=6a518aea&hm=07214cbb1ce0b5d73ad03f3b5a4a7d062eb4cc5dc08faada5b48e3902eb04c04&

[2025-06-19 20:01] Naugam
This might be a silly question and it probably drifts away from the pure mathematics and generality that the discussion has followed so far, moving into a bit of personal speculation…
But have you looked at group actions connected to the octahedron? Does it narrow anything down?

[2025-06-20 03:40] Lymm
I've done a few ciphers in the past based on an octahedron, and it makes for some really nice mechanisms, it's just hard to make a ciphertext alphabet of 83 symbols with it. Maybe something with 84 symbols if you use like an edge and face combination with one face excluded?
  (react: thumbsup×1)

[2025-06-20 03:50] sdlwdr
How about 80 plus 3 special characters?

[2025-06-20 15:59] Naugam
Perhaps I missed this, but how do we explain this isomorph in current theories?
  📎 image.png (8253 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1385635083523981392/image.png?ex=6a5302fb&is=6a51b17b&hm=366d2e37aff9211664ca540f99467b581d1936022cdf11751f30ecdff9844845&

[2025-06-20 16:01] Naugam
And probably this has already been discussed somewhere, but the most accepted set of isomorphs from which we should build a graph is this?

```
OLPJ3P-O3
g+jX$j3g$
dN1D-15d-
&-`=Q`_&Q
IhY47YaI7
```

```
W]O,5,QVB9D/XW
[Ip-\-q6CRHG"[
@+23K3qJ$^)NQ@
```

```
OMZdeo9FMiOd
RY>gk:dVYXRg
'B@>?3:(BN'>
```

```
Haom'#:^?n:YeH
c+_o&65Sej5%1c
5H)I*Li(Afi&?5
```

[2025-06-20 17:27] Lymm  (Reply)
A fragment of the same plaintext, or the same but interrupted by a typo, or maybe just some different text that happens to produce the same pattern. When it's just two repeated CT symbols like this it's not too unlikely to happen by chance
  (react: thumbsup×1)

[2025-06-20 17:28] Lymm
There are definitely some other strong isomorphs that could be included, like extending the ones in the first 3 messages, especially the  message 2+3 ones

[2025-06-20 17:52] Naugam  (Reply)
Like this?
```
53 9:V4.5f
HQn#0X3OHp
```

```
QL:[m`Ko<h`
)NcYB^r/*i^
```

```
?-0*M8:m*
2hJ%#:n(%
```
  (react: thumbsup×1)

[2025-06-22 10:25] Lymm  (Reply)
Speaking of this, I've been testing with the group assumed to be AGL(1, 83) or one of its subgroups. When I included this isomorph in the set, I found no solutions to the cycles. So that could be considered evidence that this one is a false positive coming from different plaintext, if the group is AGL.
  (react: thumbsup×1)

[2025-06-22 11:08] Lymm
Of course it's possible I've made a mistake somewhere. I'm also running into issues with a lot of the other isomorph groups, though I'm not sure how much hidden states would affect what I'm trying to test...

[2025-06-22 11:21] Lymm
Okay I think my code is just buggy, I probably need some sleep

[2025-06-22 14:14] Työskentely Juho ⌾
This is certainly a lot to catch up on 😵‍💫 I've worked my way through the main concepts and am not at the part about conflict statistics. Is there any recorded order of importance in all this information?

[2025-06-22 18:51] Lymm
Not sure, but the summary for conflict statistics is that conflict rates between 3 random isomorphs should be very high for any non-commutative group and the rate pretty much only gets higher with larger groups

[2025-06-22 19:31] Lymm  (Reply)  (edited)
I found I was missing an edge case, in other news this is the first time I've had to find nth roots of a group element, that's not something I've thought about before lol. My computer is not happy about it, since it causes the number of valid solutions to massively jump up at some steps.

However for the ~~7~~ 6 isomorphs I was looking at before, it still fails to work for the dihedral group, haven't tested the others because they might take a very long time to calculate

(It's a set of 7 but two of them are the same so it's really only 6 to work with)

[2025-06-22 20:56] Lymm  (edited)
Hmm, actually I think this methodology might be flawed if there is a hidden state, since it doesn't seem to be working for the level 4 example...

@simplesmiler I am trying to build the chaining graph for a set of isomorphs, find cycles in it, and then associate each color in the graph to a (non-identity) element of AGL, finding valid solutions where going around each loop is either the identity or an element of the hidden subgroup. (The reasoning behind having it allowed to be in the hidden subgroup is that otherwise self-loops would instantly fail, but I run into issues with either condition even if I exclude self-loops.) Any idea why this wouldn't be working for the level 4 example and how to fix it? 
When I test the same thing with another copy of the same PT, but with the CT alphabet sorted, it seems to still find valid solutions, but I don't really see why the CT order would matter since the symbols are just labels on the graph. It seems like instead it might be an issue with the particular context elements that happen to occur between these isomorphs. Maybe one of the state changes between isomorph pairs is conjugate to the generator of the hidden subgroup, hence the self-loop?

[2025-06-22 21:11] Lymm
If I exclude the last line of the CT, which was the one that was causing the self-loops, then it finds valid solutions. But I would like to figure out how to make it work even for isomorphs that cause self-loops in the chaining graph.

I'm not sure that being conjugate to the hidden subgroup generator is really the problem, since I think all elements of order 2 (other than x+13) are conjugate to it but the order 2 contexts between other isomorphs here don't seem to cause problems.

And like I said, I excluded the self-loop from the graph and still ran into the same issue...

[2025-06-22 21:13] Lymm
(In particular, the context between the isomorphs of the first two lines is order 2 in the level 4 example but doesn't cause the issue)

[2025-06-22 22:00] Lymm
Okay, I think the problem may be that when you include that context between the last two lines (I'll call it the green colored arrow), and then try to make a chaining graph with another element of context that isn't order 2 (I'll call that the red colored arrow), you seem to get some loops implying `green * red = identity` while also having other places implying `green * red` is *not* the identity...

[2025-06-22 22:02] Lymm
Here's an example using isomorphs from the last 3 lines. Z -(red)-> S -(green)-> Z makes a cycle but F -(red)-> Y -(green)-> T does not, for example
  📎 level4_partial_chaining_graph.png (95440 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1386451262509289482/level4_partial_chaining_graph.png?ex=6a52af5c&is=6a515ddc&hm=97901bea197c4d50426e48b8064eb5e46e908cfef51d831606df4961ad259974&

[2025-06-22 22:16] Lymm
The isomorph group I'm using from level 4, to save you having to scroll way up
```
OWB YCHOZ FVGV ZTFL AZUMX
DNR GAZDH USYS HQUE CHFKP
ACF EWTAU BMSM UHBQ OUZVK
FVY BZMFC OWAW CNOJ GCSHQ
MNT ESFMK PAWA KVPG JKZHU
```
(last 3 lines of this for the graph above)

[2025-06-22 22:18] Lymm  (edited)
I guess if you drew arrows for the context between lines 3 and 5, Z and E would have self-loops; that seems relevant
(Also the H self-loop in green isn't drawn above btw)

[2025-06-22 22:42] Lymm
If I exclude all cycles containing the nodes with self-loops in any of these contexts (3 -> 4 and 4 -> 5, but also 3 -> 5), so excluding loops containing H, Z, or E, then I find valid solutions for this set...

[2025-06-22 22:55] Lymm
However, that does not seem to work with the last 4 lines, after additionally excluding N (which has a 2 -> 5 self-loop)... So yeah still not really sure how to fix this, it's possible I could just have a bug somewhere too, though it does seem to work fine for other examples, it's really just this line 5 that is causing the issues

[2025-06-22 23:09] Naugam
By valid solutions, do you mean resolving the subgraph, or did you manage to decrypt the full messages?

[2025-06-23 00:50] Lymm
Oh, I just mean finding elements of AGL that satisfy all the conditions imposed by the cycles of the graph. One step toward solving them. Next step would be to use these contexts with the graph to get a CT alphabet order. But missing the context for the last pair of isomorphs loses a lot of useful information, so I want to know if there's a way to recover it, and why the AGL-chaining isn't working for it.

If you have the CT alphabet order and the context between each of the isomorphs in the set, you can use those together to reduce the number of possible solutions for hidden state changes. I've tested this a bit assuming the alphabet order and contexts are known, and was able to get a set of proposed plaintexts that were close enough substitutions that it could be solved from there.
  (react: txt_nice×1)

[2025-06-23 22:04] Lymm
I have some bad news (or good news, in terms of narrowing things down, I guess). Turns out the eyes can't be dihedral.

(This is a proof, relying on the assumption that the isomorph set I'm looking at comes from repeated plaintext)

Look at this small core subset of the main isomorphs in the first three messages.
```
OLPJ3P-O3QL
&-`=Q`_&Q?-
dN1D-15d-)N
```
The first isomorph contains `Q` and `-`, while the other two contain an alignment between `Q`and `-`. This sets up the conditions to see if a conflict is present or not (which tells us whether the elements corresponding to these pairs of isomorphs commute).

Looking at just these letters...
```
3-Q
Q_?
-5)
```
Call the context 1 -> 2 a, and 1 -> 3 b.
We have chain links:
```
3 -(a)-> Q
3 -(b)-> -
Q -(a)-> ?
Q -(b)-> )
- -(a)-> _
- -(b)-> 5
```
To see the commutativity conflict in these chains, look at `a` and check whether it commutes with `b`.
```
3 -(a)-> Q -(b)-> )
3 -(b)-> - -(a)-> _
```
So starting at `3`, `a * b` and `b * a` lead to different CT symbols. They do not commute.

This conflict on its own is not immediately an issue if the group is D166, because the group contains plenty of pairs of elements that don't commute. The issue comes when looking at the possible orders for all elements, and looking at the other chains formed from these isomorphs.

[2025-06-23 22:04] Lymm
First, about the structure of D166. Since 83 is prime, the cyclic subgroup C83 contains the identity (order 1) and 82 elements of order 83. The other 83 elements of D166 correspond to reflections, so they are all order 2.

In the chaining graph with a hidden state, a group element's induced permutation (which we know is not the identity, since the isomorphs are different) can only form cycles of lengths that are factors of the order of the element. Since the orders here are both prime, this means we can only see 1-cycles, 2-cycles, and 83-cycles in the chaining graph, assuming the group is D166.

In particular, this means that if we see a chain with length longer than 2, the context element must have order 83, and therefore must be in the cyclic C83 subgroup. Note that all elements of this cyclic subgroup commute with each other.

For the 1 -> 2 context, we have a chain:
`L -> - -> _`
This is longer than 2, so the 1 -> 2 context must be order 83.

For the 1 -> 3 context, we have a chain:
`3 -> - -> 5`
This is longer than 2, so the 1 -> 3 context must be order 83.

But the chaining conflict shows that these two contexts do not commute. This is a contradiction. So the state group cannot be D166.
(Unless there's something like a strategically placed typo, but that might not be reasonable here with how close these are to the backbone of the isomorph)
  (react: Hamisad×1)

[2025-06-23 23:07] Naugam
Do we have an idea of how the cipher can be implemented from a programming perspective for the remaining more complex groups working with 83 elements?

[2025-06-23 23:11] Lymm
I also mentioned this in the main thread, the easiest way to implement the AGL ones would be to have each plaintext letter rotate the alphabet and also decimate it by some amount. This would be very easy to do in code, shuffle the alphabet by taking every nth letter.
(Whether that is before or after the shift depends on if it's a left or right action, but it's the same structure either way)

To be a little more specific, if the set of decimation contains any primitive roots mod 83, then the overall state group will end up as C83 ⋊ C82, and otherwise it will end up as C83 ⋊ C41.

The set of primitive roots mod 83 consists of these 40 numbers:
{2, 5, 6, 8, 13, 14, 15, 18, 19, 20, 22, 24, 32, 34, 35, 39, 42, 43, 45, 46, 47, 50, 52, 53, 54, 55, 56, 57, 58, 60, 62, 66, 67, 71, 72, 73, 74, 76, 79, 80}
  (react: thumbsup×1)

[2025-06-23 23:12] Lymm
For thematic relevance, I could imagine decimating the alphabet by 3 on some letters. This would land in C83 ⋊ C41.

[2025-06-23 23:17] Naugam
And another question, what level can the cipher from the eye mimic thread be considered? A two-dimensional space is tiled with parallelograms each covering 83 points with integer coordinates, plaintext symbols correspond to specific 2d shift vectors, and the cipher uses them to move through space during encoding, constantly outputting the number of the point it lands on, but with each movement there is also a rotation of all vectors by fixed angle

[2025-06-23 23:20] Lymm
The rotation by a fixed angle part would mean that every plaintext letter has the same hidden state action, similar to the example I gave with S3 where if they all invert the hidden state you get periodic behavior like that. The period, the number of rotations before you get back to the initial angle, would be equal to the size of the hidden state subgroup
  (react: thumbsup×1)

[2025-06-23 23:28] Lymm
Meanwhile smiler noted the eyes can't be dihedral a year ago lol
https://discord.com/channels/453998283174576133/1229864650829598771/1232352035999977552
  (react: txt_wow×3)

[2025-06-23 23:43] Lymm  (Reply)
I think depending on how you set it up this might just be equivalent to a group CTAK cipher using (a subgroup of) AGL(1, 83)...

[2025-06-23 23:44] Lymm
I do think it's worth looking at some of those examples again in terms of this

[2025-06-24 00:00] Lymm
Other than that I've been thinking lately about what was causing issues with the AGL chaining I was trying to do, and I figured out a way to fix it: Instead of having a cycle end up with the identity, the cycle needs to be an element of the stabilizer subgroup of the starting point of the cycle. (My guess before that it needed to be in the hidden subgroup was pretty close, really it's in a subgroup conjugate to the hidden subgroup, a different one depending on the CT letter(s) fixed by the action).

This covers all the weird cases with things like self-loops and cycle lengths being a factor of the element order. 

However, the union of all conjugates of the hidden subgroup consists of a lot of possible elements, so until you place some of the letters of the CT alphabet (in terms of the order of the C83 part for AGL), this doesn't really help with narrowing down the possible options. I still need to figure out how to place those letters in the alphabet based on the chain fragments and implied orders.

One useful tool for that is, funny enough, conflicts. Since a conflict tells you that one of the contexts has to not commute with the others. It doesn't help *that* much considering the vast majority of elements of these groups don't commute, but it's something.
  (react: thumbsup×1)

[2025-06-24 00:37] Lymm  (Reply)
I think this particular one was causing issues with fixed rotation when the alphabet was 83, right?
I think if you use complex multiplication for the rotation it works though...

[2025-06-24 01:35] Naugam  (Reply)
As far as I remember, no, the rotation simply makes the cipher non-commutative.
And in theory, the rotation can depend on the plaintext symbol; this does not break the isomorphs.
I just wasn't sure if the current rotation could be considered a hidden state. We are still encoding specific points on a plane, after all...
Perhaps for the hidden state, we also need to consider which specific parallelogram we are in? Structurally, they are all the same, and from each, we can theoretically jump to several neighboring ones, and the point numbers will be the same

[2025-06-24 12:53] simplesmiler  (edited)
Let's tackle level 6 with geometric chaining (https://discord.com/channels/453998283174576133/1378641548811702322/1378642518421405739, C26⋊C4 with hidden C4).

0. Let's say an oracle told us that the cipher group G is related to triangular group `Tr(2, 4, 4)`, which is euclidean. We will associate arrows with orientation preserving transformations (rotations and translations) from this triangle group, and letters with point labels.
1. Purple-blue gives us two 2-arrow circuits, as well as 2 blue fixed points Y and U. Playing around we find a couple distinct ways to lay out the large purple-blue circuit, but if we keep placing other letters from purple-blue network, the first layout encounters collisions, but the second one is fine. This is by no means exhaustive, there may be more distinct layouts, including nicer ones. I did find these layouts manually, but I'm exploring ideas for how this can be automated.
2. Purple-blue network that we know of is not fully connected, there are floating fragments `YH` and `TJF`. But both of them can be reached by green. Fortunately we can infer the green from circuits `IA`, `BG`, `EW`. Knowing green lets us place Y and T, and therefore all available letters are placed.
3. With 4 copies of letter U we can infer the quotient space within `Tr(2, 4, 4)` (red and cyan are translations here, but I'm not sure if it's generally the case).
4. Armed with complete knowledge of the group we can draw a Schreier graph. Interestingly, it is topologically a sphere (red and cyan are gluing instructions), but I'm not sure what the reasons or implications are.

We could have also pivoted to drawing Schreier graph instead of "arrow-as-transformation" graph once we found the way to layout the cycle and noticing that `blue^4 = purple^4 = (blue*purple)^2 = 1`.
  📎 image.png (366728 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1387037939824857108/image.png?ex=6a52d77e&is=6a5185fe&hm=4887f14cb1c4d1dcec015620e739a44b4c660af7673e045aaf57146e5f4165cb&
  📎 image.png (87572 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1387037940143755305/image.png?ex=6a52d77e&is=6a5185fe&hm=9d88c75e2e1e28a69e828419806dc278e2ce4daa8be14d691b5752f273d2b2f2&
  📎 image.png (200416 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1387037940462518404/image.png?ex=6a52d77e&is=6a5185fe&hm=84b2de81813cd07635891a5fa00d56bc0d6262fc991c3a4f48706c625ee71c4e&
  📎 image.png (58041 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1387037940835942400/image.png?ex=6a52d77f&is=6a5185ff&hm=7f03e67d22087ec57896ee54857677d07b205d27f727ddbca5e7c1fd32ebb5b5&
  📎 image.png (48776 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1387037941129412779/image.png?ex=6a52d77f&is=6a5185ff&hm=015445c2b71ab45039c6e5b09289f6cfbc0cb2dd85899e6dc39cd6e392da037d&
  📎 image.png (41997 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1387037941481738341/image.png?ex=6a52d77f&is=6a5185ff&hm=98674638a879e2abfc955dd79b2eb166dde1d877dad76530e45f12a7833ab156&
  📎 image.png (114191 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1387037941846511718/image.png?ex=6a52d77f&is=6a5185ff&hm=58aa56b1e3a63315da1aa21f87d32fe473d47dc1ad4c7918a929fbf586fef218&
  (react: heart×1 entity_heart_health×2)

[2025-06-24 14:13] Työskentely Juho ⌾
What are you using to make these fantastic illustrations? Absolutely crazy!

[2025-06-24 14:20] simplesmiler  (edited)
Custom software, made in TypeScript and drawing on a canvas. Unfortunately it's not ready to be published, but I plan to do so when it's got all the essential features.
  (react: eyes×1)

[2025-06-24 14:21] simplesmiler
Some missing features I currently work around by code, and others by post-processing in a graphical editor 😄

[2025-06-24 14:32] simplesmiler  (Reply)
Yeah, that's the effect of hidden state, that you can not say `green * red = 1` anymore.

[2025-06-24 15:12] simplesmiler  (Reply)  (edited)
The way my arbitrary-group brute force search was working was, essentially:
1. Find a 2-arrow circuit, pick one letter as starting point. Label the "identity coset" with this letter. This accounts for "rotational" symmetry of equivalent alphabet.
2. Find two group elements to associate with arrows, that, when multiplied according to the circuit, results in an element from the hidden group, therefore stabilizing the "identity coset". I'm still not sure how to correctly account for "decimational" symmetry of equivalent alphabet, so you will get many superfluous candidates. Branch for every candidate.
3. Given the initial label and a candidate for two arrows, label cosets that you can reach, discard the branch if a coset gets two distinct labels or two cosets get the same label. This will also use up information from all circuits that you can reach from the starting letter.
4. For every circuit that you did not reach you can multiply the elements according to that circuit, and find which cosets are stabilized by the result. Branch for every stabilized coset and label that coset with the letter that you started multiplying the circuit from, as well as newly reachable cosets.
5. Now you may have enough coset labels to infer elements for other arrows, and use inferred arrow to label more cosets.

I think the bit you are missing is the alphabet equivalence, which lets you arbitrary label one coset, and (in a way that I don't understand completely) restrict candidates for initial arrows.
  (react: txt_NoitaThanks×1)

[2025-06-26 11:08] Lymm
I was able to put together an algorithm for this, initially without assuming decimation just to see if it's possible. Though it is definitely horribly inefficient. It was able to find all valid CT alphabet orders consistent with the cycles for the level 4 - 7 examples though.
-# Small note, the chaining graph for level 7 has two components.
Level 8 on the other hand ended up being a bit too much for my inefficient algorithm. (I let it run for an hour but ran out of memory... I have 128 GB of RAM. Yeah, it's really inefficient lol.)

Anyway, I decided to try to write a new version that I thought would be more efficient... That took me quite a while, and sadly it ended up being half the speed for level 4, but twice as fast for level 6..? And while it was no longer memory-bound, level 8 would probably take a very long time still. And then I realized that the new version I wrote would actually be worse on the chains in the eyes because they don't have a lot of cycles (really, they barely have any...)

The decimation should help by a few orders of magnitude, but the scaling with the hidden states is pretty brutal. Not a great sign if 12 hidden states is already pushing the limits for me, when the eyes are 41 minimum. (Much less 82, *much* less 82!)

I really wish the isomorphs in the eyes had more cycles to work with.

[2025-06-27 00:06] Lymm
Copying this from the main thread:
I did some tests with the level 1 - 8 group CTAK examples, deltas with standard alphabet vs deltas with the known correct alphabet order (these ones being AGL helps with an alphabet order making sense, since transformations are shifts and decimations of it)

IoC measurements before and after
Plaintext: 2.9
Level 1: 1.15 -> 2.88
Level 2: 1.11 -> 1.89
Level 3: 1.12 -> 1.43
Level 4: 1.14 -> 2.34 (interesting this one ended up so high, looks like it was maybe because the two overlapped mirrored distributions happened to overlap at high frequency positions)
Level 5: 1.06 -> 1.78
Level 6: 1.09 -> 1.13
Level 7: 1.02 -> 1.15
Level 8: 1.03 -> 1.07

So with increasing hidden state size it looks like the IoC does eventually get smaller even with the correct CT alphabet order, but it can still be surprisingly high for ones with just a few hidden states.
(Level 3 is just non-commutative, then levels 4-8 have 2, 3, 4, 6, and 12 hidden states)

[2025-06-27 00:31] Lymm
The CT mapping problem for level 8 has been solved with automated graph chaining!

I left the chaining algorithm running on level 8 overnight, then completely forgot about it.
But it actually did finish!
Total solutions for contexts between isomorphs: 156... again. Just like every other level, before decimation.  Looks like every solution for the contexts has two valid alphabets, for a total of 312, which checks out with the group size as being one solution up to decimation, I think.
Total runtime: 10 hours...

Among the solutions I found the actual known correct alphabet!
The contexts between isomorphs for the correct solution were:
5x + 22, 21x + 0, 23x + 5, 17x + 8
  (react: thumbsup×1)

[2025-06-27 11:46] Torben
Nice! Do we have an estimation on how computational cost scales?

[2025-06-27 17:12] Lymm  (edited)
Worst case it's something like O( (group size)^(number of colors in the chaining graph) ) to find the sets of valid context elements

[2025-06-27 17:14] Lymm
Cycles in the graph cut down on the number of options

[2025-06-27 17:20] Lymm
On the other side, placing letters in the alphabet is O( (CT alphabet size)! )... But the links in the graph also determine a lot of these, if you know the context elements already.

[2025-06-27 17:21] Lymm
Once you know the context elements, the cost for placing the whole alphabet is O( (hidden size)^(number of graph components) ) I think.

[2025-06-27 17:28] Lymm
Currently I am still being inefficient by solving these as separate problems when they are interdependent
-# Makes me wonder if the CT mapping problem and PT mapping problem are also interdependent in some way

[2025-06-28 01:35] Abstinent Turtle
Hot damn y'all use a lot of big words and notation that I don't know. So the general gist that I understand is that you have found a class of cyphers that check all the boxes for being the possible eye cypher. Like it can do no repeat letters, isomorphs, and it can't be broken with basic chaining. This class of cyphers has at least 1 alphabet that has a modifiable internal state. Like a 2 sided disk or a deck of cards or something. And you have then applied group theory to the problem to classify the different ways it can have an internal state and are using that to check if any of the possible ways of having an internal state make sense with the eye cypher. Is that vaguely correct?
  (react: thumbsup×2)

[2025-08-03 23:29] simplesmiler  (edited)
The time has come for level 7 (https://discord.com/channels/453998283174576133/1378641548811702322/1378642546908987462, C26⋊C6).

1. There are clearly two disconnected components in the graph. We will process them separately, and then think how to reconcile them after.
2. We start with the left component. There is green cycle `BNGLWI`, implying the order of green is a multiple of 6. It can't be 12 because 6 out of 13 points are already in a cycle, so the order has to be 6. There are purple cycles `BGC` and `IQY`, which imply that order of purple is a multiple of 3. There are purple-green circuits `IBCQ` and `BNNG`, which imply that order of `green * purple^-1` is a multiple of 2. If we are lucky, we can lay this graph out over the triangle group `Tr(2, 3, 6)`, which is euclidean.
3. The purple-green network pretty much covers the whole graph component, so we won't need other arrow colors, and can directly draw the Schreier graph. We first draw the cycles (once again directions are not drawn, but green is implicitly CW and purple is CCW), and as we place more and more letters, we don't find any collisions, and get almost complete graph. We find the fundamental domain to be two triangles glued into a sphere (still unsure if topology matters here). The only unreached letter is `V`, and there is only one place for it to go.
4. From the graph we can infer the permutation representation of the group (it may not be the full group because we are working with a component of the graph). The green is `(BNGLWI)(CQRVYJ)(E)` and purple is `(BGC)(EVR)(IQY)(JLW)(N)`, generating group isomorphic to `C13⋊C6`. From permutation representation we can infer other arrows, e.g. blue arrow has cycle `RNB`, and the only permutation in the group that has this cycle is `(BRN)(CEJ)(GQY)(ILV)(W)`, and by similar logic orange is `(BRCVGE)(IJYWQL)(N)` .
  📎 image.png (413891 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401693380664098836/image.png?ex=6a52c3b0&is=6a517230&hm=5c2672fe1c358e6f9b9915d0f76c8b35ce0b422f5ae180d973ee05266732ddf3&
  📎 image.png (21583 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401693381125476372/image.png?ex=6a52c3b0&is=6a517230&hm=8ba1b57d74bad05fab0ce90aebbb3a005dba11419ccdef39da36846d1e21708f&
  📎 image.png (135898 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401693381549363251/image.png?ex=6a52c3b0&is=6a517230&hm=719efa013cefd962122d55197fb4f62108b402feb471e976aec31ca6e9a5dd58&
  📎 image.png (158531 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401693382115463178/image.png?ex=6a52c3b0&is=6a517230&hm=bf95727c9c3256d1b8be9f3a6d17b46a90952a770e51f3da54e935e0c8f4c61c&
  📎 image.png (172520 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401693382467780708/image.png?ex=6a52c3b0&is=6a517230&hm=acfbae2c20a65875664677c62bdd069e37a0ec0a3b4c33bbf4ef09a6990888fe&

[2025-08-04 00:21] simplesmiler  (edited)
5. Having recovered the structure of the left component, we can try to apply it to the right component. This almost certainly does not work generally, but does seem to work in this case. The right component is less connected, and in the purple-green network there are separate fragments that we need to put together.  Fortunately we can just align the green `T` and purple `F` cycles with corresponding `E` and `N` cycles from the Schreier graph of the left component.
6. There is letter `Z` which we did not place because it can not be reached by purple-green network, and letter `O` that did not appear in the isomorphs I chose. There should be enough information to place `Z` precisely, but I chose to ignore it for now, and just marked two missing places with `1` and `2`.
7. From the graph we can infer permutation representation. The green is `(AK1U2H)(DMPFSX)(T)` and the purple is `(ATK)(DUX)(F)(H1M)(PS2)`.
  📎 image.png (105553 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401706459170865352/image.png?ex=6a52cfde&is=6a517e5e&hm=18534bfbbb789f0206f177c32d341aec4a57c6503ee0a1ce4552fbb870b44628&
  📎 image.png (139812 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401706459439304705/image.png?ex=6a52cfde&is=6a517e5e&hm=371cc0a04e03b136fbbedce57e44d34abbc4b7bda61ed586b56c6214338eb910&
  📎 image.png (163353 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1401706459917586595/image.png?ex=6a52cfde&is=6a517e5e&hm=b6e1b4c82e00a17726c1b995f17e543b1f8408db44a977273bde2c20dd7c0f71&

[2025-08-04 00:33] simplesmiler  (edited)
We can not generally bridge disconnected components, because it may be inherent feature of the cipher mechanism. But in this case, with the oracle knowledge that the overall group should be `C26⋊C6`, I think we are just lacking a direct product with `C2`, which should correspond to involution arrows between "aligned" letters from left and right components. Hence I think the overall generators of the group are (with `1` and `2` standing for `Z` and `O` in some order):
```
green: (AK1U2H)(BNGLWI)(CQRVYJ)(DMPFSX)(E)(T)
purple: (ATK)(BGC)(DUX)(EVR)(F)(H1M)(IQY)(JLW)(N)(PS2)
bridge between components: (AR)(BP)(C2)(DW)(ET)(FN)(GS)(HQ)(IM)(JU)(KV)(LX)(Y1)
```
UPD: Actually we can now infer orange as `(A2KSTP)(BRCVGE)(DHXMU1)(F)(IJYWQL)(N)`, and there is orange chain `MUZ` in the graph, so we can say that `1 = Z` and `2 = O`.
  (react: heart×1)

[2025-08-04 02:11] Lymm
Nice work. The reason for the two disconnected components in the chaining graph is because the contexts for that set of isomorphs happened to only generate the subgroup C13 : C6. I think with additional isomorphs you would have likely seen an element bridging the components.

[2025-08-04 02:18] simplesmiler
Yes, that's one thing that causes disconnected components. Another is non-transitive group action (an example in terms of deck ciphers would be having two separate decks, one for consonants and one for vowels, but shuffling both decks after every letter).

[2025-08-06 12:24] simplesmiler  (edited)
Let's tackle the mini-boss that is level 8 (https://discord.com/channels/453998283174576133/1378641548811702322/1378642610989699134).

1. Choosing a specific set of arrows with find commutative circuits in cyan-orange and red-purple graphs. Chaining them classically we can identify that red-purple subgroup is C26, order of purple is 13 and order of red is 26, order of orange is 4, but cyan-orange subgroup structure is not completely known yet.
2. Looking at how `lime = orange^2` acts on the right graph, we find that it rotates 180 degrees around letter `U`, which allows us to place fragments `RNJ` and `X` in the right graph.
3. There is implied lime arrow `HV` on the right, which allows us to place fragment `HE` on the left graph. This leaves only one way the fundamental domain can work without requiring more then 26 letters, finally identifying the cyan-orange subgroup as C6×C4, and order of cyan as 6.
4. Having placed `E` and `Z` on the left we can now also place them on the right.
5. Left graph so far has only 24 letters, missing letters `U` and `P`. From the right we know that orange^2 fixes `P`, and from isomorphs we know that orange moves `P` to `U`. Therefore orange has to move `U` to `P` as well.
6. Looking at how `aqua = cyan^3` acts on the right graph, we find that it is also a rotation, and cyan^3 moves `U` to `P` and `P` to `U`.  Given all other 24 letters are already accounted for, we deduce that cyan has to do the same.
7. Now that we have complete permutation representations of red, purple, cyan and orange, we find that they generate a group isomorphic to C26⋊C12, and that group does contain green and blue arrows as well.

```
red: (AXEHZYURWVOLBFDIMNJPGQKTCS)
purple: (AOGZDCWJEBKUM)(FTRNXLQYISVPH)
cyan: (ALZSDQ)(BXWFCN)(EYKTGH)(IJVORM)(PU)
orange: (ATBI)(CRDY)(EFOS)(GXJL)(HWVZ)(KNMQ)(PU)
green: (AIKXBY)(CQZHUT)(DSJFEV)(GR)(LWNMPO)
blue: (APKNWTCYERMX)(BS)(DFUVZQOLJIGH)
```
  📎 image.png (302487 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1402613340869759027/image.png?ex=6a52d0b7&is=6a517f37&hm=dc4e448314227dc4e1bd8ec8865630ce499b5e3dcd237dcb7c18d63155654a87&
  📎 image.png (197887 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1402613341125476382/image.png?ex=6a52d0b7&is=6a517f37&hm=7d6f29a43153d12366e33da5c526c503cf356db5c7483d66923bdfa045932c77&
  📎 image.png (132252 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1402613341339517088/image.png?ex=6a52d0b7&is=6a517f37&hm=fbf7108ae93e05316ccf4c0704fcee37fb131039eab9ea6f98663cf1f3dc669c&
  📎 image.png (112164 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1402613341624733706/image.png?ex=6a52d0b7&is=6a517f37&hm=1c324c7384ef0c6613e16ebb1d87fb0b742143bde810f7deaff02f030dc41ef8&
  📎 image.png (115258 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1402613341871931472/image.png?ex=6a52d0b7&is=6a517f37&hm=25593b667c17ae9a17e216236a932f3cd081dda523293ba29fd5ae65b0914712&
  📎 image.png (131587 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1402613342161473729/image.png?ex=6a52d0b8&is=6a517f38&hm=b473e915d6742a2167f8ae72632bb9f794594d59ffe6345e2ecd249612aaf344&
  (react: heart×2)

[2025-08-06 12:27] simplesmiler  (edited)
It does feel lucky that isomorphs hit two large commutative subgroups, but I can't quite work out what is the chance of that.

[2025-08-06 20:07] Lymm
Nice! I wish the eyes had more cycles in their chaining graph so we could easily check them and at least rule out AGL(1, 83) subgroups more officially...

[2025-08-06 20:08] Lymm
I guess the question now is still how to approach this when the group is the full symmetric group, if the permutations involved are relatively low complexity

[2025-08-06 23:39] Lymm
Ah, that also reminds me, we still haven't figured out a good approach for the PT mapping problem, even though we've solved the CT mapping problem for all these examples.

[2025-08-07 08:52] simplesmiler  (Reply)  (edited)
I think chaining won't help with symmetric group, because it's goal is to recover the group action, and with symmetric group we already know what the group action is.

Even when plain letters are mapped to simple permutations, the arrows we see between isomorphs are products of many permutations. Optimistically, the simplest arrow we have is between first isomorphs of M1/M2, and that's assuming that first letter can be ignored.
  📎 image.png (27783 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1402922224540848251/image.png?ex=6a529ee3&is=6a514d63&hm=7b0f5dc718929522905ba70b9919da033baedc99c854ce41e07b0e254a383ce8&

[2025-08-07 08:52] simplesmiler  (Reply)
Yeah, that's on my roadmap.

[2025-08-19 07:36] Lymm
I've been doing some research on the question of whether group autokey ciphers are self-synchronizing or not, assuming you know all the cipher settings and just don't know the initial state.
It depends a lot on the exact settings in a way I haven't figured out quite yet. The methodology I'm currently using (with very small ciphers) is to look at all PT sequences up to some length, and check whether the final state can be uniquely determined from the CT outputs or not.
- For the S3-with-hidden-C2 cipher, for example, the answer is yes, after two symbols of CT you can uniquely determine the final state.
- For the A4-with-hidden-C2 cipher, the answer is no, it seems that no matter how many symbols of PT you use, there will always be an ambiguity of 2 possible final states. (At least for one particular choice of PT mapping I used...)
- For another small group I looked at for comparison, D12-with-hidden-C2, it seems to be somewhere in between. At this point I started measuring the average entropy of the final state distributions for each possible CT output, and saw that for some PT mapping functions (and/or using a smaller PT alphabet), the average entropy decreases with sequence length whereas for others it stays constant nonzero.

[2025-08-19 07:39] Lymm
Oh, I should also mention that with the A4 example, even though the final states can't be uniquely determined, this is without making any assumptions about the structure of the plaintext. The implied plaintexts for the two options are very different, so in practice you could probably still distinguish them if your plaintext follows a distribution different from random data, because the decrypted words would look like gibberish

[2025-08-20 11:13] Lymm
Anyway, I've been looking into the question of whether group autokey ciphers are self-synchronizing or not, still. I've noticed some interesting things.
First off, for the S3 cipher, the alternating option actually ends up being the most secure option there, at least in terms of being the highest entropy if you don't know the initial state, which is not really what I expected.
Also the other examples I looked at like A4 are not so straightforward, and depending on the choice of mapping the entropy can vary, but A4 is still interesting in that it doesn't have any PT mapping options where the state can be uniquely determined from a CT sequence. That might be the case in general with groups that aren't semidirect products with the hidden subgroup, but I haven't proved it yet.

I've been looking at the distribution of average entropy values for short sequences over all possible PT mapping choices (keys) for small groups.
One interesting thing about that is that when the hidden subgroup is C2, it seems that as long as the mapping choice isn't degenerate in a way that reduces by generating a smaller subgroup, the number of keys with a particular entropy value follows a binomial distribution, with the entropy values being simple equally spaced fractions.

For example...
With A4 as the group, and a C2 hidden subgroup, the distribution of average entropy values is like this:
1/6: 8
1/2: 16
5/6: 8
And with S4 as the group, there are two C2 hidden subgroups, with distributions like this:
3/11: 128
5/11: 512
7/11: 768
9/11: 512
1: 128
and
0: 1 (special reducing case)
1/11: 64
3/11: 320
5/11: 640
7/11: 640
9/11: 320
1: 63
These clearly follow binomial distributions. This structure makes me think there's some easier way to understand it but I'm not quite sure what it is yet.

Looking at other hidden subgroups it's not as clear, but when looking at the number of options rather than entropy exactly, it still does form simple fractions, though the distributions are more complicated.

[2025-08-30 10:29] Lymm
Honestly this is a kind of remarkable discovery that Smiler and I just noticed.

We were trying to work on the problem of identifying perfectly isomorphic  ciphers that weren't GAK, and thinking "what if we use algebraic structures with less properties than groups (e.g. monoids, quasigroups, etc)"... Surely since these aren't groups they can't possibly be GAK, right?

One thing we tried was a cipher based on unit octonions. These are not associative, so they don't form a group. 16 elements, and I was using 3 PT symbols, but more could be used as well. An autokey system similar to GAK but using octonion multiplication (always on the left or right consistently) ends up leading to a perfectly isomorphic cipher.

Well, it turns out that despite the lack of associativity, applying multiplication on the same side every time makes up for it, and it does end up having an equivalent group structure and reduces to a GAK cipher, using a (rather complicated but "extraspecial") group of order 128, `(C2 x ((C2 x C2 x C2) : (C2 x C2))) : C2`, with hidden subgroup `C2 x C2 x C2`.
-# (The group being composed of only C2 is rather deceiving, as it contains C4 and Q8 subgroups)

I just found this really interesting. It remains to be seen if all structures will end up having an equivalent GAK cipher though. Probably not, surely.

[2025-09-02 23:38] Lymm  (edited)
## Proof: QUAK < GAK

Edit: There is an error in this proof, so the conclusion is wrong. There's another proof after this that shows non-associativity leads to imperfect isomorphs.

~~I will show that using a CTAK method with a quasigroup state is equivalent to some (often larger) group with a hidden subgroup, using a GAK method. As a reminder, the CTAK method consists of repeated left or right multiplication by some element to cumulatively update the state.

Let Q be a finite quasigroup. The definition of a quasigroup is that it's a set of n elements which has an operation where the multiplication table satisfies the Latin square property (or "sudoku" property). Every row and column contains all n symbols (could be numbers, letters, doesn't really matter) without repeats. Quasigroups do not need to be associative, nor do they need to contain an identity element (on the left OR the right side). A quasigroup with an identity element is called a loop, e.g. the unit octonions as mentioned above. One property that all quasigroups have though is divisibility, which is implied by that sudoku property but also can be used as the definition without reference to the table, and means that if you have a multiplication `x * y = z`, you can undo this multiplication by applying a left or right division (multiplication by an inverse, but left and right inverses are not necessarily equal here). So there is some element L such that `L * x * y = L * z -> y = L * z` (left canceling the x), and some element R such that `x * y * R = z * R -> x = z * R` (right canceling the y). Another property that is important and again equivalent to the table property and this divisibility is that the left and right multiplication maps are bijections.~~

[2025-09-02 23:38] Lymm  (edited)
~~In the following, you can replace left with right without loss of generality, but the final results will differ depending on whether you use the left or right operations. Also, I will say "multiplication" as the quasigroup operation, but the operation can be different and in general is just defined by the table.
Consider the set of left multiplication maps on the quasigroup. For each q in Q, we have a map m_q: Q -> Q defined by m_q(v) = q * v.
These maps are bijective functions, and therefore they permute the elements of Q in an invertible way. Being bijections, they are also associative, even though the quasigroup itself is not associative. The trick is that compositions of these maps do not necessarily result in another map in the set.

However, what we can do next is take the closure of this set under composition. We can define an identity map m_id(v) = v, which is the empty composition, and then we can take compositions of the other maps until we reach all possible combinations. Since it's a finite set of permutations, the result will also be finite and consist of permutations. Being associative and containing an identity, this set now becomes a group, specifically a subgroup of the symmetric group Sym(Q) of all permutations of the n elements of Q. In terms of the multiplication table, each **column** of the table corresponds to the permutation associated with right multiplication by that element, and each **row** of the table corresponds to the permutation associated with left multiplication by that element.~~

[2025-09-02 23:39] Lymm  (edited)
~~Then with this group of left or right multiplication maps (which is likely larger than the original quasigroup), we can treat the quasigroup CTAK method as GAK method, with the PT mapping elements lying within the subset of of maps that we had before generating the full group, and the number of symbols equal to the quasigroup size (which means the hidden subgroup, whatever it ends up being, will have a size equal to the generated group size divided by the quasigroup size).
So yeah, every quasigroup CTAK method is actually just a GAK method, a limited subset of them really. Hence QUAK < GAK.
-# I probably won't actually call quasigroup CTAK "QUAK" but Crabmaster came up with it and I thought it was funny. Most likely we won't end up using quasigroups at all considering we can just look at GAK as the more general case.~~

[2025-09-02 23:39] Lymm  (edited)
~~### Subtraction example:

Integers mod n with subtraction as the operation form a quasigroup. The right subtraction maps (x - 0, x - 1, etc.) are commutative and have an identity, since x - 0 is the identity map and x - a - b = x - b - a. Using CTAK with right subtraction is equivalent to standard cyclic CTAK where you add the negative values of the PT elements at each step, like x + (-a). So this is nice and simple.
On the other hand, left subtraction maps (0 - x, 1 - x, etc.) do not have an identity, and are not commutative. 0 - x  negates x but does not leave it unchanged (unless x is 0). So in this case we can generate additional maps by taking compositions of these, including the empty composition map of the identity x. In this way, we can compose the elements 2 - x and 1 - x, resulting in 2 - (1 - x) = 1 + x, an element which does not correspond to any of the left subtraction maps. We can take powers of this to get all the other possible maps of the form k + x, resulting in closure and a total of 2n elements, which can be recognized as the dihedral group, functions {k ± x} mod n under composition. In this case all the PT mapping elements will corresponding to elements like k - x, the order 2 elements in the dihedral group, and {x, -x} is the hidden subgroup. This should sound familiar, we've talked about the dihedral group with the C2 hidden subgroup before many times, here it is yet again. In this case the options for the PT mapping elements are limited to the ones that always flip the hidden state, so for these ciphers, the hidden state value will be alternating at each step of the message.~~

[2025-09-02 23:40] Lymm  (edited)
~~### Random other example:
Take a look at this Latin square I ripped off Wikipedia at random. It corresponds to a quasigroup (loop actually) with 5 elements. For a **left** multiplication action using this quasigroup in a CTAK method, we can read off the rows of the table as permutations (in cycle notation) as e, (12453), (13425), (14352), (154)(23). Then we can find the group generated by these permutations, which is all of S5, and since there are 5 elements of the quasigroup, the hidden subgroup is S4 (120/5 = 24). In other words, this table defines a deck cipher with 5 cards and 4 PT letters (or 5 if you're okay with doubles, just leave out the top row), where the deck permutations are given by these rows.

In this way, every Latin square defines a quasigroup, which in turn defines some GAK cipher, the vast majority of which have the full symmetric group as the resulting group, so nearly all quasigroup CTAK methods are deck ciphers, other than the ones which can reduce to simpler subgroups of S_n.
-# Technically subgroups of S_n can also be represented as deck ciphers, they just have simpler equivalent representations.~~
  📎 Screenshot_20250902-143320.png (37073 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1412567846034079815/Screenshot_20250902-143320.png?ex=6a52c652&is=6a5174d2&hm=5523f7f89fa616c62eb804e5fb306101512396bbce276a4fdceed854f8806a06&

[2025-09-02 23:51] Lymm
I can imagine you all asking, "why does this matter for the eyes?"
...It doesn't, I just thought it was a neat result, and I wasn't really expecting it to work out so nicely.
  (react: txt_nice×3)

[2025-09-03 20:49] Lymm
Edit: Mixed up rows and columns, woops. Doesn't affect the conclusion at all though

Also turns out this idea of generating a group from left or right multiplication actions of a quasigroup isn't something original at all, it's actually well-established in the theory (which I have barely read at all) and they have specific names already, the "Left/Right Multiplication Group" of a quasigroup.

[2025-09-07 05:41] Lymm
Well, this is embarrassing, but the conclusion about quasigroups ended up being incorrect. I guess I wasn't rigorous enough in the last part of the proof, so there was an error in it (though I'm not sure exactly where still, but presumably it has something to do with non-associativity). So sometimes quasigroup CTAK ends up being equivalent to GAK, but sometimes it produces something with imperfect isomorphs instead. Same with loop autokey. Oops.

[2025-09-07 19:08] Lymm
I see the way the proof of perfect isomorphism fails for loops now, though it's kind of subtle. The original definition of perfect isomorphism that I used involved a context element between two isomorphs, formed from the cumulative product of the elements corresponding to the PT characters between them. I see now that for a quasigroup/loop, the idea that this cumulative product can even be condensed into a single element is where the idea is flawed. Instead it has to be kept as a product, with a bunch of parentheses, because of lack of associativity.

So now the requirement for perfect isomorphism for quasigroups/loops actually looks like this:
Let `q_1, q_2, ..., q_n` be a sequence of `n` elements of `Im(p)` (the set of images of the PT mapping function), and let `a` and `b` be elements of the quasigroup/loop `Q`.
Then a quasigroup/loop autokey cipher (with left action) has perfect isomorphism if for all `n`,
```
c( q_n ( ... (q_2 (q_1 a))...) ) = c( a ) if and only if c( q_n ( ... (q_2 (q_1 b))...) ) = c( b )
```

If the set of elements of `Im(p)` associates with each other, and associates with all elements of `Q` on the right, and `Q` has the right inverse property, and the hidden subloop is normal, then this is true. This happens in practice if the set of PT mapping elements associates with each other, perhaps inside some subloop, but in the case where all elements of `Q` (or at least representatives of the cosets) are used, I think this can probably only happen if the structure is associative overall, which would make it a group.

[2025-09-07 19:10] Lymm  (edited)
Also, if we want to have a hidden state, I think this is only possible for loops, not quasigroups in general, though I am not completely sure. I would think at minimum there needs to be a consistent coset decomposition with respect to some subloop, and this doesn't even happen for all loops. There is a known condition for it, though: For all `q` in `Q` and `h` in `H`, we require `Hq = H(hq)`, for a right coset decomposition. One particular class of loops where this happens would be left Bol loops (and also Moufang loops) when the hidden subloop is cyclic. This is also satisfied if the subloop is normal.

[2025-09-07 19:13] Lymm
So basically in practice most quasigroup/loop ciphers are going to have imperfect isomorphism, except in the cases where a limited choice of PT mapping elements ends up making it equivalent to some GAK cipher.

[2025-09-07 20:54] Lymm  (edited)
Here's a specific result that I can show.

Edit: This is a long proof for an extremely weak result. See the following proof for something better and more general.

Suppose `Q` is a loop with the right inverse property and `Im(p)` is a subset of the left nucleus of `Q`. Then the resulting loop CTAK cipher has perfect isomorphism. I can prove this by induction.

[2025-09-07 20:54] Lymm
The right inverse property means that there is a right inverse map `r` such that for all `x` and `y` in `Q`, `(x y) r(y) = x`. Intuitively this means you can right multiply by some inverse element to cancel across a single parenthesis (this does not apply to multiple parentheses though).
The left nucleus of `Q` is defined as {`x` in `Q` such that `x (y z) = (x y) z` for all `y` and `z` in `Q`}. This can be thought of as the set of elements that associate on the left. `Im(p)` being a subset of the left nucleus means that we can say all the `q_i` elements in the perfect isomorphism requirement above associate on the left.
Base case:
For all `q_1`, `a` in `Q`, `q_2 (q_1 a) = (q_2 q_1) a`, by definition since `q_2` is in the left nucleus.
Induction case: Suppose for all positive integer `n`, we have
```
q_n (... (q_2 (q_1 a))...) = ((...(q_n q_(n-1)) ...) q1) a
```
Then if we left multiply by `q_(n+1)`...
```
q_(n+1) (q_n (... (q_2 (q_1 a))...))
```
By the above
```
q_(n+1) (((...(q_n q_(n-1)) ...) q1) a)
```
By left nucleus
```
(q_(n+1) ((...(q_n q_(n-1)) ...) q1)) a
```
By left nucleus (again)
```
((q_(n+1) (...(q_n q_(n-1)) ...)) q1) a
```
By left nucleus again many times (hopefully this makes sense)
```
((...((q_(n+1) q_n) q_(n-1))...) q1) a
```
This finishes the proof by induction.

[2025-09-07 20:54] Lymm
So if all the `q_i` are in the left nucleus of `Q`, then we can bring a outside of the parentheses.
So we go from
```
q_n (... (q_2 (q_1 a))...) = a
```
to
```
((...(q_n q_(n-1))...) q_1) a = a
```
Right multiply by the right inverse of `a` (assuming the loop has the right inverse property)
```
(...(q_n q_(n-1))...) q_1 = e
```
Then right multiply by `b`
```
((...(q_n q_(n-1))...) q_1) b = b
```
Then we can use the same sequence of moves in reverse, applying that all the `q_i` are in the left nucleus to end up with
```
q_n (... (q_2 (q_1 b))...) = b
```
Which completes the proof of perfect isomorphism (going from b to a is the same process by symmetry).

[2025-09-07 20:54] Lymm
This can be extended to loop autokey, if the hidden subloop `H` is also contained in the left nucleus of `Q`.
The condition becomes
```
H (q_n (... (q2 (q_1 a))...)) = H a if and only if H (q_n (... (q2 (q_1 b))...)) = H b
```
We can apply the same process as above to show that for all `h` in `H`,
```
h (q_n (... (q2 (q_1 a))...)) = ((...(h q_n) ...) q1) a
```
and the rest of the proof follows in the same way.
(Notably, if `H` is a normal subloop, then this is satisfied)

[2025-09-07 22:20] Lymm
I did not realize how weak this actually is in practice, the nucleus is often very small lol.

Another case that works to get something with perfect isomorphism is when the subloop generated by the PT mapping elements is fully associative, making it actually a group, and the set of initial states for the isomorphs is also limited to this subloop (which is the case if the cipher starts out at the identity state). But this just reduces the whole cipher to a group, so it would not be anything new.

[2025-09-08 01:41] Lymm
That was a bit of an excessive proof for something not very applicable when the subgroup case has much wider applicability and is pretty much trivial lol, sorry. The left nucleus is a group anyway, so it can't be anything new either.

[2025-09-08 04:26] Lymm
## Proof: Non-associative PT mapping elements lead to imperfect isomorphism

A short summary of the result is that if `Q` is a loop and the set of PT mapping elements `Im(p)` is non-associative with elements of `Q`, then the resulting loop CTAK cipher is not perfectly isomorphic.
For the specific condition, the requirement is that there exists some triplet of elements of `Im(p)`, which we'll call `q_1`, `q_2`, and `(q_1 q_2)^λ` (the left inverse of their product), and there is some other element `a` in `Q` such that these don't commute: `q_1 (q_2 a) ≠ (q_1 q_2) a`. The most relevant case is when Im(p) is a non-associative subloop itself, in which case it will contain this left inverse of a product of non-associating elements.

Let `L_q` be the left multiplication map by `q`. Then the perfect isomorphism property can be restated as
```
(L_(q_n) ... L_(q_2) . L_(q_1))(a) = a if and only if (L_(q_n) ... L_(q_2) . L_(q_1))(b) = b
```
Denote by `F` this composition of left multiplication maps, so that we can write this as
```
F(a) = a if and only if F(b) = b
```
`F` does not act by multiplication of a single element like it would for a group, but as an action, it's still a permutation of the elements of the loop. Now we can see that this property is saying that the fixed points of `F` are either the whole loop (meaning a repeat in the ciphertext at some distance) or the empty set (meaning different ciphertext symbols at some distance for every initial state). If `F` fixes all points of `Q`, then it acts as the identity.

[2025-09-08 04:26] Lymm
Assume for the sake of contradiction that the PT mapping elements with the property above produce a cipher with perfect isomorphism. Since we have elements `q_1`, `q_2`, and `(q_1 q_2)^λ` in `Im(p)`, we can look at the composition of their left multiplication maps:
```
F = L_(q_1) . L_(q_2) . L_((q_1 q_2)^λ)
F(x) = q_1 (q_2 ((q_1 q_2)^λ x))
```
Applying `F` to `q_1 q_2` yields:
```
F(q_1 q_2) = q_1 (q_2 ((q_1 q_2)^λ (q_1 q_2))) = q_1 q_2
```
So `q_1 q_2` is clearly a fixed point of `F`. By perfect isomorphism, this means all elements of `Q` are fixed points of `F`, and `F` acts by the identity.
So in terms of the composition we have
```
L_(q_1) . L_(q_2) . L_((q_1 q_2)^λ) = L_e
```
Applying a right composition of `L(q_1 q_2)` to this (noting that `L_(q^λ) = (L_q)^-1`) gives 
```
L_(q_1) . L_(q_2) = L_(q_1 q_2)
```
Rewriting this as an operation on the element `a` shows
```
q_1 (q_2 a) = (q_1 q_2) a
```
which is the definition of associativity, but we already assumed `q_1`, `q_2`, and `a` don't associate in the requirements, so this is a contradiction which implies that the assumption of perfect isomorphism must be false.

[2025-09-08 04:27] Lymm
It might be possible to extend this just a bit more by by allowing the elements `q_1`, `q_2`, and `(q_1 q_2)^λ` here to be compositions of elements of `Im(p)`, but I'm not certain, because the composition of the multiplication maps can't be reduced to a left multiplication by a single element. But I think it's still the case that it ends up with imperfect isomorphism, so it should still be possible to prove in this case, it just might require a slightly different approach. It should also work when using more than two elements like this, just needs something that ends up at the identity while being non-associative.

[2025-09-08 04:29] Lymm
It should also be possible to extend this to loop autokey, but I'd have to think about it more. The analogy of the fixed point idea should be something like permuting the elements within each coset without swapping any cosets around...

[2025-10-08 17:41] Lymm
We needed a summary of current progress here, since we can't make pins and stuff got buried.

This graphic shows a kind of quick summary of the space of cipher methods and which parts of it we've ruled out.
-# It looks like an eye, but this was not really intentional, at first, lol.
Essentially, we have ruled out CTAK and GCTAK, which means that if the eyes are perfectly isomorphic, they are a cipher method with a hidden state, such as GAK (group-autokey), using a non-normal hidden subgroup of a non-commutative group, or one of the generalizations of this method.

Within the GAK region we can further narrow things because the cipher seems to be transitive (as all GAK ciphers are), and if the ciphertext alphabet size is 83, there are only a few options for transitive actions on 83 points. These are: C83, D166, C41 : C83, C82 : C83 = AGL(1, 83), A83, and S83.

C83 is ruled out because it's in the CTAK region. D166 has been ruled out directly by observations of implied element orders between the main isomorphs. The two AGL-related groups have been tentatively ruled out by algebraic considerations of loops in the chaining graph, and additionally don't seem to be able to produce shared sections after a differing first character unless the initial states of all the messages are finetuned to different values to allow them to resync. This leaves A83 and S83 as the only remaining options.

This means under the assumption of perfect isomorphism and a GAK method, we have narrowed the method to what could be considered as a deck cipher, where you start with a deck of 83 cards with labels 0-82 and each PT letter causes a particular permutation of the deck, followed by drawing a card and outputting that as the ciphertext. If we allow cards other than the top card to be output in this way, where the index of the card drawn depends on the plaintext letter, this is an extension that may cover all of the rest of the perfectly isomorphic region (still need to prove that).
  📎 eye_group_ciphers_venn_diagram.png (82564 B)  https://cdn.discordapp.com/attachments/1378641548811702322/1425523576009789613/eye_group_ciphers_venn_diagram.png?ex=6a531b09&is=6a51c989&hm=9e42592813062c53ff8f50db4c1937e4812712a878882ea9371e07a534065142&
  (react: thumbsup×1 txt_nice×1)

[2025-10-08 17:43] Lymm
Of course, having 83! options for each PT letter is completely infeasible to ever bruteforce, but the good news is that it's definitely not the case that every permutation is a viable option.

Where I'm at with trying to narrow down deck cipher options:

One thing we tested early on was using the shuffle functions from the game code, as if we were shuffling a wand but these were too random, and were not able to reproduce shared sections. After that we started looking at which permutations were simpler and could still produce the shared sections.

The plaintext letters corresponding to the first trigram of each message, which are probably just numbers 1 - 9 or maybe letters A - I, need to all have permutations with the same shift and decimation, only differing in swaps. If the shift or decimation differs for any of them, shared sections after a differing first letter won't be possible, instead you'd get isomorphic but not identical sections. This was demonstrated by testing different encryption settings and seeing that shared sections consistently failed to appear when the base permutations for the first letter didn't have the same shift and decimation. Based on this, I feel like it's a reasonable assumption that all letters probably have the same base shift and decimation for compatibility, and this also helps with making the "keys" of the cipher not be excessively long.

I have fully ruled out the case where all plaintext letters have the same shift and decimation and only a single swap for each letter. More than one swap for some (or all) letters in the PT alphabet is still possible. Too many swaps makes the shared sections less likely though; I tested the average coherence length of shared sections and after about 5 swaps it drops below what we observe in the first 3 messages, so I feel like most if not all of the PT letters have 5 or fewer swaps. I've been able to recreate the distribution of gap distances pretty well using permutations with 3 or 4 swaps.
