# Another practice cipher

- category: silmä-secrets-storehouse
- channel id: 1353814989357453384
- messages: 21

---

[2025-03-24 19:38] sdlwdr
  📎 message.txt (26352 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1353815303536246974/message.txt?ex=6a529bc1&is=6a514a41&hm=dd580fe9e464b510c95d3e3199176f070048a1124ce4547bc22f0758f3deabe8&
  (react: eyeglyph_up×2)

[2025-03-24 20:41] Lymm
ASCII+32 again
  📎 sdlwdr_practice_v2_ascii32.txt (6809 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1353831068234551407/sdlwdr_practice_v2_ascii32.txt?ex=6a52aa6f&is=6a5158ef&hm=1ca9ceba460ad8f11a22b7e9cec9399a3acef05ae03720898b48746b56beb487&

[2025-03-24 20:43] Lymm
Looks like this one has a lot less isomorphs?

[2025-03-24 20:47] sdlwdr  (edited)
i would guess this one looks closer to random, but i've done zero analysis on either

[2025-03-24 20:59] Lymm
It's weird that this one has so few isomorphs compared to the other if this is more CTAK-based

[2025-03-24 21:00] sdlwdr
there's another bit of complexity to this one that kind of makes that make sense...
i'll see if i can make a v3 that preserves more isomorphs

[2025-04-05 23:06] simplesmiler  (edited)
This time there is only one letter J, huh.
Shared starts up to position 10 and fairly weak isomorphs with direct conflicts. Lots of ciphertext repeats.
Kasiski gcd(512, 92, 122, 299, 247, 424, 429, 55, 177, ...) = 1, convincingly not periodic.
Overall IoC is around 0.0128, cross-message IoC from position 10 to 200 is a bit higher at 0.0167 with no aligned repeats to attribute it to (UPD: actually there are some aligned repeats, longest being `A*g<\g*`, `>)(FZ`, `TE=<#`, and many shorter ones).
  📎 image.png (76328 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1358201178927923281/image.png?ex=6a52be6b&is=6a516ceb&hm=22c1878a60f4a030d8974d91f4470ae04d29ddd391252f44dd6af72fe3c3e247&

[2025-04-05 23:22] simplesmiler  (edited)
Periodic IoC has high values around 42 and 84.

[2025-04-05 23:32] simplesmiler
  📎 image.png (41396 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1358207774269505617/image.png?ex=6a52c48f&is=6a51730f&hm=7340997004fe89f7adac3510d6458f36577d181cedf53a8f0cc56db97eae989e&

[2025-04-24 14:55] simplesmiler
Tallying up distances between positions of the same n-gram, we find them bunching around multiples of 85/2. The effect appears to be a bit more pronounced (higher peak-to-valley ratio) when we only count distances within the same message vs when we only count distances between occurrences in different messages.
  📎 image.png (57885 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364962918692814898/image.png?ex=6a52f407&is=6a51a287&hm=b1361de91a94fd9e1c6c9693e364b3fddc8fe9df9a1bb777b2729fe92559c969&
  📎 image.png (58689 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364962919145541783/image.png?ex=6a52f407&is=6a51a287&hm=c51b8208bd90a3c299084c97bf2d85c56160ba5445ec07d8e56dcafbd927198c&

[2025-04-24 15:14] simplesmiler  (edited)
Tallying up letter occurrences at positions mod 42, it looks like every letter has a preferred range of positions mod 42 it likes to occur around. This can be seen more clearly if letters are ordered by the "mean position mod 42".
  📎 image.png (129049 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364967813193924668/image.png?ex=6a52f896&is=6a51a716&hm=425e40b86c72387f0d455fa48baee210c42c4a9022eb080435b5edf616f0a19b&
  📎 image.png (126169 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364967813885726801/image.png?ex=6a52f896&is=6a51a716&hm=d1f4e12543df3cb16e4ff14c0fad6a64ba421e4c0f1c5203d8db41d37cc83db5&

[2025-04-24 15:25] simplesmiler  (edited)
Plotting letters (ordered as above) vs their positions (red lines are mod 42), looks like messages start synchronized, but very slowly drift apart. E.g. message 3 appears to pull ahead, while message 6 appears to lag behind (or the opposite, depending on how you look at it).
  📎 image.png (870903 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364970427671384154/image.png?ex=6a52fb05&is=6a51a985&hm=48192a280305acd2836bafa3a2138ddf7c5092f87a177052b4ddc52b1e2e6242&
  📎 image.png (208386 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364970428208250930/image.png?ex=6a52fb06&is=6a51a986&hm=584c1c8058602e69e456e62a22a9ae6617cef75b31cc1a148b25612688feda7d&
  📎 image.png (185791 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364970428824682628/image.png?ex=6a52fb06&is=6a51a986&hm=f010e67b1672dd4ef9a404b6dfed229e76cd120ab4fa97db583d7bc470e19cf2&

[2025-04-24 15:33] simplesmiler  (edited)
Message 10 is interesting, because it's the only one that has letter J (code 42 at position 91), and it appears to "change direction" exactly at the position of this letter J.
  📎 image.png (191606 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1364972465654071427/image.png?ex=6a52fceb&is=6a51ab6b&hm=d1bd721f0a319b0ea5ba58426c1b18835bb51175d421b082cc8ae6fb2d0d1917&
  (react: txt_nice×1)

[2025-04-30 14:00] simplesmiler  (Reply)
Given this is the only section that moves in the opposite direction, it is helpful to ignore it in further statistical analysis.

[2025-04-30 14:50] simplesmiler  (Reply)  (edited)
Looking at standard deviations of position mod 42 for every letter (i.e. how wide the range of positions it likes to appear at), there appear to be two separate clusters of letters. This becomes especially apparent if we plot them against total letter frequencies.
  📎 image.png (34911 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1367135953168371844/image.png?ex=6a52f2d3&is=6a51a153&hm=e8ea00c8a2a059813611725fcb2d70fe04bd11cd134237f9f591a2ab3c9225ae&
  📎 image.png (77920 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1367135953482809537/image.png?ex=6a52f2d3&is=6a51a153&hm=d81e5e09a0eedd51d4a02392463939fd816bf4f9e142dfc5d3ce9c655de32bc5&
  📎 image.png (85794 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1367135953885331517/image.png?ex=6a52f2d3&is=6a51a153&hm=3d29c08c665c7c1ca21dacdf7058991c2998755ad2a3cb6b45d1c67a6663041f&

[2025-04-30 14:59] simplesmiler  (edited)
I want to postpone using the meta-knowledge from [the previous cipher](https://discord.com/channels/453998283174576133/1353799556076146708) as much as possible, but I will note that ||the clusters exactly match the cycles found there. The internal order of the cycles also seems to very convincingly correlate with the order inferred from statistics here, but obviously not exactly because statistics is noisy.||
  📎 SPOILER_image.png (42973 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1367138286606356602/SPOILER_image.png?ex=6a52f4ff&is=6a51a37f&hm=b83bf7a776d62829e4b0507574728b30186421994ede9dbce969589d84cd5ae0&
  📎 SPOILER_image.png (43733 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1367138286975582389/SPOILER_image.png?ex=6a52f4ff&is=6a51a37f&hm=57d161c8fa483f4c20e521d757f2c1bce3dacba8105bf4563bdca4acd3962867&

[2025-05-09 17:06] simplesmiler  (edited)
Using the inferred orders within the clusters (even though they are fuzzy), we can find probable plaintext repeats by finding long sequences that share the same "pattern of cluster belonging" and looking at alphabetic distances between them.

Here are 4 fragments with pattern `101101111001111110011`:
```
A1. #L:<YA#%12W^T>e_CLmF0
A2. C"O4kiF>ePXZB13B>R~A4
A3. Q=[TjNf3>nkA5#Q#CKIeF
A4. hrF[=BQ#>)(Fl%1h&*9d[
```
Looking at distances between each pair we can speculatively say that A1, A2 and A4 are likely to at least partially share plaintext (A4 seems to have slightly different beginning than A1 and A2).
  📎 image.png (146059 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370431837628928090/image.png?ex=6a5312db&is=6a51c15b&hm=3e831ed1352c0fa9ee8ae3d23c5ca2252b4589a065cadee94e85a32d93199aed&

[2025-05-09 17:12] simplesmiler
Another likely triplet:
```
    010110101100111101100111101
B1. (iX3BqG8oQX]3d1O~#_U7Cc0cj>
B2. ":p45]38c&m;4F[e;AF2bVT_TPG
B3. kZLa&@-"+<Ir.Si:'d4D!#.o.=g
```
  📎 image.png (91647 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370433151360438402/image.png?ex=6a531414&is=6a51c294&hm=422dde32153138741aaeed42981895dd11d34177fff118921336aed3788c0a6d&

[2025-05-09 17:26] simplesmiler  (edited)
And the longest pairs:
```
    1010111100110100111110011001010111
C1. i*BjA+45*pC&H3nqel1O1/Da0)qM$hrdAo
C2. 0?1n[45[?6+ZmB'jSCc0cjYd#`\ZkT7Gl%

    1011101001111001010110101111100110
D1. SP^1F`,kpV.G5IR+Ic6o0?[/fN[e1U'dh$
D2. l\<ZB*12W^,VMLbObaD+.RG@[S-GVDm_c6

    01011001111011001111010111010010
E1. @-"+<Ir.Si:'d4D!#.o.=gjS&^*dbnC*
E2. KC`AePXZaFMpc.?]41O1/TE+N0US2YQ=

    1100111101010110110011100101011
F1. _hrj#_hQKC~#j4&H:%7WOcd(p^*>?[T
F2. g#j!AogN7SP^ES-R%:W@Bfepr<rV9ai
```
  📎 image.png (68762 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370436823515529286/image.png?ex=6a531780&is=6a51c600&hm=0baa794f3c83855e8d20c950202be40bb388c0147e297a4c59e5e4e04491331b&
  📎 image.png (63159 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370436823825911968/image.png?ex=6a531780&is=6a51c600&hm=2f6f55c00f9d1ba3a5d32ec8bda086a3c52a07300f5c08b6cdac2ccfcb9b4cee&
  📎 image.png (54662 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370436824115445770/image.png?ex=6a531780&is=6a51c600&hm=c4339b5adf114827480a72ac4ac3aecf8c39959bbd40e3140a8774b7684e0498&
  📎 image.png (60177 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370436824375361616/image.png?ex=6a531780&is=6a51c600&hm=75e5646efc36b3703ed94c39110c27f4b1db81a703d32d13b1be7ad0faa267d8&
  (react: txt_nice×1)

[2025-05-09 23:45] simplesmiler
Peeking into how these distances look under almost certainly correct order (meta-knowledge), and I'm not sure how one would make the jump from fuzzy order to correct order. Perhaps knowing the entire mechanism could eventually help. So I think I will have to continue with the meta-knowledge, and maybe then circle back.

With meta-knowledge (and spoiler images) we find that ||even under the correct alphabet the distances are not constant (sorta expected because CT fragments were not isomorphic). But notably they appear to change only by ±1.|| This reads to me as ||drift that only happens in one direction, i.e. that two cipher states, when encrypting a letter of the same plaintext, either drift in parallel (both drift or both don't drift), causing distance to be preserved, or one drifts and the other does not, causing distance to increase or decrease by 1.|| With meta-knowledge and this property in mind, one could easily find much shorter likely instances of plaintext repeats.
  📎 SPOILER_image.png (139761 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370532171499962379/SPOILER_image.png?ex=6a52c78c&is=6a51760c&hm=109048d901e86c89122d02d441e71e04f40a0f3f1f7cd04a9a074fb5d60e445a&
  📎 SPOILER_image.png (129864 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370532171818991656/SPOILER_image.png?ex=6a52c78d&is=6a51760d&hm=d9500f3e9c3ba20ce0fa8b20168731d1b8293fba26f056797bb1c89da245eac6&
  📎 SPOILER_image.png (46201 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370532172104073366/SPOILER_image.png?ex=6a52c78d&is=6a51760d&hm=266411b699ae97a090b6ee91c83cffdf2f92625906c78bd0d99a0931351bcaae&
  📎 SPOILER_image.png (46398 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370532172481429625/SPOILER_image.png?ex=6a52c78d&is=6a51760d&hm=5bdd953a9ecfa1f8e74f8b5d3271527bcff57486e7b89dd814facc4d8ec5c84b&
  📎 SPOILER_image.png (47846 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370532172737544222/SPOILER_image.png?ex=6a52c78d&is=6a51760d&hm=35186fe5aa3aaccaa6b0f370d75af5279e03f860c1d99250fb1b9b6a455d188e&
  📎 SPOILER_image.png (58204 B)  https://cdn.discordapp.com/attachments/1353814989357453384/1370532172988944434/SPOILER_image.png?ex=6a52c78d&is=6a51760d&hm=7eb2c210b0de741d2687bf68768393a92cbcab9b651e6e9a9a94d27abc69291a&

[2025-05-10 00:26] sdlwdr  (Reply)
So, more or less solved/solvable given meta-knowledge? I’m curious to see how you do on the third one, it’s a bit more unique
