# A Funny Looking Cipher Puzzle

- category: silmä-secrets-storehouse
- channel id: 1229165336448860341
- messages: 22

---

[2025-09-19 07:44] Työskentely Juho ⌾
Perhaps a hint would have been in order. Instead of using an alphabet based on occurrence order, try to use ASCII+32. More will become apparent

[2025-09-19 07:47] Työskentely Juho ⌾
cw0's solving attempt got to the point where the mechanism is laid bare, virtually the only thing left is to see how the text is encoded

[2025-09-19 07:50] Työskentely Juho ⌾  (Reply)
Reading this back, I suppose my response was unhelpful. It's more like you found the key but are treating it like a lock

[2025-09-19 08:02] Työskentely Juho ⌾
I was confused when you sent me that first string of characters because I thought it was an encoded message rather than a part of my own cipher

[2025-09-19 08:03] Työskentely Juho ⌾
I kept things cryptic because in the end the mechanism isn't that complicated

[2025-09-21 09:13] codewarrior0
What does "F49>0=?" mean?

[2025-09-21 10:37] Työskentely Juho ⌾  (Reply)
Nothing ||on it's own||

[2025-09-21 22:48] codewarrior0
Well, this is what I have now.

What does "aZXxV]fwd" mean?
  📎 SPOILER_image.png (18198 B)  https://cdn.discordapp.com/attachments/1229165336448860341/1419440147979567114/SPOILER_image.png?ex=6a52ba27&is=6a5168a7&hm=0c66d3c62706d97e49c725864d6b111dab9392ba3a843a5498749f0759a9bce9&

[2025-09-22 07:13] Työskentely Juho ⌾
Well, I had a limited alphabet to work with here and the I was already used

[2025-09-22 09:08] codewarrior0
That should have worked even if I started with the wrong mapping of values to letters though. What does "insert A1Z26 forward" mean?

[2025-09-22 10:28] Työskentely Juho ⌾
||You have previously noted the ciphertext contains many inserts||
 ||what is inserted and where?||
 ||You found something by removing the inserts. Compare the inserts to to excerpts||

[2025-09-22 10:30] Työskentely Juho ⌾
Spoilered lines separately as it covers informstion on the mechanism that I think you are close to finding from observation

[2025-09-22 16:19] codewarrior0
I did that already. I did that back when I was using an arbitrary alphabet.
  📎 image.png (39220 B)  https://cdn.discordapp.com/attachments/1229165336448860341/1419704608283955230/image.png?ex=6a5307b3&is=6a51b633&hm=f9343a4df9eef31663ac349db68744260441a0160f80e2218c9f8074bb518f75&

[2025-09-22 20:23] Työskentely Juho ⌾  (edited)
Okay good! :entity_heart_health: the alphabet was just to get that one hint which essentially tells exactly what I did when encoding this. I really do not wish to spell this out and maybe I am overestimating how much information this contains, but I ||inserted something AZ26 positions forwards. I couldn't spell ahead clearly without the A :entity_hamis: ||.

[2025-09-22 20:24] Työskentely Juho ⌾
I think that there is only few ways to implement that, and what you have so far should give you an idea

[2025-09-22 20:25] Työskentely Juho ⌾
As to what I inserted anyways, if that previous hint covers the where

[2025-09-22 20:44] Työskentely Juho ⌾  (Reply)
Key insight here is that it needs to be reversible. So the decoder needs to know ||what has been inserted, there's options here that make a breaker's time much more difficult - but also options that would cause ambiguity, I went with a variant of the easiest option I could think off that worked||, and you should consider ||what would be the inverse operation of the insertion||. I thought these could fairly be derived from how the ciphertext has ||both similar inserts and similar remaining text, which means the information must be in something else.|| <-- this last one might be an extra spoilery one

[2025-09-22 20:46] Työskentely Juho ⌾  (edited)
I'd love to know your thoughts and definitely whether you that reasoning is fair

[2025-09-23 05:35] codewarrior0
There are a lot of options to explore.

[2025-09-23 05:36] codewarrior0  (edited)
Just by luck, I saw 29 below 0 in my worksheet and then noticed the 29th letter of the alphabet is the first one that is inserted. From there I took the distances from the beginning and got "OH GLITT" but I can't make it keep going.

[2025-09-23 05:45] Työskentely Juho ⌾
That PT doesn't seem correct, but the 29 is I think (would have to check)

[2025-09-23 05:52] codewarrior0
I don't think you have to check.
