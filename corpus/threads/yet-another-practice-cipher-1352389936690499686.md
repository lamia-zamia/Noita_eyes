# Yet Another Practice Cipher

- category: silmä-secrets-storehouse
- channel id: 1352389936690499686
- messages: 5

---

[2025-03-20 21:14] Lymm
Another demo cipher
Format here is ASCII+33
Each line is a separate message.
There are a lot of isomorphs here, and they should help with figuring out the message structure.
```
C\6\:a!s7GDmiV_D["qh0<6[<R898I8V2F2#2
C\6\:a!3m%T]f3+=2]JEaVFh5gAHYh0ISrHj)&Jo0]0g0
h0<6[<RT=(=9NrH&+&D/2YF2F\LMC\C]CDmrm!m
h0<6[<RbXPE-]bD2T-Q=(4IL'LqV<4Hi)iIpK\6\-\
.:6.64HJ(sD#>Df9X!XIb`HjZfcRl4Kh*RpRM>s>;ZGD1D5DHd&dTd
.:6.64HJnS+/2enZ_t2[A%lP&+*'L%?qKq^e]%o<p`Fp=SDSJS
.:6.64HJnS+/2enZ_t2[A%lP&+*'L%?qKq^e]\[.Ytl%H=Bc^i#hWV^s@,Pr\,R_Zo\'V7Xt971glp9<RFOHQF@.i!Qk
```
  (react: eyeglyph_up×1)

[2025-03-20 21:14] Lymm
A little more information about this (spoilered in steps in case anyone wants to try to solve it for practice)
||This is a group-based method that's not just group CTAK. Group-based methods are known to produce isomorphs, but are not chainable in general.||
||Instead, I'm using one of Smiler's ideas, using a group action of a larger group on a smaller set.||
||In this case the set is size 84, and since not every CT symbol is used every time, this can plausibly give ciphertexts using 83/84 characters.||
||The group being used is everyone's favorite group of size 168.||
||The action is on pairs of elements of this group. The pairs are specifically chosen such that any of the plaintext mapping elements does not fix any of the pairs. This guarantees the no doubles property. Finding the existence of a partition of the group into pairs that satisfy this condition for a set of plaintext letter mappings is easy, but finding all of them is computationally intractable as far as I can tell. An ordering also needs to be chosen for the pairs, to act as the ciphertext symbol indices. This is like... 84! * 168! / 2^84 different options.||
||Since the original group is simple, meaning it has no normal subgroups, this implies that there are no nontrivial quotient groups. What this means for the action on pairs here is that the group elements do not map pairs to pairs exactly, instead sometimes the two elements of the pair will get mapped to different pairs. This causes an internal cipher state that makes decryption more difficult and potentially non-unique, though in practice the possible decryptions will only differ in what appear to be small typos which make it clear what the correct option was.||
||The plaintext chosen has a lot of repeated words, and I chose alphabet mappings specifically to produce more isomorphs in the repeated words. It should be possible to determine some of the word boundaries from the isomorph structure alone, which I hope is also true of the eyes.||

[2025-03-20 21:14] Lymm
This is currently unsolved, with no known way to attack it even when the mechanism is known.

[2025-03-20 21:57] simplesmiler
I do have some progress on this one (I used the hints and had follow up discussion with Lymm), but I am not able to concisely present it just yet. I will attempt to do so after I finish some software, unless somebody beats me to it.

[2025-03-28 15:56] Lemons
Wish I was smart enough to even attempt to solve this. Really interesting to me though that there is a gap with an unusually high number just like the eyes. But the most common gap is 1 in this case, rather than 3. Wonder why that is?
