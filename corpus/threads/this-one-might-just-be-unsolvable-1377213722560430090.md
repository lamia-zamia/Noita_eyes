# This one might just be unsolvable

- category: silmä-secrets-storehouse
- channel id: 1377213722560430090
- messages: 3

---

[2025-05-28 10:15] Lymm
```
BmX5OI8#Pg#I.B8r0J;l; Nh%rG6025LiBrkR^GE)_lZ\Xgd]&Z]g]6WZAN63?6a?aTW;!r3B3l9ipa&Y@H.'dfT(0,Ca#Fg$U$Ca\'n
BmX5OI8#Pg#I.B8r7iPipa&(<A^rm79\UdgZIGYL?eO,4Th&IV:/1)&1:1Hn&9MH=iH$i$cn#N+=!=hmhNl@bpg3eB-O>Oi@%$hFD2D@%!e
DChC$k@FkTHJG$i:CVrL>r2>2O"[?5]l5[o6qkT>9qDAM:El2EM5i=Ai]A]?^SBm"!p]S9.C,%fLbg&YEdrE&$*`5!a
Q,;c@7[k619!O]9/49jHjMK)XSdjSAjAg7X<QN)?K *lIC;f:4oQrSr&,IGiH&Pd=3dN3NKr:9MIjpmH0iUH:'.B?mHOa0HhD6]
Y`F3/(B7mb>=,\V\ZE.$`H)kJM">Q*[e[M"7_OV&M %m%=o"r"?.3Ua[LkL.3h![945'G!pI;Y1;proWS[j>-D)#
3?Ja^"6 #_L)iIm9H'H=FD`^-Rq8qS\hVA"QYQ\h ^b#QOF(F<q$#gE_Sp!B!gE/`]%WmX2*]^S-OY-^9mSY7gWm5n!n
>"8.YK"mg`m/`/:h'K9Y9:e&e"[("P81_X#4A*5o!i=BM!Bf!f'og?6U-pJXm7@O8j6?gi?jN,6i/49$FkY>TlD[CDe_$-_DF5kJ
BmXA#6&<RWX&V@q+eHL5&V[a_F$X#TV8>=4-mecQ9liB$MTHE#G#"Mk\bm&K9*)qe"q*=FB\D>Ao4l21loiS!8@ dTCX2RU\IB<,S?@h(HE*E?@:M
```

This cipher achieves all my worst nightmares while still having perfect isomorphism and having not that complex of an underlying state. Good luck. I might provide more ciphertext later but I doubt it will help anyway.

However if you can find a method to solve this, then the eyes will probably be easy.
  (react: eyeglyph_up×2)

[2025-05-28 22:57] Lymm
This is the strongest isomorphic section, but it doesn't seem like it forms any cycles.
```
l Z \ X g d ] & Z ] g ] 6 W Z A N 6 3 ? 6 a ? a T W ; ! r 3 B 3 l 
h & I V : / 1 ) & 1 : 1 H n & 9 M H = i H $ i $ c n # N + = ! = h 
```

This group has = as the second symbol in several different states, which is kind of interesting. I guess if you tried to do the usual graph chaining, this wouldn't really make sense. 6ia3d seems to make a cycle...
```
6 3 ? 6 a ? a 
H = i H $ i $ 
r L > r 2 > 2 
i = A i ] A ] 
S d j S A j A 
d = 3 d N 3 N 
m g ` m / ` / 
B M ! B f ! f 
```

This group seems to have a lot of cycles, so maybe it's more useful?
```
C a # F g $ U $ C a 
@ % $ h F D 2 D @ % 
M " > Q * [ e [ M " 
. 3 U a [ L k L . 3 
\ h V A " Q Y Q \ h 
g E _ S p ! B ! g E 
? @ h ( H E * E ? @
```

[2025-05-28 22:59] Lymm
Here's the data in numeric form, so you can check out the isomorphs on the isomorph viewer site
  📎 maybeunsolvablenumbers.txt (2281 B)  https://cdn.discordapp.com/attachments/1377213722560430090/1377405903304785960/maybeunsolvablenumbers.txt?ex=6a52bcb6&is=6a516b36&hm=06494579b17e053a91e8ffec21f3c3204a724daf1aea3b4b69cbef5aa49f673f&
