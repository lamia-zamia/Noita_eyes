# The Hidden Holy Mountain Map

- category: silmä-secrets-storehouse
- channel id: 1318843595570151434
- messages: 43

---

[2025-03-31 03:33] Nchi
i dont see the attempted runs in this chat, but did anyone try just setting up a tp chain to "follow" the map, like hit them in order in x time, likely under a minute so that you have to setup some goldberg machine?

[2025-04-08 02:01] Chase The Magic Dragon
How can you tell which portals are the ones we're supposed to be going through i keep re reading the document but I'm not understanding how we found that specific portals need to be taken

[2025-06-15 03:42] Sycorax  (Reply)
I just count from the right, which is part of the problem, if you dip a toe into the holy mountain area or accidentally fall into the wrong portal it possibly invalidates the whole run.

[2025-06-15 03:43] Sycorax
On this note, I may try to complete the run again, I haven't made an attempt in a while, last time I did I ventured up to the Altar in order to see if anything changed, which possibly invalidated it.

[2025-06-15 21:44] maxbyte9p
Hello all! I am a Noita noob/pleb, however I am a student in Cybersecurity who has quickly gained an interest in Noita's eye messages. While I'm still catching up, I'm happy to see a group of people have also made similar observations about the eyes relationship to the Holy Mountain portals.

[2025-06-15 21:50] maxbyte9p
From what I've read of this document so far it seems to be the most solid interpretation. The eye glyphs seem to be closely tied into the game world and Noita itself has likely been designed with them as a "rooted feature" of sorts due to the eye glyphs being present since release.

[2025-06-15 21:53] maxbyte9p
Something else I've noticed is that eye imagery is very present throughout the map, primarily abstractly, though I'm sure many have already noticed that.

[2025-07-06 03:48] gonzo
happy to see this still alive hehe

[2025-07-06 22:07] Arntorius
Sorry i did not read through all of that, but lately i was thinking about this theory too. But instead of the portals i think of the basins that may have to be filled with a specific liquid or not. We often have pre filled basins. Maybe its possible to map them out.

I didn't have time to check any of that yet. But that's what's been on my mind for a couple of weeks and i will give it some more thoughts when i have more time...

[2025-07-06 22:18] Abyssaloid
Is it possible that one must “close” the eyes that aren’t listed in the path by destroying all eyes except the provided “open” eyes, and just doing the loop in the same fashion otherwise?

[2025-07-06 22:18] Abyssaloid
I understand that it would be mechanically much harder to accomplish, but Noita is a game of knowledge formulating power for the player.

[2025-07-07 00:33] Lymm  (Reply)
The pre-filled basins are completely random, we have checked the code for that
  (react: thumbsup×1)

[2025-07-07 00:35] Lymm  (Reply)
I've tried destroying the liquid in the eyes according to a few different orders, which didn't seem to do anything, but I haven't tried going through the portals in a specific order after that... It feels to me like there are too many ways to do that though

[2025-07-07 02:12] Abyssaloid  (edited)
To me it seems that one would simply ensure the dismantling of every portal that isn't a portal they'd use on one of the provided routes in the document up until they complete the loop fully.

[2025-07-07 02:12] Abyssaloid
Correct me if I am misplaced somehow in such, or are you saying to me that you have already done that fully?

[2025-07-07 05:41] Lymm
I have done that, with a couple different interpretations of which portals should be on or off, but I'm not sure what is supposed to happen if you do it correctly

[2025-07-10 00:09] Abyssaloid
Unfortunately I don't think anyone is sure of such.

[2025-08-07 10:36] Ciderhelm
I need to find some time to refresh myself on this, it's been a number of months - also btw @Abyssaloid I love the comments from what I've seen catching up. 😅 

I had this brief idea early this year that the wall messages might contain recipes. It wasn't related to the holy mountain portals at the time. The basic idea was that a number of special words on the wall messages start to sound like materials -- Dimensions = Diamonds, Money = Honey, Time = Slime, that kind of thing.

Circling back, tonight I found that the most frequently-repeated word in the wall messages, "You," appears 61 times. Same as holy mountain portals. (funnily, if you expand it to include your/youve/youre you get 83, and 83 comes up w/ punctuation as well)

If I have time (not sure I do), I would take another look at the wall messages and see if they can cleanly map to portals in some way that provides testable data, and if so, also sanity check whether the materials from words could be a thing too (the fill-basins-with-specifical-material idea).
  (react: txt_NoitaHmm×1)

[2025-08-14 17:31] Soulinor
Buried eye

[2025-09-02 06:46] Ciderhelm
I'm taking another look at this in light of three findings with the Master Transformations:

1. Independent of anything in this document, each biome in the main progression can be tied to a specific god, and that god is concretely tied to a Master transformation. It's been a while since I looked at the Magick Disc in depth but I realized that the biome map lines up exactly with the interpretation in this document.

2. The Master transformation is plainly shown for two of these. As follows:

> The Master of Teleportation, which was determined to be a top-to-bottom transformation, is directly shown in the movement of a pyramid layer to the lowest layer of the main path biomes (Temple of the Art). This also may have flipped over rather than translated down, evidened by the darker walls and the use of "statue_back" instead of the "statue" used in the pyramid.
> 
> The Master of Polymorphing, which was determined to be mirror symmetry or an equivalent rotation, has a direct match in the Hourglass chamber, which flips where it appears during runs.

The third transformation is also present and accounted for:

> The Master of Blinding, which was determined to be a 90 or 180 degree turn, is present in the form of the Munkki statues, which represent Tuoni, a Kalevala god of darkness and the dead. These statues show the turn we would expect.

The reason I separate that from the other two:

I've been taking a quick look back at the initial binary interpretation, since the entire thing is *already* in the ascii range.

One of the challenges with the original interpretation is that the Jungle and Vault (the final transformation) will **always** align 1s and 0s, such that half the alphabet could never be produced (technically not a big deal for the word magick, iirc).

I know that applying this kind of transformation can break the row patterning, and I'm hoping to find that when applied to a logical pivot point, a simple transformation will produce a clear word. Ideally "Magick" or "Wand", since both would be unmistakable validation in the few letters available.

But it would require picking a pivot point correctly. I notice that the staff is held along the outside of a ring, so I may test against the statue spawn radius (there's a defined ring they can spawn iirc). Fungal Cavern spots as well ofc.

Here's hopin'. So many places to test these transformations once they're on lock, but I'm sanity checking against places that might offer a confirmation of this rule first. 🤞

[2025-09-02 08:49] Ciderhelm
I can get MAGICK without an insane amount of complication, but it feels absolutely dirty how I did it. So I need to either figure out something more sensible or find something else to test this on, lol.

The dirty in this case was treating the snow/poly layers sort of literally like an hourglass shape - the bits on the top row flip sides and go down to the bottom, but the bits already at the bottom don't change.

[2025-09-10 02:28] Zimber  (Reply)
Wasn't 83 relevant to eyes too or am I mistaken?

[2025-09-10 16:44] Zimber
Yeah I just looked back, 83 is relevant to eyes

[2025-09-10 16:44] Zimber
Seems like a pretty important connection

[2025-11-30 14:06] MrJakobLaich
can the HM map be done without casting a wand or picking anything up like at all?

like, can the path be done by purely walking without "tampering" with the world?

[2025-11-30 15:29] James
im not certain it could be because you would have to find some way around the collapsed holy mountain the second time through once you get past the snowy depths no?

[2025-11-30 15:33] James
oh also one thing i think is worth noting is that the symbol at the center of the magick circle resembles the symbol on the work 
it doesn't match it 1 to 1 but it would reinforce the idea that its a map leading to something and not just a symbol they like
  📎 778639e59e8aa16378ca3d14a0b18274.png (14011 B)  https://cdn.discordapp.com/attachments/1318843595570151434/1444712980578173151/778639e59e8aa16378ca3d14a0b18274.png?ex=6a530b10&is=6a51b990&hm=90824f6e894965c340ed172fa6d9fd1a15901eabe335c4b638e6269ce1340562&

[2025-11-30 16:41] MrJakobLaich  (Reply)
yes, I know, that's one of the reasons why I'm asking

[2025-11-30 16:41] MrJakobLaich
it's just vertically mirrored

[2025-12-09 18:31] Abyssaloid
IIRC no flags exist for picking up and throwing a tablet.

[2025-12-09 18:32] Abyssaloid
You could just tablet dig your way through the collapsed HM.

[2025-12-09 18:32] gonzo  (Reply)
what about the lake hut

[2025-12-09 18:32] gonzo
or anvil for that matter
  (react: entity_mulkkio_sweat×1 thinking×1)

[2025-12-09 18:33] gonzo
bring the treasure here too

[2025-12-09 18:33] Abyssaloid
I stand corrected.

[2025-12-18 03:02] Chase The Magic Dragon
any more trials on this?

[2026-01-08 21:37] MAGMA  (Reply)
.

[2026-01-08 23:54] Chase The Magic Dragon  (Reply)
?

[2026-01-11 17:19] MAGMA
.. i ask the same question.

[2026-01-11 17:19] MAGMA
that is all

[2026-01-11 20:28] Lymm
What do you expect to happen? I've done a few runs going through the portals in different orders, and deactivating certain portals, according to guesses like this, but it's not like any message is going to pop up when you do it

[2026-01-11 22:15] Chase The Magic Dragon
not to sure just was trying to see if he was doing anything with it still running his theories

[2026-01-15 00:21] zglib
It's very unlikely that there's any code that runs when you do it that hasn't been datamined, but it is suspicious how well it works as a path, so if we were to get something from it, it might have to be seeing things that are already there in a particular order or particular way to give information
