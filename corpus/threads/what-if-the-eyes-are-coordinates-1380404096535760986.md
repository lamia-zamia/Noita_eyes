# What if the Eyes are coordinates?

- category: silmä-secrets-storehouse
- channel id: 1380404096535760986
- messages: 383

---

[2025-06-06 05:33] Abyssaloid
What if the eye Glyphs are coordinates meant to point out where to open a Great Treasure Chest in order to obtain the last needed Orb of True Knowledge? Or maybe coords to cast the :spell_end_of_everything:  and obtain a great chest that would spawn in the perfect place to do so?

Imo this might explain why the eyes are different across some parallel worlds, maybe when you combine them all they end up making a coord for the main world to cast :spell_end_of_everything:  or to open the GTC?

Apologies if this has been suggested before, I looked earnestly for a suggestion like this one and haven't found any.
  (react: eyeglyph_up×1)

[2025-06-06 05:51] hämis248
https://discord.com/channels/453998283174576133/817530812454010910/1244792462304743445
https://discord.com/channels/453998283174576133/817530812454010910/1219781788084338813
previous discussions

[2025-06-06 06:27] Abyssaloid  (edited)
Based on discussion it doesn't seem to be certainly the case that this theory could not possibly be true, or perhaps I'm not fully capturing the scope of the refutals.

[2025-06-06 06:29] NathanSnail 🐌
the rng doesn't have special points with useful properties that can be used to rig the results easily, the rng is secure (there is no faster way to find a specific value from it than brute force)

[2025-06-06 06:31] Abyssaloid  (edited)
Perhaps there is something that may modify or specify the drop of a GTC?
I wouldn't know.
But those are fair enough to be honest.

[2025-06-06 06:31] NathanSnail 🐌
```lua
    if( Random( 0, 100000) >= 100000 ) then
        EntityLoadEndGameItem( "data/entities/animals/boss_centipede/sampo.xml", x, y )
        count = 0
        return 
    end
```
the relevant gtc code

[2025-06-06 06:33] NathanSnail 🐌
```c++

int __thiscall RandomValue(double *rng,int min,int max) {
   int iVar1;
   
   iVar1 = (int)*rng * 0x41a7 + ((int)*rng / 0x1f31d) * -0x7fffffff;
   if (iVar1 < 1) {
      iVar1 = iVar1 + 0x7fffffff;
   }
   *rng = (double)iVar1;
   return min - (int)((double)((max - min) + 1) * (double)iVar1 * -4.656612875e-10);
}

      max = RandomValue(&RNGState,min,max);
      lua_checkstack(param_1,1);
      lua_pushinteger(param_1,max);
```
relevant parts off random

[2025-06-06 06:34] Abyssaloid  (edited)
I see, so there truly is no involved function nor code that could exist that may interfere with the pixels that may properly spawn an OOTK?
  (react: txt_yes×1)

[2025-06-06 06:34] NathanSnail 🐌  (edited)
```c++
   bVar1 = StdString::EqCstr(&str,"data/entities/animals/boss_centipede/sampo.xml");
   if ((bVar1) && (is_str = RandomValue(&RNGState,0,1000), is_str == 999)) {
      StdString::FromCharLen(&str,"data/entities/items/orbs/orb_11.xml",0x23);
   }
```
relevant part of LoadEndGameItem

[2025-06-09 20:26] LeaftenantHill  (edited)
I think I might have chanced upon some curious region enriched for [some testing behavior regarding] orbs.  https://discord.com/channels/453998283174576133/1361818297636618311/1364777635351101600. While the RNG looks like 16807-Park&Miller, its decent properties may be defeated by the fact that it's not being seeded just once, but actually re-seeded for every gtc draw.  Thus, the seed-setting function becomes relevant.  There seems to be some sort of manual cast going on in the seed-setting function but not sure if there are edge cases; plus there's a bunch of bit manipulation or something going on that I haven't dug into.  I don't know if others have studied or looked empirically enough to see if there are some true sweet spots for gtc orbs.

[2025-06-09 20:28] LeaftenantHill
(I'm not sure if I'm even testing all valid world seeds there...)

[2025-06-09 20:28] hämis248  (Reply)  (edited)
The seed setting function is kind of a mess and I considered it "rigorous enough looking to not be useful"
This function at least looks like a classic xorshift hash that on its own is probably enough to make the whole thing too irreversible to be meaningfully attackable
```c++
static uint32_t SetRandomSeedHelper2(uint32_t a, uint32_t b, uint32_t ws) {
    uint32_t uVar1;
    uint32_t uVar2;
    uint32_t uVar3;

    uVar2 = (a - b) - ws ^ ws >> 0xd;
    uVar1 = (b - uVar2) - ws ^ uVar2 << 8;
    uVar3 = (ws - uVar2) - uVar1 ^ uVar1 >> 0xd;
    uVar2 = (uVar2 - uVar1) - uVar3 ^ uVar3 >> 0xc;
    uVar1 = (uVar1 - uVar2) - uVar3 ^ uVar2 << 0x10;
    uVar3 = (uVar3 - uVar2) - uVar1 ^ uVar1 >> 5;
    uVar2 = (uVar2 - uVar1) - uVar3 ^ uVar3 >> 3;
    uVar1 = (uVar1 - uVar2) - uVar3 ^ uVar2 << 10;
    return (uVar3 - uVar2) - uVar1 ^ uVar1 >> 0xf;
}```

[2025-06-09 20:30] LeaftenantHill
So that's what that thing was / looks like

[2025-06-09 20:31] hämis248
This is the other helper, it doesn't decompile well but I did as many logical reductions as I could to clean it up a bit, still not really sure what on earth the source code would have looked like and it's possible some of it is compiler generated
```c++
static uint64_t SetRandomSeedHelper(double r) {
    uint64_t e = *(uint64_t*)&r;
    e &= 0x7fffffffffffffff;

    int64_t c = (r < 0) ? -1 : 1;

    uint64_t f = (e & 0xfffffffffffff) | 0x0010000000000000;
    uint64_t g = 0x433 - (e >> 0x34);
    uint64_t h = f >> ((int)g & 63);

    uint32_t j = ~(uint32_t)(0x433 < (((e >> 0x20) & 0xffffffff) >> 0x14) ? 1 : 0) + 1;
    uint64_t a = (uint64_t)j << 0x20 | j;
    int64_t b = ((~a & h) | (f << 0xd & a)) * c;
    return b & 0xffffffff;
}```

[2025-06-09 20:31] LeaftenantHill  (edited)
this is the thing I thought (part of) looked like a double -> integer cast [iirc?  constants seem somewhat familiar]

[2025-06-09 20:32] hämis248
f and g look like they could be some kind of frexp() outputs

[2025-06-09 20:32] hämis248
actually f is definitely the mantissa

[2025-06-09 20:32] hämis248
I suppose that makes sense

[2025-06-09 20:32] hämis248
the last 4 lines are the odd part, it's definitely doable to work out what this is doing in more standard functions

[2025-06-09 20:34] LeaftenantHill
Here's some markup from kali + me
```
uint64 SetAltRandomSeedHelper(double r)
{
    uint64 e = *(uint64*)&r;
    if(((e >> 0x20 & 0x7fffffff) < 0x7FF00000) // looks like NaN check or something along those lines
       && (-9.223372036854776e+18 <= r) && (r < 9.223372036854776e+18)) // not sure why these bounds but seems way beyond x, y available in game
    {
        //should be same as e &= ~(1<<63); which should also just clears the sign bit,
        //or maybe it does nothing,
        //but want to keep it as close to the assembly as possible for now
        e <<= 1;
        e >>= 1;
        double s = *(double*) &e;
        uint64 i = 0;
        if(s != 0.0)
        {
          // no-op cast?
          // extract significand bits, add implicit leading 1 (does this assume not subnormal??)
          uint64 f = (((uint64) e) & 0xfffffffffffff) | 0x0010000000000000;
          // no-op cast? 1075 - (sign&?)exponent bits... exponent bits form
          // (exponent-1023) so this is 1075-(exponent-1023) = 52 - exponent?
          uint64 g = 0x433 - ((uint64) e >> 0x34);
          // shift by exponent - 52... so this looks like casting abs value to
          // uint64
          uint64 h = f >> g;

          // e >> 0x20: leading 32 bits, shifted to end
          // & 0xFFFFFFFF: no-op? sign bit should already be cleared??
          // >> 0x14: extract exponent bits, shift to end
          // 0x433 = 1075 <? above = exponent + 1023 .......
          // - {.}
            int j = -(uint)(0x433 < ((e >> 0x20)&0xFFFFFFFF) >> 0x14);
            i = (uint64) j<<0x20 | j;
            i = ~i & h | f << (((uint64) s >> 0x34) - 0x433) & i;
            i = ~-(uint64)(r == s) & -i | i & -(uint64)(r == s);
            // error handling, whatever
            // f = f ^
            // if((int) g > 0 && f )
        }
        return i & 0xFFFFFFFF;
    }

    //error!
    uint64 error_ret_val = 0x8000000000000000;
    return *(double*) &error_ret_val;
}
```

[2025-06-09 20:35] hämis248
I had this line `if (SetRandomSeedHelper(r) != (uint32_t)(int64_t)r) printf(debug message...);` in my code for a while since it did seem to just be an int cast

[2025-06-09 20:36] hämis248
iirc there was like 1 edge case at 2147483648 or something like that

[2025-06-09 20:36] hämis248
but otherwise the outputs were equivalent

[2025-06-09 20:36] LeaftenantHill  (edited)
21474**83**648 👽
  (react: heart×1)

[2025-07-06 19:52] fanta  (Reply)
does that mean theres got to be a way to spawn an orb other than the game leading us to the right coordinates somehow? meaning its not gonna be via :spell_end_of_everything: ?

[2025-07-06 20:07] hämis248
that can also be ruled out by decomp

[2025-07-06 20:42] Abyssaloid  (Reply)
True but has it?

And I might theorize that it’s possible for it to be the case that perhaps the EoE spell could behave differently based on whatever factor the eyes may provide?

[2025-07-06 20:42] hämis248
In my opinion, it has

[2025-07-06 20:43] Abyssaloid  (Reply)
I have strong reason to believe it’s based on EoE simply because it would make a lot of sense, because the last part of EoE is named True Knowledge, and the rest of its event names are all the names of the Sampo, which clues that the Sampo becomes an orb of true knowledge in my opinion.

[2025-07-06 20:43] hämis248
That's not really how the scientific process works though

[2025-07-06 20:44] hämis248
If we hypothesize that there's another way to load the orb, then there must be a piece of code somewhere that loads it

[2025-07-06 20:44] hämis248
The string itself might be obfuscated but at some point EntityLoad needs to get called, and I checked every single reference to EntityLoad in the engine like over a year ago and none of them were suspicious

[2025-07-06 20:44] hämis248
ergo, nothing in the engine loads entities in strange ways

[2025-07-06 20:45] hämis248  (Reply)
I did also comb through all of the wrapper functions that could be used to call EntityLoad indirectly

[2025-07-06 20:46] Abyssaloid
🤔

[2025-07-06 20:46] hämis248
Many theories sound nice but can't be verified, we should focus on the verification rather than the sounding nice half

[2025-07-06 20:47] Abyssaloid
I would agree if sounding nice is all I could call it, is it not so that my theory involving the EoE makes perfect rational sense, irrespective of current findings?

[2025-07-06 20:48] hämis248
My point is that making sense and agreeing with some current evidence (which, I might add, it really doesn't do) isn't a very good basis to claim something is true, we need to test it
Phlogiston also fit all of the observations of the time and made a lot of sense, as did the luminiferous aether.

[2025-07-06 20:48] hämis248
But we went and checked both of those and then found out that they were completely bogus

[2025-07-06 20:49] fanta  (Reply)
thats what i thought, thats why i got curious

[2025-07-06 20:50] fanta
and what you guys where saying was basically that the game cant really have the coordinates for the :spell_end_of_everything:  orb right?

[2025-07-06 20:51] hämis248
We know a few things.
1. EoE code (or more accurately, GTC loot table code) doesn't directly have any hidden behavior. It's in LUA and this is easy to check.
2. The function that GTCs call to spawn the sampo/orb doesn't have any hidden behavior for the orb roll. This is equally easy to check.
3. The game doesn't perform brute-force searches to find coordinates where GTCs would roll orbs.
4. There is no way to find coordinates where GTCs would roll an orb besides brute force search. (This one is potentially debatable but I'm like 99% sure the critical part of the seed setting hash is cryptographically secure)

[2025-07-06 20:52] hämis248
Putting all of those together, it's pretty hard to argue that EoE can do much of anything

[2025-07-06 21:13] fanta
so the game giving you or changing to a specific seed in ng+ is not possible? im no IT guy btw, but i think i get most of what ur saying

[2025-07-06 21:14] fanta
would the same seed setting apply to daily runs?

[2025-07-06 21:15] hämis248
Changing the world seed would be possible, I'd have to check for any obvious modifications in the exe, but it isn't logically consistent to have a secret so resilient to datamining with a solution so easy to reverse engineer

[2025-07-06 21:15] hämis248
The orb atlas was one of the earliest and easiest to make tools for noita out there

[2025-07-06 21:16] fanta
im mentally just trying to make EoE work. with the game giving you a specific seed with the EoE coords known, that would make it work is what i was thinking

[2025-07-06 21:16] hämis248
That would actually work afaik

[2025-07-06 21:17] hämis248
The devs could do the brute force ahead of time then

[2025-07-06 21:18] fanta
it wouldnt make sense for me if the delivery of the orb is not via EoE yk

[2025-07-06 21:18] fanta
everything points toward that spell

[2025-07-06 21:18] hämis248
It wouldn't make sense to me either, but it equally doesn't make sense for the eyes to be about EoE

[2025-07-06 21:18] fanta
well its not proven that the eyes are related right?

[2025-07-06 21:19] hämis248  (Reply)
All of these thematic correlations are correct, but doesn't that just mean that EoE is related to the Sampo/Orb, not that the eyes have anything to do with them?

[2025-07-06 21:19] hämis248
Yeah, that's what I was about to say lmao

[2025-07-06 21:21] fanta
im thinking some actions in NG lead to the game giving you a specific seed for ng+ (where you have to go anyway for 33+orbs)

[2025-07-06 21:21] fanta
you said this cant be 100% disproven right?

[2025-07-06 21:21] hämis248  (Reply)
you don't *have* to (but I don't think the devs knew that at the time)

[2025-07-06 21:22] hämis248
It's impossible to prove that the devs don't have a given piece of information

[2025-07-06 21:22] hämis248
There are billions of valid seed+coordinate pairs

[2025-07-06 21:22] hämis248
Things like this don't leave any ingame clues

[2025-07-06 21:25] hämis248
It is worth noting by the way that there's no way to set your seed in vanilla

[2025-07-06 21:26] hämis248
so if the devs did have something that required a specific seed, it would also require mods (which seems odd for a secret that can't be seen with mods active?)

[2025-07-06 21:38] Abyssaloid  (Reply)
And I agree to your point.

[2025-07-06 21:41] Abyssaloid  (Reply)
That is true enough, the eyes could be completely unrelated to EoE and the last OOTK, fairly put.

[2025-07-07 00:13] Abyssaloid
I wonder if the chest in the EOE room is completely researched, and if it will always drop the same :spell_end_of_everything: every time that will behave in the same way every time on every seed.

[2025-07-07 03:08] NathanSnail 🐌
.data

[2025-07-07 03:08] Noitabotti

  [embed] **FAQ: data (Creator: nathanskimscam)**
  [data](<https://github.com/NathanSnail/noitadata>)

[2025-07-07 03:08] NathanSnail 🐌
`data/scripts/buildings/chest_steel.lua`

[2025-07-07 03:08] NathanSnail 🐌
```lua
function on_open( entity_item )
    local x, y = EntityGetTransform( entity_item )

    AddFlagPersistent( "card_unlocked_everything" )
    CreateItemActionEntity( "ALL_SPELLS", x, y )
    
    EntityLoad("data/entities/particles/image_emitters/chest_effect.xml", x, y)
    
    GameTriggerMusicFadeOutAndDequeueAll( 3.0 )
    GameTriggerMusicEvent( "music/oneshot/dark_03", true, x, y )
end
```

[2025-07-07 05:09] Abyssaloid
Well that was easier than I thought, fair enough.

[2025-07-07 05:52] Lymm
Even if you did get coordinates for an orb somehow, hypothetically if the seed was changed to some fixed value to avoid the issue of the game not actually doing a brute force search, I don't think it's very realistic to be able to get an exact coordinate for casting EoE in game without external tools anyway. It's too easy to be off by one pixel (or more). If the instructions said something like "cast EoE in the cauldron" that still wouldn't be precise enough. Unless you are supposed to look at your coordinates in the files, in which case you might as well just use the orb atlas, so it wouldn't be much of a reward...

[2025-07-07 11:25] fanta  (Reply)
thats interesting. but would it be possible to manipulate the seed generation in a particular way?

[2025-07-07 11:27] fanta  (Reply)
well would it be possible for the game to create a portal to said coordinate? or maybe mark it visually=

[2025-07-07 11:28] fanta
or would you guys already know about those by now if that exists?

[2025-07-07 11:32] fanta
i also heard something about a puzzle (i think it was something to do with the cessation quest) leaving a pixel in the game carrying over to other runs? if so, would it be possible for that pixel to carry information that could relate to that?

[2025-07-07 18:31] Lymm
The 34 orb ending changes one pixel of the rickroll QR code, but I don't know what information that carries. I think it just literally updates the first pixel of the image to white. I've heard people say it carries to the next run somehow but I'm not sure what that means, since I don't think that image ever gets displayed. I think it's just in memory. Hypothetically there could be something that checks it, but I would think decomp would have found that by now. But this is after getting the 34th orb already, illegitimately, sort of, by looking up the coordinate to cast EoE in your seed

[2025-07-07 18:42] Lymm  (Reply)
I think the problem with that is that portals usually teleport you above the ground, and you fall down. But it could place you inside material or something (the normal strategy for getting the 34th orb on a seed where the coordinate matches a portal coordinate is to create floating platforms/walls where the portal is so you get stuck inside at the correct position). Maybe inside the sand in the cauldron room or something, not that there is any known teleport into anywhere in the cauldron room. 

Marking it visually might work if the markings are on the ground and tell you exactly where you need to be when casting it, but I don't think there is anything like that in the game, something the size of the player to help you align it... But I think the bigger issue is that there doesn't seem to be anything that would change the world to a fixed seed in response to triggering something. The closest thing I can think of is the 33 or 34 orb endings, which can regenerate the world, but it still uses the same seed you were on.

[2025-07-07 20:15] fanta  (Reply)
ah okay yea when its already dependent on the 34 orb ending its probably nothing to do with that

[2025-07-07 20:17] fanta
technically it would also be possible to just spawn the orb with a chaos/greed die right? could the appearance of the orb in that loot table be an anomaly or is clear if it was put there intentionally?

[2025-07-07 20:22] fanta  (Reply)
i was thinking that marking could be a platform spell or something, but even just marking it visually would be enough for players to spawn it i believe. for example an exact outline of :mina:

[2025-07-07 20:22] hämis248  (Reply)
not the same orb :entity_hamis:

[2025-07-07 20:22] hämis248
a visual marking would still be pretty difficult to match up pixel perfectly, it would be too easy to be off by half a pixel

[2025-07-07 20:23] hämis248  (edited)
I think a portal to somewhere that fixes you in place is the only reasonable idea, but that's a lot of machinery involved

[2025-07-07 20:24] fanta  (Reply)
but the same position could also spawn an orb with chaos die? just not the same?

[2025-07-07 20:24] hämis248  (Reply)
tbh I'm not convinced this isn't a memory error or something

[2025-07-07 20:24] hämis248
or a deliberate way to guide reverse engineers to the QR code

[2025-07-07 20:24] hämis248  (Reply)
no, it's completely different rng logic

[2025-07-07 20:24] hämis248
and shiny orbs aren't orbs

[2025-07-07 20:25] hämis248  (Reply)
I did dig around when reverse engineering world seed generation btw, it's never written to besides the usual generation routines, the magic number interface, and the daily run code

[2025-07-07 20:26] hämis248
(and save loading)

[2025-07-07 20:26] hämis248
none of those seem particularly susceptible to manipulation

[2025-07-07 20:26] hämis248
I never bothered checking the writes to the magic number value though, it's not impossible that something updates it, but I highly doubt it, someone can check if they think it's an actual possibility

[2025-07-07 20:33] Lymm
I wonder about the portal that appears for a bit after killing Kolmi before changing color and becoming active. It checks for a specific entity, which is used in the middle of the arena and used to make the portal appear there if it's close enough. But I wonder if there could be another location that portal can snap to that causes a different teleport location, maybe?

[2025-07-07 20:35] Lymm
And with the QR code I wonder if there could be any obfuscated reference to it, especially something that would use the noise in the image as data for something by transforming it somehow, but I know it's pretty unlikely at this point, and it probably is just meant as a troll for dataminers

[2025-07-07 21:06] fanta  (Reply)
but the orb would also be in that loot tableof the die chest? same with other great chests that spawn naturally?

[2025-07-07 21:07] fanta  (Reply)
wouldnt make sense to give you the orb after the fight right? since you would never see the amulet of yendor edition sampo

[2025-07-07 21:15] hämis248  (Reply)
oh, I see what you're referring to

[2025-07-07 21:15] hämis248
yes, you don't need EoE to spawn the GTC

[2025-07-07 21:15] hämis248
it's just the only good way to spawn one at arbitrary coordinates

[2025-07-07 21:16] hämis248
natural spawns, Levi, greed die, etc. all work

[2025-07-07 21:32] Lymm  (Reply)
I guess not, but I'm not sure the reward being an orb would even make much sense when you can already get the orb in other ways.
Also wasn't there a fake amulet of yendor in the original rogue? Maybe seeing the sampo titled that is just because it's the fake, and you got it by cheating...

[2025-07-07 21:41] hämis248
if it was fake, it shouldn't be accepted by the gods, according to that line of thinking

[2025-07-07 21:41] hämis248
at least, that's how it worked originally

[2025-07-07 22:00] Lymm
Fair enough, but also isn't there a message something like "you weren't supposed to get this" when you pick up the 34th orb?
  (react: white_check_mark×1)

[2025-07-07 22:38] fanta  (Reply)
thats weird considering you technically could just have an orb spawn after :spell_end_of_everything:  , if it was related to the spell, instead of a great chest with an orb inside right? also the phases of :spell_end_of_everything:  do not include the last sampo ''amulet of yendor'', while the last ,true knowledge, was the one for 13 orbs i believe, wich is far apart.

[2025-07-07 22:40] fanta
weird to just relate it to any great chest. wich is nothing special compared really. maybe it really was just a goodie for data miners.

[2025-07-07 22:40] hämis248
tbh assuming that EoE is related to the orb to begin with is sort of putting the cart before the horse imo

[2025-07-07 22:40] fanta
was the :spell_end_of_everything:  spell and the 34th orb added at the same time?

[2025-07-07 22:40] hämis248
I've always been of that opinion

[2025-07-07 22:41] hämis248  (Reply)
No, afaik, I think I could check

[2025-07-07 22:41] fanta  (Reply)
true, guess we might have to look elsewhere

[2025-07-07 22:41] fanta  (Reply)
that would be nice to know in that context i guess.

[2025-07-07 22:41] hämis248
They were both epilogue but not the same beta iirc

[2025-07-07 22:44] fanta  (Reply)
youre right.. begs the question if the ''real'' philosophers stone is even reachable rn.

[2025-07-07 22:47] fanta
but then, if its fake, why do we get the benefits of a real philosophers stone

[2025-07-07 22:48] hämis248
that's basically what I've always thought

[2025-07-07 22:48] hämis248
it's a little strange to call it fake

[2025-07-07 22:49] hämis248
well there's the proof

[2025-07-07 22:49] hämis248
GTC predates EOE by like years

[2025-07-07 22:50] hämis248
I just checked the dec 1 2020 build but I'm sure it goes back further

[2025-07-07 22:50] fanta
but has the orb always been in this loot table?

[2025-07-07 22:50] hämis248
oh, good catch

[2025-07-07 22:50] hämis248
it sure hasn't
  📎 image.png (8008 B)  https://cdn.discordapp.com/attachments/1380404096535760986/1391899229441495180/image.png?ex=6a52baac&is=6a51692c&hm=23e85b0a62758f553abefaca9a73dad4db4ceec677e2fa1857ffbc9793202aa5&

[2025-07-07 22:50] hämis248
EntityLoadEndGameItem is epilogue

[2025-07-07 22:52] fanta
sorry i cant read that, its like :eyeglyph: :eyeglyph_left: :eyeglyph_up:  for me. EntityLoadEndGameItem is the sampo/orb?
  (react: white_check_mark×1)

[2025-07-07 22:54] Lymm  (Reply)
What benefits, exactly? A little decorative amulet?

[2025-07-07 22:54] theh*ckromancer  (Reply)
just makes me think of nethack and how there was multiple fake amulets of yendor that were nearly identical to the real one
  (react: perk_extra_life×1)

[2025-07-07 22:54] fanta  (Reply)
so they were both added in the same patch basically?
  (react: white_check_mark×1)

[2025-07-07 22:54] hämis248
no, I know, I'm saying referring to the orb as fake when there's no other way to get it

[2025-07-07 22:55] fanta  (Reply)
do you know if they had any effect like the real one?

[2025-07-07 22:56] Lymm
Well, I guess the 34 orb ending giving you infinite HP and poly immunity does match pretty well with the "eternal life" thing on the pillar with the eyes, so I could see how they are related... Just seems kind of silly when we've already found a way to do it without solving them

[2025-07-07 22:59] theh*ckromancer  (Reply)
yea less the orb is fake and more the "method" is fake assuming that there's plans/were plans to add a way to get it in-game without the GTC

@fanta I don't know no I didn't play nethack. apparently the only effect the fakes have is if you offered it to the gods, you'd get a luck and alignment penalty and make the gods angrier, other than that it just means you have to identify it to know if it's the real amulet you need or a fake

[2025-07-07 23:00] fanta  (Reply)
they also did honor the first people who got it via datamining right? so maybe they added multiple ways to obtain the same item. 1 option for the tech guys and 1 for the game explorers.
  (react: x×1)

[2025-07-07 23:00] hämis248
the devs have only ever honored 2 things, bammalam (which later turned out to be a mistake), and the pre-modding update wak decryptors

[2025-07-07 23:01] fanta
ah okay maybe i remembered that wrong, i thought the first people getting to the orb were mentioned in the credits.

[2025-07-07 23:05] fanta  (Reply)
''The cheap plastic imitation of the Amulet of Yendor has no effect while worn, outside of the standard 1-nutrition loss every 20 turns. Every fake Amulet of Yendor minus the one on the Rogue level will appear as "the Amulet of Yendor" until identified as otherwise.[6][7] If the hero attempts to leave the dungeon through the up stair on dungeon level 1 and has only a fake Amulet, they will escape the dungeon and end the game instead of proceeding to the Elemental Planes.'' -nethackwiki.com

[2025-07-07 23:05] fanta
so the one we got is probably the real deal i guess

[2025-07-07 23:05] Lymm
Well, the amulet of yendor that you get in future runs after the 34 orb ending also has no effect

[2025-07-07 23:06] fanta  (Reply)
that is a good point..

[2025-07-07 23:10] theh*ckromancer
also possible that the intended message from the devs is that the philosopher's stone, the most coveted object in alchemy, can never be truly attained. the "you shouldn't have this" message plays into it a bit but it's a stretch to be sure

[2025-07-07 23:10] fanta
but the moment you get it, you get the full benefits. you could say in future runs its just meant as an accessorie for you achievment. but that would be too easy considering you can lose the crown right?

[2025-07-07 23:11] fanta
you can lose the crown right? or am i misinformed

[2025-07-07 23:11] Lymm
It definitely seems like the real deal, at least in that the game doesn't seem to care how you get the 34th orb for the sake of the 34 orb ending

[2025-07-07 23:18] fanta  (Reply)
the lore around it definitely suggests that its basically unobtainable, or at least the existence is not proven.

[2025-07-07 23:18] fanta  (Reply)
where is that message from? idk about that one

[2025-07-07 23:24] Lymm
Can't remember if it's when you pick up the orb or just when it drops from the GTC

[2025-07-07 23:25] Lymm
There's also that other 34 orb ending message in the code that is like "Thanks for all the fish" (but in Finnish), and I don't think anyone has ever seen that. Not sure if it's just that we don't know how to trigger it or if it's completely unreachable, I'm not good at reading this stuff

[2025-07-07 23:25] hämis248  (Reply)
it's the pickup message

[2025-07-07 23:25] hämis248
every orb has one

[2025-07-07 23:31] fanta  (Reply)
well i guess no one ever died with 34th orb work completion to get the credits right? FF said in his videos that ur unkillable in that state.

[2025-07-07 23:31] fanta
but weird that these credits exist if unreachable. maybe dev troll but mhhh

[2025-07-07 23:32] Lymm
I think the fish message requires a separate flag

[2025-07-07 23:34] fanta
but if it triggers it would be in the credits right? meaning death is necessary

[2025-07-07 23:36] fanta
maybe fish is the way to die at that point ?hint?🧐 😬

[2025-07-07 23:37] Lymm
I'm not sure, it might just be a log message? I can't read lol
  (react: entity_master_blinding×1)

[2025-07-07 23:37] Lymm
I do think there are ways to die in that state though. The trailer altar is one

[2025-07-07 23:39] Lymm
Cessation probably works too

[2025-07-07 23:42] fanta
well trailer altar is not possible right? and cessation how? overflowing status effects?

[2025-07-07 23:43] Lymm
Trailer altar is easy, but not possible in NG+28

[2025-07-07 23:44] Lymm
And I mean the long distance teleport with cessation

[2025-07-07 23:44] Lymm
Both of these methods have in common that the player just gets deleted, so it should bypass any immortality checks

[2025-07-07 23:47] fanta  (Reply)
oh? i thought theres no way to get one to spawn or whatever.

[2025-07-07 23:47] Lymm
Huh? It's super easy to find if you know where to look

[2025-07-07 23:47] fanta  (Reply)
yea its like poly but you cant really die in that state or can you? never heard of that

[2025-07-07 23:48] Lymm
You die instantly

[2025-07-07 23:49] fanta  (Reply)
just looked it up yea, never seen on or heard that those can spawn. knowledge gained

[2025-07-07 23:51] fanta  (Reply)
its got something to do with the long distance cast? if you just use it as is you just plop back into existence once its done right?

[2025-07-07 23:52] Lymm  (edited)
~~I haven't actually tried it before, but I've heard~~ it's a way to consistently die
(just not in NG+28)

[2025-07-07 23:54] Lymm
This is what it looks like when you die to the trailer altar though
  📎 noita-20250321-192134-1720471988-00004336.gif (11628730 B)  https://cdn.discordapp.com/attachments/1380404096535760986/1391915369127739562/noita-20250321-192134-1720471988-00004336.gif?ex=6a52c9b4&is=6a517834&hm=637817b14aaad2512af2fc7247bf927a7156a0dec24c7efa285a6127be5ac04d&

[2025-07-08 00:01] fanta
interesting, never actually seen the full trailer til now, they also use it in the same way

[2025-07-08 00:06] Lymm
Definitely makes me want to try using it to see the credits after the 34 orb ending

[2025-07-08 00:07] Lymm
I find it hard to believe no one has seen the credits, surely people have died in that state in other ways

[2025-07-08 00:08] hämis248
I think it's very easy to believe if there's no way to see them (i.e. due to an unobtainable flag or other state)

[2025-07-08 00:12] fanta
https://www.youtube.com/watch?v=TpUwouxCgDI
  [embed] POLY 'ED IN A 34 ORB BOSS FIGHT || FINALE: Noita 34 Orb Run #5
  NEW T-shirt and AWESOME Merch collection @ www.golivemerch.com/lst
  
  Twitch Stream: www.twitch.tv/letssuffertogether
  
  Paypal For Quick Donations: PayPal.Me/LSTSuffer
  
  Noita Epilogue update is out now. It's one of our biggest updates yet and is also going to be the last major update for Noita. The change list alone is 319 entries long. While this ...

[2025-07-08 00:12] fanta
found one with the credits

[2025-07-08 00:14] Lymm
??? The ending was never triggered

[2025-07-08 00:14] fanta
its mods enabled i saw

[2025-07-08 00:14] fanta
nvm

[2025-07-08 00:14] Lymm
I mean he didn't turn in the orbs at the altar

[2025-07-08 00:14] Lymm
He just had 34 orbs and then died before finishing the run?

[2025-07-08 00:15] fanta
he did turn them in at about 1:00:00

[2025-07-08 00:16] fanta
but still, its modded, that might matter right? theres flags for stuff like that right

[2025-07-08 00:17] Lymm
Oh lol, I skimmed and saw the boss fight and he still had non-infinite health

[2025-07-08 00:17] Lymm
But how did he even get polyed after it, I thought the ending gave you poly immunity?

[2025-07-08 00:18] fanta
you can get rid of the poly immunity with some enemies attack they said

[2025-07-08 00:19] Lymm
Oh with the weakening mage, I see

[2025-07-08 00:19] Lymm
Well that's underwhelming lol, so much for eternal life

[2025-07-08 00:19] Lymm
But I guess you don't die as minä, so maybe that counts for something..? Idk

[2025-07-08 00:20] Lymm
And like you said, mods... Not that I think it actually checks for them

[2025-07-08 00:21] fanta
https://www.youtube.com/watch?v=0TcHDjjYV3c
  [embed] 34 Orb Run
  Noita full 34 orb run (finally with amulet at the end)
  Watch live at https://www.twitch.tv/sturdybread
  
  See the link below if you are interested in the game!
  https://store.steampowered.com/app/881100/Noita/

[2025-07-08 00:21] fanta
here would be an unmodded one

[2025-07-08 00:23] fanta
but still no message

[2025-07-08 00:23] fanta
leads me to believe the fish is a lie

[2025-07-08 00:23] fanta
*troll

[2025-07-08 00:24] Lymm
Still dying as a sheep

[2025-07-08 00:25] fanta
you think thats the flag you were talking about?

[2025-07-08 00:25] Lymm  (Reply)
Probably lol

[2025-07-08 00:26] fanta
just saying.. if its bound to 34 orb runs, and it cant be triggered just by doing 34 orbs

[2025-07-08 00:26] fanta
weird enough

[2025-07-08 00:26] Lymm
I'm sure Mr. Hämis could tell us more about the fish flag lol

[2025-07-08 00:27] Lymm
I see a flag called [__34_orb_end_credits]

[2025-07-08 00:28] Lymm  (edited)
~~But the decompiled code for me fails to even reference it so idk,~~ I can't read

[2025-07-08 00:30] Lymm  (edited)
~~It's in the assembly but not in the C++.~~ Idk I don't know how to use Ghidra

[2025-07-08 00:33] fanta
its like there would be a layer on top of getting the the amulet of yendor. youd think youre done with the game after getting the philosophers stone and basically becoming god.. but then theres still this fish mysterie.. devs maybe just leave themselves backup puzzles in case the community solves the riddles too quick

[2025-07-08 00:33] Lymm
Okay actually I don't think the fish thing is a log message, I think it's an alternate flag, and the QR code loading stuff happens if the flag is that 34 orb credits one OR the fish one

[2025-07-08 01:17] Lymm
But the QR code doesn't display in the credits, and idk if it displays at all, so not really sure what the point of it is other than as a troll

[2025-07-08 07:56] Lymm
Just finished testing ending a 34 orb run at the trailer altar without mods, no difference though, credits play as normal

[2025-07-08 08:38] NathanSnail 🐌
the qr is never displayed in game

[2025-07-08 08:42] Lymm
Sad, but to be expected

[2025-07-08 09:55] fanta
to think that the devs would leave a clue like that easily accessible for you guys.. sounds too simple, but maybe im wrong

[2025-07-08 09:58] fanta
a bit off topic - got curious after seeing the dying methods from the streams yesterday, i hoped i could get kivi out polymorphed. but yea i was almost sure someone has tried that before
  📎 noita-20250708-105235-1393333425-00080588.gif (7156226 B)  https://cdn.discordapp.com/attachments/1380404096535760986/1392067364048080917/noita-20250708-105235-1393333425-00080588.gif?ex=6a52ae82&is=6a515d02&hm=312103542f7e0d4c37487770bfc6f6a8dfb23779dbb2918445d2f162062146df&

[2025-07-08 09:59] fanta
whats the reason for him still not being able to polymorph? i even shifted water via leviathan

[2025-07-08 10:29] fanta
also doesnt work with polycircle, so its not about the stain i guess?

[2025-07-08 10:32] NathanSnail 🐌
`<Entity tags="enemy,mortal,human,hittable,homing_target,teleportable_NOT,boss,polymorphable_NOT,miniboss,music_energy_000,necrobot_NOT,glue_NOT,touchmagic_immunity" name="$animal_boss_sky" >`

[2025-07-08 10:32] NathanSnail 🐌
`polymorphable_NOT`

[2025-07-08 10:51] fanta  (Reply)
do i not have the same tag if i have polyimmunity status effect? because that projectile would overwrite that for me, but not for kivi

[2025-07-08 11:34] NathanSnail 🐌
no

[2025-07-08 11:34] NathanSnail 🐌
you get protection polymorph game effect
  (react: txt_NoitaThanks×1)

[2025-07-08 17:22] Lymm
I still think it's probably a bug that the weakening mage can remove your protection effects in the 34 orb ending... Really undermines the whole immortality thing

[2025-07-08 17:29] Lymm
Normally protection all also protects you from debuffs, so why not the weakening one?

[2025-07-08 17:59] theh*ckromancer
vulnerability is meant to remove your protection effects and make you weaker to damage types so they likely didn't make an exception for that immunity

[2025-07-08 19:44] fanta
or its actually a fake yendor or a weaker one, but i find that answer unsatisfying. not that this matters

[2025-07-08 19:47] fanta
it is pretty weird that you can just keep it and it not having effect anymore

[2025-07-08 20:41] fanta  (Reply)  (edited)
this message would also be kinda nonsense if you did the ''quest for the 34th orb'' correctly, unless that message could change somehow, but i bet you guys would know if there was another message

[2025-07-08 21:23] fanta
''This secret should not have been available for you.'' was the exact words btw (wiki), pretty direct.
  (react: thumbsup×2)

[2025-07-09 12:41] fanta
could the moon orb still be a thing or was that completely removed from code? was it even really implemented at some point?

[2025-07-09 12:58] fanta
or would it be possible for an orb to just spawn naturally without GTC? if so, could it have a different message? im thinking like depths of hell. but i guess the guiding powder would just lead you to it.

[2025-07-09 13:08] NathanSnail 🐌  (Reply)
Orbs spawn in several places in the world

[2025-07-09 13:14] fanta  (Reply)
also maybe its worth mentioning that if you pickup the 34th orb from a parallel world (corrupted), it doesnt show that message. they also dont seem to get the follow up message (familiar orb..) if picked up multiple times. though i cant say for certain if the message would show up the first time you get the corrupted 34th as i cant find footage on that.

[2025-07-09 13:15] fanta  (Reply)
well yea ik, but i meant the 34th orb specifically sorry.

[2025-07-09 13:16] fanta
or generally extra orbs apart from the regular ones we know about

[2025-07-09 13:20] fanta  (Reply)
here im referring to FF's 36 orb run stream btw. when he picked 35th and 36th as corrupted orbs, it showed the same message (you discovered an orb of corrupted knowledge)

[2025-07-09 22:12] hämis248  (Reply)
no and no
  (react: txt_NoitaThanks×1)

[2025-07-09 22:12] hämis248
that entity path is not referenced or loaded elsewhere

[2025-07-09 22:13] hämis248
(unless it's decoded from an obfuscated *and* encrypted string, I guess, but the loading would also have to be pretty hidden if I didn't find it)

[2025-07-10 00:11] Abyssaloid  (Reply)
Is it not certainly the case that certain seeds could have large groupings of pixels that could all lead to the Familiar Orb of True Knowledge?

[2025-07-10 00:13] hämis248  (Reply)
Technically every seed does

[2025-07-10 00:13] hämis248
due to coordinate rounding at large distances (the "far lands" option on orb atlas)

[2025-07-10 00:14] hämis248
if you go out 28ish PWs on both axes you can get 10x10 squares which have only a single drop due to rounding

[2025-07-10 00:14] hämis248
(or 280ish for a 100x100 square, but that's a bit excessive)

[2025-07-10 00:14] Abyssaloid  (Reply)
I agree with this rhetoric.

[2025-07-10 00:15] hämis248  (Reply)
My idea was that changing the first pixel to white specifically is a change with so little information content that I find it almost impossible to believe it actually means anything

[2025-07-10 00:15] hämis248  (edited)
no position or color information, basically flipping 1 bit in terms of information complexity

[2025-07-10 00:17] Abyssaloid  (Reply)
Ooh,

[2025-07-10 00:20] Abyssaloid  (Reply)
You know this gets me thinking, I wonder if more than just the Amulet itself is meant to be attained via legitimately attaining the 34th Orb.

[2025-07-10 00:21] Abyssaloid  (Reply)
The fish are such a mystery in all this imo.

[2025-07-10 00:23] Abyssaloid  (Reply)
Knowledge Gained.. Never knew this existed, crazy.

[2025-07-10 00:30] Abyssaloid  (Reply)
Indication that there's certainly a step or some steps to take prior to reaching such. That is, in a way different to in order or steps than was already taken to achieve that of which should not have been available to us.

[2025-07-10 00:31] hämis248  (Reply)
But the text is the same no matter what, there's no way for the game to spawn a "special" orb 13 with different pickup text

[2025-07-10 00:31] Abyssaloid  (Reply)
🤔

[2025-07-10 00:31] hämis248
at least, not without the text appearing in the translation csv, which would be a bit easy to find

[2025-07-10 00:32] hämis248
It seems more like the entire orb is what wasn't meant to be available, not the specific method of obtaining

[2025-07-10 00:32] Abyssaloid
Ah, that also makes sense too.

[2025-07-10 00:32] Abyssaloid
I guess flags and such have already been decompiled to reflect this?

[2025-07-10 00:32] hämis248
wdym flags

[2025-07-10 00:33] Abyssaloid
Asin game or player states and/or world/player 'flags' that the game may be recording somehow in order to determine if the orb in question was obtained 'correctly'.

[2025-07-10 00:34] hämis248
there are run and persistent flags yeah

[2025-07-10 00:34] hämis248
and those are easy to check

[2025-07-10 00:34] hämis248
any secret interaction would have to use much more obfuscated data tracking

[2025-07-10 00:34] Abyssaloid  (Reply)
I figured as much, hmm..

[2025-07-10 13:59] fanta  (Reply)
but then why would the parallel world gtc orb (corrupt) not show the same message? did they just miss coding it specifically for corrupted orbs? as i have seen, corrupted orbs seem to show the same message always. (found a corrupted orb of knowledge or smtng)

[2025-07-10 14:03] fanta  (Reply)
well yea, would be logical, but i think there should be a different message then right? and i think the consensus here was that there is no extra message we dont know about unless encrypted or smtng

[2025-07-10 22:07] Lymm  (edited)
Do the corrupted orbs always give that message "found an orb of corrupted knowledge" or whatever, overwriting the normal message? If you find a cursed orb before the corresponding main orb, do you even get the normal message for the first time you pick up the orb (before it changes to "familiar knowledge")?

[2025-07-10 22:12] hämis248
I feel like I remember checking specifically that in my 100% run

[2025-07-10 22:12] hämis248
The corrupted ones were definitely always corrupted even if they were the first pickup

[2025-07-10 22:13] hämis248
but idr if the main world one still showed the message despite no longer being the first pickup

[2025-07-10 22:13] hämis248
I think they did, since they definitely still contained the spells

[2025-07-10 22:35] Lymm
I bet if you picked up a corrupted 34th orb then the non-corrupted 35th orb you'd still get the corrupted message then the forbidden message

[2025-07-10 22:35] Lymm
Like it's probably just that the cursed orbs overwrite the usual message

[2025-07-10 23:53] hämis248  (Reply)
iirc this was the behavior, I thought about it more but forgot to post the conclusions 😭

[2025-07-10 23:53] hämis248
Corrupted orbs are different IDs and don't interfere with the behavior of the main world ones at all

[2025-07-10 23:53] hämis248
I do also remember the spark bolt inside the 34th orb

[2025-07-11 00:16] Abyssaloid
I wonder if un-cursing orbs has anything to do with anything.

[2025-07-11 00:21] hämis248
doubtful, the PW-ness just isn't stored

[2025-07-11 00:28] hämis248  (Reply)
now that I've used up half a terabyte of network capacity, I can do fancy things like this in one click
  📎 image.png (11941 B)  https://cdn.discordapp.com/attachments/1380404096535760986/1393010906505674914/image.png?ex=6a52d181&is=6a518001&hm=00a9eb5ac3635bd4caf31e183bd6646cf263560e934dbd1d0092bc69edda2cc9&

[2025-07-11 00:31] hämis248
the eyes appear in a considerably later commit in my recollection, that particular commit contains quite a bit, but most notably *it also contains the 34 orb ending*

[2025-07-11 00:32] hämis248
so the GTC orb is definitely the intended way to get it

[2025-07-11 00:34] hämis248  (edited)
That update also contained the Fungal Colony perk, the Gamble perk (!!), glue hiisi, the mimic charming mechanic, and vault puzzle pixel scenes, and that's about it

[2025-07-11 00:34] hämis248
so the correlation is almost certainly not a coincidence

[2025-07-11 00:36] hämis248
The moon orb line was commented out since the moon altar was introduced in the 5 Oct 2019 patch, so it's not related

[2025-07-11 00:36] Abyssaloid  (Reply)
Noted. :]

[2025-07-11 00:37] hämis248
GTC orb entity was present in the files since the first EA release but was never referenced until the Feb 2021 patch

[2025-07-11 00:37] hämis248
so that settles the 34 orb obtaining mystery somewhat definitively in my opinion, you're definitely supposed to get it from a GTC

[2025-07-11 00:37] hämis248
(I'm surprised no one checked this earlier? Or at least, I haven't heard about it)

[2025-07-11 00:41] Abyssaloid
Wowzas..

[2025-07-11 00:58] Abyssaloid
To have this kind of seeming certainty in something feels pretty good.

[2025-07-11 01:02] hämis248
EoE was added on 15 and 19 Oct 2020, so it's hard to say whether they had it specifically in mind when creating the ending

[2025-07-11 01:04] hämis248
At the time of the Feb 2021 patch, Levi did not exist, and GTCs spawned exclusively from EoE, Greed Die, and in biomes. Greed Die and EoE are essentially the same mechanism so it's hard to imagine some sort of reverse engineering effort wasn't expected to crack those

[2025-07-11 01:11] hämis248  (edited)
Also of note, Orb 11's pickup string was added to the translation file on 16 Oct 2021, at the same time EoE was being finalized (but when the orb still couldn't actually spawn)
  (react: txt_NoitaHmm×1)

[2025-07-11 01:15] hämis248
More goodies! There exists an orbroom_11 which references a book_11 which doesn't exist. The orb room was present from game launch but was modified on 29 May 2020 to add extra gold vfx particles, which indicates it was still at least in the minds of some dev

[2025-07-11 01:16] Abyssaloid
Whaaat

[2025-07-11 01:16] hämis248
It also would have potentially contained a large heart, but that line was commented out since first public release

[2025-07-11 01:16] hämis248
I think you don't need me to tell you that this biome is never referenced

[2025-07-11 01:21] hämis248
There's also a `book_all_spells` with the following contents:
## Map of Gnosis
None other than you is teacher of the truth,
wherever and from whatever source it is manifest.

You hear nothing true from me which you have not first told me.

Truth, when did you ever fail to walk with me,
teaching me what to avoid and what to seek....
Without you I could discern none of these things.

[2025-07-11 01:21] hämis248
(never referenced too)

[2025-07-11 01:22] NathanSnail 🐌  (Reply)
the funny dev item
  (react: txt_lmao×1)

[2025-07-11 01:22] hämis248
you know what I'm curious

[2025-07-11 01:22] hämis248
what's the 11 orb room look like anyway

[2025-07-11 01:22] hämis248
time to find out

[2025-07-11 01:22] Abyssaloid
Honestly this is really piquing my curiosity.

[2025-07-11 01:26] hämis248
uh, hmm, what?

[2025-07-11 01:26] hämis248
one moment please
  (react: spell_necromancy×1 entity_mulkkio_sweat×1 question×1)

[2025-07-11 01:27] hämis248
ok this is gonna take a minute ghidra has to auto-analyze this

[2025-07-11 01:28] NathanSnail 🐌
strings file might be interesting

[2025-07-11 01:29] hämis248
I was just doing a git grep of a few things bc why not, book_all_spells is present in the exe strings before 1.0 but not after

[2025-07-11 01:29] hämis248
is that what you were referring to w.r.t dev item

[2025-07-11 01:29] NathanSnail 🐌
no

[2025-07-11 01:29] NathanSnail 🐌
it does some funny stuff when you have it

[2025-07-11 01:29] NathanSnail 🐌
centres camera
  (react: thumbsup×1)

[2025-07-11 01:30] NathanSnail 🐌
i think it also enables the dev spell picker

[2025-07-11 01:30] hämis248
oh it does center the camera

[2025-07-11 01:30] hämis248
no other effects for me that I can tell

[2025-07-11 01:31] hämis248
I don't think it's the book that enables the spell picker :txt_lmao:
  📎 image.png (9381 B)  https://cdn.discordapp.com/attachments/1380404096535760986/1393026932127437011/image.png?ex=6a52e06d&is=6a518eed&hm=c11387ba3ce29faeb21b58eaec941aa3621f40014dbd1dae786526606195acf6&

[2025-07-11 01:33] hämis248
ok seems like it was just part of a spell lab gamemode, nothing to see here

[2025-07-11 01:33] hämis248
the name overlap is purely coincidental probably

[2025-07-11 01:33] Abyssaloid
Tragic.

[2025-07-11 01:34] hämis248  (Reply)
this is nothing btw, they added that to every orb room

[2025-07-11 01:34] hämis248
presumably in order in file explorer and forgot some of them don't actually exist

[2025-07-11 02:42] Abyssaloid
Hmm

[2025-07-11 02:42] Abyssaloid
This looking at dates has got me thinking,

[2025-07-11 02:43] Abyssaloid
Are we certain yet of that of which the lava tower is designed to point towards?

[2025-07-11 02:44] hämis248
no, because it was kind of added a few years late, but it's assumed to be one of null altar, mecha kolmi, and meat realm

[2025-07-11 02:45] hämis248
null altar lines up the best and makes the most sense

[2025-07-11 02:47] Abyssaloid
And what of the snow biome $ down arrow?

[2025-07-11 02:48] hämis248
That's always been suspicious and mysterious

[2025-07-11 02:49] Abyssaloid  (edited)
That’s good, it would be suspicious to me and noticeably inconsistent if a giant arrow was utilized to point to what I think the majority of the involved community is already aware of compared to the scenario in which a small-ish hidden symbol with an arrow is etched into the background wall under the snow. You know?

[2025-07-11 02:51] Abyssaloid
I suppose we don’t know the date of which that arrow was added?

[2025-07-11 02:52] hämis248
uh we (I) could check

[2025-07-11 02:52] hämis248
we know the date of when everything was added

[2025-07-11 02:52] hämis248
uh, once I figure out where it is

[2025-07-11 02:53] NathanSnail 🐌  (edited)
`data/biome_impl/static_tile/temples-assets/watchtower_fg.png`

[2025-07-11 02:54] hämis248
no, the $ one

[2025-07-11 02:54] NathanSnail 🐌
why is one of the directories kebab

[2025-07-11 02:54] NathanSnail 🐌
oh that

[2025-07-11 02:54] hämis248
it's in weather_gfx/edges/something

[2025-07-11 02:54] hämis248
I think

[2025-07-11 02:54] NathanSnail 🐌  (edited)
data/biome_impl/liquidcave/liquidcave_corner2.png

[2025-07-11 02:54] hämis248
er, nvm

[2025-07-11 02:54] hämis248
oh

[2025-07-11 02:55] hämis248
added in 1.0

[2025-07-11 02:55] NathanSnail 🐌
any changes?

[2025-07-11 02:55] hämis248
nop

[2025-07-11 02:55] NathanSnail 🐌
its just kind of in the image

[2025-07-11 02:55] NathanSnail 🐌
ig its always been there then
  (react: white_check_mark×1)

[2025-07-11 02:56] NathanSnail 🐌
did liquidcave exist before then?

[2025-07-11 02:56] hämis248
no

[2025-07-11 03:11] Abyssaloid  (Reply)
Which means way too much stuff added around that time to possibly discern correlation?
  (react: white_check_mark×1)

[2025-07-11 03:11] Abyssaloid
Unless my understanding is abit off.

[2025-07-11 03:14] NathanSnail 🐌  (Reply)
😭

[2025-07-11 03:14] hämis248
wait, how did I get to this channel

[2025-07-11 03:14] hämis248
discord?

[2025-07-11 03:14] NathanSnail 🐌
where is this meant to be

[2025-07-11 03:14] NathanSnail 🐌
immersive mimic

[2025-07-11 03:14] hämis248
#mod-development

[2025-07-11 03:14] hämis248
which is the chat I was looking at

[2025-07-11 03:15] hämis248
er, #mod-general

[2025-07-11 03:15] hämis248
one of those

[2025-07-11 05:14] theh*ckromancer
I always assumed the moon orb was supposed to be in that empty spot in the sky works before the sun quest was added  since it looks like about the shape of an orb room

[2025-07-11 05:32] hämis248  (Reply)
that's where the hell orb is :entity_hamis:

[2025-07-11 05:37] theh*ckromancer
so it's just mirrored generation and likely wasn't intended to be an orb room then?

[2025-07-11 05:37] hämis248  (Reply)
it's not even on the biome map

[2025-07-11 05:37] hämis248
they couldn't make it an orb room fi they wanted to

[2025-07-11 05:38] theh*ckromancer
interesting and unfortunate

[2025-07-11 09:17] Lymm  (Reply)
I've looked into it a lot. It was in the game long before 1.0, but was renamed, then temporarily, probably accidentally, removed and then added back...

[2025-07-11 09:18] Lymm
https://discord.com/channels/453998283174576133/1063583558154854521/1333728613190598687

[2025-07-11 09:19] Lymm
Before liquidcave was liquidcave (alchemy lab), liquidcave was townunder (twisty passages)

[2025-07-11 09:20] Lymm
But yeah, there was a patchnote when it was added that said secrets... Idk.
There was also an inaccessible beta branch around the time it was added -- did anyone ever get access to that?

[2025-07-11 09:22] Lymm  (edited)
Also the position changed (https://discord.com/channels/453998283174576133/1063583558154854521/1333970928572563568) so I'm not sure it's really meant to be an arrow pointing to something.
However... If you follow it down far enough, you reach the message that says "This is very clever of you, knower to be" or whatever

[2025-07-11 09:22] NathanSnail 🐌
might be cool to somehow visualise the git history of noita

[2025-07-11 09:22] NathanSnail 🐌
not reallly sure how

[2025-07-11 09:23] Lymm
The beta branch I'm still wondering about is `test_20200528` if anyone somehow magically has a way to access this. It said access denied when I tried to get it through the steam depot

[2025-07-11 09:30] Lymm
Literally secret beta branch the day before the symbol was added in beta 😠

[2025-07-11 09:32] Lymm
Based on how they accidentally commented out the code to render it between 1.0 and Epilogue, how silly would it be if they messed up their git repo somehow and had the secret associated with that symbol being tested in that beta branch but forgot to merge the actual secret into main when they added the hint for it

[2025-07-11 09:36] NathanSnail 🐌
i think it would surely get merged at some point

[2025-07-11 09:37] Lymm
It took them six months to notice the hint was commented out, could have been something Petri worked on and then just forgot and assumed it was already there

[2025-07-24 01:01] Abyssaloid  (Reply)  (edited)
I meant to ask back then, by the way. When you put "The Gamble perk(!!)", did it have some kind of significance to you? Or did I not get the memo of a certain usage of '!!'?

[2025-07-24 01:02] hämis248  (Reply)
no I just love gambling

[2025-07-24 01:02] Abyssaloid
LOL, understandable.

[2025-07-24 01:02] hämis248
I use parentheticals as a way to include asides that are often not relevant to the un-parenthesized sentence flow

[2025-07-24 01:02] hämis248
in this case just being a non-verbal indicator

[2025-07-24 01:03] Abyssaloid  (edited)
Understood, very good. :} 😂 (Gambling, everyone's favorite)
