# Practice Cipher for a known-plaintext attack on a large group GAK

- category: silmä-secrets-storehouse
- channel id: 1522526192400470056
- messages: 61

---

[2026-07-03 09:55] Torben  (edited)
Hi, here is a script @Lymm created to generate deck ciphers (https://discord.com/channels/453998283174576133/817530812454010910/1441610628665184386). The goal here is using the known information of plaintext, group (S83), CT alphabet, and base permutation to reverse what the swaps are. I've started with a lower number of swaps and increased it in difficulty.
  📎 3_swap_ct.txt (2487 B)  https://cdn.discordapp.com/attachments/1522526192400470056/1522526192803250277/3_swap_ct.txt?ex=6a52adc3&is=6a515c43&hm=a9b8b3815d8c5bf3f67bffa25822e0a63befbf9680968c6ebf9f0422fa116512&
  📎 2_swap_ct.txt (2487 B)  https://cdn.discordapp.com/attachments/1522526192400470056/1522526193100918864/2_swap_ct.txt?ex=6a52adc3&is=6a515c43&hm=6ba8c48d86b0b7a6fc71fb12a519ced138680126659eccda9b80ecb69c5d6c55&
  📎 1_swap_ct.txt (2487 B)  https://cdn.discordapp.com/attachments/1522526192400470056/1522526193365155860/1_swap_ct.txt?ex=6a52adc3&is=6a515c43&hm=c30328ded31d28912bd9a2b7436ad035d3d3643aa90c4bbcce90837d4dc78901&
  📎 test_cipher.py (8603 B)  https://cdn.discordapp.com/attachments/1522526192400470056/1522526193658626120/test_cipher.py?ex=6a52adc3&is=6a515c43&hm=f7658c14a92f2e873255856c807c0ddbd478f6947c47e516a715c433139aa246&

[2026-07-03 09:56] Torben  (edited)
@Yexrob if you can figure out something by throwing tokens at this it would be cool. It might be worth giving it more math context about GAK but idk

[2026-07-03 12:55] Yexrob  (edited)
I think your test_cipher.py file is incomplete -- it ends in "(54 lines left)"

Edit: nevermind, I just had to click the button to expand out the whole file.

[2026-07-03 12:55] Tuska
I tried to give that to fable, it seemed to produce solver

[2026-07-03 17:14] Lymm
Seemed to? Can you share it?

[2026-07-03 17:23] Tuska
https://pastebin.com/xgYkNQXu
  [embed] """The three practice files (1/2/3_swap_ct.txt) encrypt the SAME kn...
  Pastebin.com is the number one paste tool since 2002. Pastebin is a website where you can store text online for a set period of time.

[2026-07-03 17:23] Tuska
but that requires known PT

[2026-07-03 17:23] Tuska
I left fable to crunch to make solver that works without pt

[2026-07-03 17:25] Tuska
oh right, that py just drives rust solver, that's another:

[2026-07-03 17:26] Tuska
https://pastebin.com/z9jwG8zS
  [embed] // Known-plaintext attack on Lymm's deck cipher (silmä-cryptograph...
  Pastebin.com is the number one paste tool since 2002. Pastebin is a website where you can store text online for a set period of time.

[2026-07-03 17:51] Yexrob
I haven't sent mine working on this yet -- my prior run is still ongoing, and I'm doing some other stuff at the moment. I will try this out, though I'm a bit worried about the way to phrase it.

Right now, it's "solving a puzzle", but directly asking it to "develop an attack" seems likely to run into the restrictions (which I've had happen on occasion).

[2026-07-03 18:53] Yexrob
The moment I had it read Lymm's python script:
```
● Fable 5's safeguards flagged this message. The safeguards are intentionally broad right now and may flag safe and routine coding, cybersecurity, or biology work. These 
  measures let us bring you Mythos-level capabilities sooner, and we're working to refine them. Switched to Opus 4.8. Send feedback with /feedback or learn more:
```

[2026-07-03 20:34] Yexrob
I've got it chugging away.
  (react: heart×1)

[2026-07-03 21:04] Yexrob
https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/research/handoff/gak-swap-recovery/README.md

[2026-07-03 21:04] Yexrob
That's what it's working on.

[2026-07-03 21:06] Yexrob
Just so it's clear: all of this stuff is greek to me. I don't have the time to really learn it, which also means I certainly can't prompt the AI in any intelligent way, or know if it's going off-track.

[2026-07-03 21:08] Yexrob
So, @Torben or @Lymm  -- if you have a moment, please take a look and let me know if this seems to align with what you guys want.

[2026-07-03 21:57] Torben
I’m currently moving, so might take a little while for me to find the time, but thank you!

[2026-07-03 22:11] Yexrob
Good luck. It's exhausting -- just moved myself, still working on getting stuff set up at the new place.
  (react: heart×1)

[2026-07-04 01:16] Yexrob
Status update:
```
Where this leaves the handoff: ns=1 and ns=2 vendored keys recovered with exact 2439/2439 re-encryption behind passing controls and clean nulls; ns=3 is a documented measured frontier (seven bounded attempts with numbers in SWAP-RECOVERY-RESULTS.md, ranked next levers, CLI refuses rather than emits). The two top-ranked levers — generalized channelling across all consecutive events, and R-read deduction beyond message starts — are both rated high-confidence in the note.

The fork to decide next (your call, given codex usage today — it burned one full limit window on this): pursue the ns=3 levers now, move on to Task 03 (generality/shareability: num_swaps inference, larger-n/knobs, JSON + Python-dict output), or stop here and PR the branch — Task 02 as landed is already a coherent, deliverable response to Lymm's request.

✻ Sautéed for 1m 10s

❯ Continue on. I'm happy to keep burning my codex usage.

Continuing. The right next rung is closing ns=3 — it's Task 02's own acceptance ladder, and the results note already ranks the two high-confidence levers (generalized channelling across all consecutive events; R-read deduction beyond message starts). The diagnosis is measured and cross-confirmed, so no new design consult is needed — I'll resume the implementer session, which still holds the context of the seven failed scratch attempts beyond what the note records.
```

[2026-07-04 01:17] Yexrob
https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/research/data/practice-puzzles/deck-swap/SWAP-RECOVERY-RESULTS.md

[2026-07-04 01:22] Yexrob
So, currently able to solve the 1 swap and 2 swaps. Not the 3 swaps, but it's working on that.

For what it's worth, the thing it came up with (before this thread) to try and solve the 2nd practice puzzle in the other channel has still been running on my laptop for like 8 hours.

[2026-07-04 10:16] Torben
Thank you I’ll have a look through it as soon as I can

[2026-07-04 12:43] Tuska
My version seems to solve the 3 swaps fairly quickly. Then the no-pt version solves 1-swaps, but only has partial success with 2-swaps

[2026-07-04 12:55] Tuska
fable says that 2-swaps is not reliable to recover without pt

[2026-07-04 13:19] Torben
Can you get it to generate a method for solving what swaps are what?

[2026-07-04 13:37] Tuska
  📎 method.txt (7329 B)  https://cdn.discordapp.com/attachments/1522526192400470056/1522944429181112344/method.txt?ex=6a52e1c6&is=6a519046&hm=8d4abfcc3404e6ce349c48a493b75680e9c19df1a7c865ef76090e40a3dc5b1b&

[2026-07-04 13:55] Yexrob
Here's where I'm at: https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/research/handoff/gak-swap-recovery/04-ns3-conflict-learning-followup.md

Btw, Tuska, are you consistently getting Fable? Cause this work keeps triggering the safety mechanism and it keeps doing the opus fallback.
I still have codex doing most of the implementation (because codex usage ends up being free for me right now), with Fable just directing -- but half the time when Fable decides to read the reports that Codex writes, it switches.

[2026-07-04 13:56] Tuska
yeah it triggers opus fallback every second message

[2026-07-04 16:40] Yexrob  (edited)
Tuska: any chance you can push up your repo?
We could have our agents steal ideas from each other that way.

[2026-07-04 16:40] Yexrob
(I assume you have a git repo for your work, right?)

[2026-07-05 08:30] Tuska
It's just VM with claude having yolo access, but sure I can push it somewhere

[2026-07-05 08:55] Lymm  (Reply)
This one at least seems more coherent and readable than the other one, but the claims made are still a bit extraordinary

[2026-07-05 09:37] Tuska
Unfortunately I have no idea about its claims. It's still ai slop.

[2026-07-05 17:48] Tuska
  📎 2-swap.md (11146 B)  https://cdn.discordapp.com/attachments/1522526192400470056/1523369900465459290/2-swap.md?ex=6a531c87&is=6a51cb07&hm=76930386e3d947034a25d8090388160af23e35db24f90c4154c6df557fc63c5f&

[2026-07-06 10:39] Torben
Thank you guys for giving it a shot, I don’t quite understand what the AI is saying, but I think I got the same conclusions. I’ll try to devise some hybrid attack when I get time

[2026-07-06 13:28] Yexrob  (edited)
I managed to make some real progress on puzzle number two from that other channel, cribless.

First, it got a completely scrambled text back that clearly had the structure -- meaning, I could see that it _was_ the solution with each "word" being the correct length (unfortunately including punctuation as letters), and from there it was able to mostly decode it -- it got a slightly scrambled, but still readable result.

I'm still working on it.

I had to completely swap over to using codex fully, because even claude Opus refused to work on this -- it seemed to think I was violating Anthropic's ToS.

[2026-07-06 13:34] Yexrob
Scrambled version:
```
mEiBd bA EelbB Aiyfan mPmlay xbka eEya facEna lxa daezybB Aiyfan mPmlayU Xl xbm faaA miggamlad lxbl lxa naeEAmlnielad pnElEyXAdEyGinEhabA oEnd cEn fAzAaf yzgxl fa naBblad lE 
lxa pnElEyXAdEyGinEhabA oEnd cEn fAaofA Lbmad EA lxzmB mEya xbka mhaeiBblad lxbl pnElEyXAdEyGinEhabAm imad bA EelbB Aiyfan mPmlayB lxEigx lxa akzdaAea mihhEnlzAg lxzm zm mBzy
A
```

Then, the _mostly_ decoded version:
```
SOULD AN OCTAL NUMBER SQSTEM HAVE COME BEFORE THE DECIMAL NUMBER SQSTEMZ YT HAS BEEN SUGGESTED THAT THE RECONSTRUCTED WROTOMYNDOMJUROPEAN KORD FOR BNINEB MIGHT BE RELATED T
O THE WR...
```

And the reason it looks messed up:
```
- It is not a clean final decode. The current `substfinish` scorer maps every
  non-space symbol to `A..Z`, so punctuation, hyphens, quotes, and sentence
  boundary marks are forced into letters. That explains artifacts such as
  `SQSTEMZ` and `WROTOMYNDOMJUROPEAN`.
```

[2026-07-06 13:36] Yexrob  (edited)
My mostly free usage of AI will be coming to an end soon-ish.
I used the equivalent of over $5,000 in inference on my pile of slop, for what it's worth, though it didn't cost me personally anywhere near that.

[2026-07-06 17:08] Yexrob  (edited)
@Lymm @Torben Last call if you want something else from me. My whole bucket of slop is pushed at https://github.com/hansborr/noita-eye-puzzle-scratchpad

I do still have it chugging away trying to make more progress, but I don't know how useful that is right now.

For a long time, I deliberately did not steer the AI or give it hints and things, which made development much slower and worse than it would have been otherwise -- but I wanted to see if it would solve some of the stuff on it's own. It did not.

However, such hints may be useful for developing the kind of tooling that you guys want.

I'm happy to feed whatever you guys want to this, but it'll probably need to be gpt 5.5 doing all the stuff, not opus/fable -- cause I'm a bit worried about getting my anthropic account banned.
  (react: heart×1)

[2026-07-06 17:39] Lymm
It's hard to validate a lot of its outputs already. I feel like that is one of the main issues with using AI for this kind of exploration, it produces a ton of text, with some parts good and some parts bad, and then a lot of time is wasted just reading through it and trying to decide which parts are worthwhile.

Like for example it gets really caught up on the directions of the eyes not being possible to confirm because it thinks the primary source is some image showing how the base 5 digits map to directions, but doesn't seem to realize the eye images are hardcoded in the function that draws the eyes and can be extracted directly from there and confirmed that the directions visible in game are exactly the same as the base 5 values are when the eye data is extracted from the raw hex values. Of course you could map them to different values and get a substitution of the ciphertext, but that doesn't really make any difference here.

It also gets caught up on the reading order possibly being one of the other equivalent-up-to-substitution ones that still uses 83 symbols but in a non-contiguous range when it really doesn't matter, and also acts like the contiguity was something we used as a criterion for deciding the reading was valid, and then says we used circular reasoning, when it was really something that just came up in the process of testing reading orders and stuck out as significant, and the other statistically significant properties downstream of this, like isomorphs, are why we have stuck with this reading order. But I guess it doesn't matter that much.

[2026-07-06 17:39] Lymm
Also some of the conclusions don't make sense, like saying dihedral could still be possible because the proof against it is weak, while saying AGL is strongly ruled out when the proof it used did not cover the case of arbitrary substitutions on top of it (while the dihedral proof did). Also dihedral is a special case of a subgroup of AGL, so strongly ruling out AGL automatically rules out dihedral anyway.

For the GAK specific stuff, one thing that I consider a bit of an issue is that these have been taking the base permutation as known, but we don't actually know the base permutation.

It's nice to see the AI confirm that GAK is still a viable candidate, and that my proofs appear to be correct, but I didn't need AI to tell me that, and that doesn't really get us anywhere.

One thing I found interesting was the steam forum thread it dug up. I had not seen that one before, though I saw that Smiler did and explained some of the recent progress there, which was cool to see. It was interesting to see someone independently came to the idea of applying swaps on top of a standard vigenere CTAK cipher.

There were a couple of things the AI kept bringing up that were just dumb, like saying Pyry was a Nolla dev (???)

One thing I do agree with the AI on that was misleading in one of the progress docs is that it says the eyes have ~83 internal states. This is old, hopeful when we thought maybe it could still be some custom Alberti cipher. Current theories now imply they have ~83! internal states :Hamisad:

[2026-07-06 18:24] Torben
I think that while this didn’t figure out a general solution, I am happy we tried this. I still don’t have a desk or internet connection at my home, so I’ll sift through the useful parts when I get that (lol).

[2026-07-06 18:29] Lymm
I still need to look into the code that was used for these, so far I've only read the summaries (at least the parts of them that are readable)

[2026-07-06 18:30] Torben
I also know that we don’t have the base permutation for the eyes. But even then, I believe (have no proof) that a large number of swaps makes the ciphermechanism impossible to determine from only PT and CT; even if we have an infinite length PT and CT.

[2026-07-06 18:34] Lymm
At least the number of swaps is (apparently) low.
-# Though admittedly I only have evidence the number of swaps is low in the few characters of PT that differ between the messages near the beginning

[2026-07-06 18:59] Yexrob  (edited)
> "There were a couple of things the AI kept bringing up that were just dumb, like saying Pyry was a Nolla dev (???)"

Oh yeah, it gets really weird sometimes.

[2026-07-06 19:03] Yexrob  (edited)
I've still got it working, it's currently trying to write a unified summary for you (not in response to what you said -- it was already on the plan to make that).

Hopefully that will be more readable and concise.

[2026-07-06 19:05] Yexrob
`I still need to look into the code that was used for these` -- do you guys have a preference for what language you want? I am assuming python. I unfortunately went with rust early on while I was working on this.

[2026-07-06 19:07] Torben
i am comfortable with c++ and python, so anything in that region is fine for me:)

[2026-07-06 19:08] Torben  (Reply)
yeah it's hopefully low enough

[2026-07-06 19:13] Lymm
Python is my native language, but I understand why you wanted to use Rust 
Honestly even a pseudocode explanation of the algorithm would be useful

[2026-07-06 19:15] Yexrob  (edited)
Which algorithm? Cause there's a lot of stuff all over.
(sorry, I know this is an annoying question)

You don't need to go digging directly to find the specific code you're interested in -- if you just explain what you want, I can feed that to the AI and get it for you (which will also point to the relevant source code).

[2026-07-06 19:17] Yexrob
Here's the summary I mentioned: https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/research/findings/eyes-structural-summary.md

[2026-07-06 19:37] Lymm
Oh yeah forgot about that lol
Anyway, for *transitive* permutation groups GAP and OEIS don't go up to 83, but for *primitive* permutation groups it does and gives 6
https://oeis.org/A000019/list (primitive, goes past 83) vs https://oeis.org/A002106 (transitive, doesn't go high enough)
(and for prime numbers of points, primitive and transitive are the same)
  📎 image.png (1816 B)  https://cdn.discordapp.com/attachments/1522526192400470056/1523759855691894834/image.png?ex=6a533633&is=6a51e4b3&hm=817f1e79d70cc024cde87e2a887f27e8157a34cde759845ff06c37e782846d2e&

[2026-07-06 19:43] Lymm
> The richest aligned isomorph signature supplies 26 occurrences
This makes me worry it does not understand isomorphs :hamis_dizzy:  Especially considering the chains don't actually provide information about the plaintext permutations
However I agree that in terms of information theory, it doesn't seem like we would have enough ciphertext to determine completely arbitrary S83 permutations, even if we knew the plaintext

[2026-07-06 19:44] Lymm
The thing I am the most interested in at this point isn't trying to attack the eyes, but giving a general method of solving smaller GAK ciphers that is faster than bruteforce

[2026-07-06 19:48] Lymm
Also I think the way it keeps asking for a "symbol-to-meaning" mapping is nonsense. There is no such fixed mapping, it's a polyalphabetic cipher. If it means the plaintext letter to group action mapping, then that is like the entire thing that we need to find, and it doesn't seem like something that would ever just be provided. (It asked for that on the practice ciphers, which would have defeated the whole point of solving them. No practice cipher would provide this, because then there would be no puzzle)

[2026-07-06 21:49] Yexrob
Does https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/research/handoff/gak-unknown-base-recovery/README.md align with what you want?

[2026-07-07 00:22] Lymm
Sure? I would say it's still a bit strong because it says given the PT actions ("key"), recover the base permutation, but in practice we won't have any of the PT actions either.

[2026-07-07 00:23] Lymm
I also think focusing on low swap counts is not ideal but it does seem the most approachable
The solvable practice ciphers do not have low swap counts, but they also have simpler structures than the full symmetric group
