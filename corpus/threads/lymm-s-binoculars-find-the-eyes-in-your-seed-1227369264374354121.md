# Lymm's Binoculars (find the eyes in your seed)

- category: silmä-secrets-storehouse
- channel id: 1227369264374354121
- messages: 15

---

[2025-07-26 17:11] Chillie  (Reply)  (edited)
NGP10:
e1+, w1+
e2+, w2+
e3+, w3+
e4+, w4+
e5  ❌  - orb room to the right of target chunk: 
[c][c][c]
[~~e~~][o][c]
[c][c][c]
no eyes in position 6

NGP11: 

position 1: fungal caverns, no eyes
e1 - in position 2 (where e2 should be)
w1 - in position 2 (where w2 should be)
e2 - position 3
w2 - position 3
e3 - position 4
w3 - position 4
e4 - position 5
w4 - position 5
e5 - position 6
(nothing in west position 6, as expected)


NGP12:
all +

NGP13: 
all +

NGP14: - need to be rechecked with hills2 taken into account

e1+, w1+, orb to the left of the eyes:
[c][c][c]
[o][e][c]
[c][c][c]
e2+, w2+
e3+, w3+
❗ e5 in position 4
nothing in west position 4
position 5 empty
position 6 empty

[2025-07-26 21:03] Lymm
By the way, are you generating the NG+ biome maps for this yet? Since the position of the randomly placed caves will affect it

[2025-07-26 21:09] Chillie  (Reply)
with the tool? 
No 😦 Should we? Will we need it for anything? We know that eye positions just roll forward.

[2025-07-26 21:09] Chillie  (edited)
Actually. I have all the Sky altar saves (every ng+ start) so it'll be easy

[2025-07-26 21:16] Lymm
I think it is necessary, yes, because you might need multiple rerolls if it lands in one of the places with a cave.

[2025-07-26 21:17] Lymm
I sent you some code for generating the NG+ biome map as a function of seed and NG+ count if you want to try to add it

[2025-07-26 21:20] Lymm
Plus you get the orb room positions for free with this
  (react: star_struck×1)

[2025-07-27 07:58] Chillie  (Reply)  (edited)
Wow. exactly at ngp14 as well. My guess is that 1546629261 has E5 in position 4 as well.

[2025-07-27 08:38] Chillie  (Reply)  (edited)
NGP15:

e1+, w1+
e2+, w2+
e3+, w3+
**__e4+, w4+__**
position 5 empty, rechecking earlier saves to sanity check
position 6 empty

[2025-07-27 20:10] Lymm
So if you want to use the biome map generation to augment this for NG+, basically you need to handle:
- Each orb room removes a chunk from the possible options
- Cave generation removes potentially a lot of chunks from the options
- Wall placement (in NG+5, 10, 15, 20, 25) adds some new chunks to the options
- Hills2 (NG+14) adds a *lot* of new chunks to the options

[2025-07-27 20:13] Lymm  (edited)
So if you were finding some placements skipped in NG+14/15, maybe it was because the first placement attempt for E4 rerolled in NG+(some other number), but landed in one of those newly added areas in NG+14/15, so it didn't have to reroll, so the next roll for E5 was in the place where E4 was in NG+(some other number)
  (react: handshake×1)

[2025-07-27 20:16] Lymm
This would be especially likely to happen in NG+14 because it adds so many chunks with the correct background

[2025-07-27 20:20] Lymm
Example NG+14 biome map (seed 1)
All the green area is hills2 and eye-viable (so like the whole sky of the surface except above the desert, the whole corner area and not just a rectangle in it, and those two underground areas in the chasms)
  📎 output_1_14.png (2284 B)  https://cdn.discordapp.com/attachments/1227369264374354121/1399109087299633182/output_1_14.png?ex=6a529760&is=6a5145e0&hm=1182838b569592c70fd78de3f01242b7744d7ad4d675e0037e7daf52c7d94f96&

[2026-01-18 23:26] https://noita.wiki.gg/User:UserK  (Reply)
you have done a great service 🙏

[2026-01-18 23:27] https://noita.wiki.gg/User:UserK  (Reply)
~~ah theres a fixed one lmao~~
