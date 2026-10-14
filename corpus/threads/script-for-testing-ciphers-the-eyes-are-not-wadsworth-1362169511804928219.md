# Script for Testing Ciphers / The Eyes are not Wadsworth

- category: silmä-secrets-storehouse
- channel id: 1362169511804928219
- messages: 4

---

[2025-04-16 21:55] Naugam  (edited)
I wrote a small script that generates random messages from English words of the same length as the eyes, and calculates the distribution of various metrics (in this case, the number of repetitions at different distances). It then applies the selected cipher (in this case Wadsworth, following the implementation from the paper https://eprint.iacr.org/2020/1492.pdf) and compares the resulting statistics with the eyes in real time.

Results for Wadsworth: As you can see, there are quite a few significant differences
  📎 cipher_hist.py (7638 B)  https://cdn.discordapp.com/attachments/1362169511804928219/1362169512186871850/cipher_hist.py?ex=6a52adb7&is=6a515c37&hm=af800ef6f3c14857acc5885295d561cbc1f16737623793b67d45623838b1a9f1&
  📎 capture.png (119581 B)  https://cdn.discordapp.com/attachments/1362169511804928219/1362169719934812211/capture.png?ex=6a52ade9&is=6a515c69&hm=fac61b696b995a6aebe1fffedd47a148de5967e02af2c5eb64a8d2ef1fbc090f&
  (react: eyeglyph_up×2)

[2025-04-16 21:56] Naugam
I think this analysis can yield meaningful results if we can find at least one cipher that matches the repetition statistics. I would appreciate hearing your thoughts on the feasibility/correctness of this approach, and your suggestions for what else we could test

[2025-04-17 06:48] sirreldar
i implemented the attack described in that same paper and didnt get any notable results on the eye data.

I like the idea of analyzing statistics of ciphertext though. Thats the basis of the full attack from that paper. If we can find a cipher that produces ciphertext with similar characteristics, we might be able to narrow down even more what we are working with

[2025-05-14 05:17] TypicalJava
I've looked at similar, and your results line up pretty much same as what I was finding. I was looking at repetitions, such a X . . . ( X + n) ; instead of just X . . . X;  The blue line is the average of all eyes from n = 0 to 81; and I also show the max/min (with an without the default condition. But I didnt find any signifcant info that isnt known. Obviously 1 gaps not present, and 4 gaps is very high, 26 occurrence vs an expected 11. 37 seemed interesting, but actually there are some present, its just calculating the smallest gap size (still low I forget maybe like 3 or so occurances). The other spikes I didn't find too outrageous, and I didnt see any connections.
  📎 image.png (236282 B)  https://cdn.discordapp.com/attachments/1362169511804928219/1372065310709911572/image.png?ex=6a531565&is=6a51c3e5&hm=0ed212e980c31496ffb05870ffd894d3316b4f4e9607498253774bc404d95b96&
  (react: thumbsup×1)
