# what if eye message is not a puzzle but the key itself

- category: silmä-secrets-storehouse
- channel id: 1377955476746010644
- messages: 2

---

[2025-05-30 11:23] Mik
Didn't find anything similar so...

My assumptions is: 
eye is not sypher but rather instruction where to go 

eye left means teleport to the left, right means to the right etc...
centered eye mean take evil eye and look around 

where to start - dunno, think buried eye is a way to go
buried eye also can be spawn in parallel world 

may be there a script like in the lake hut or medidation cube

why?
- eye at temple filled with tele juise
- tele juse 100% percistent (according to the wiki)
- wen taking evil eye at fungal altar it shows 3 open eye with middle position

[2025-05-30 17:18] Lymm
This kind of  idea has been mentioned dozens of times (though interpreting the center eye as "take the evil eye and look around" is one variation of it I haven't heard before), but the question is why the eyes would have patterns like text if it was directions based on the individual eyes.

Also, how do you decide how far to teleport? The random amount from teleportatium is going to take you to a different place every time, even if you look in the same direction at each step. 

And how would you interpret multiple messages? There's no specific order for them in game, so would you just do all the directions back to back? Why would they be split across messages of different lengths if it was meant to be interpreted that way?

Several people have looked at the sum of all the individual eyes as a 2D vector to see where they're pointing overall. Because of the known pattern where triangles of eyes have base 5 values less than 83, there are fewer left eyes than right eyes, and fewer down eyes than up eyes, so it points somewhat up and to the right on average. People have tried going to this location interpreted as coordinates in pixels or chunks, but unsurprisingly it's way up in the sky and there is nothing there, and no place to stand if you were teleporting there, so you would probably be falling and get misaligned with the instructions if you tried. 

Maybe the biggest problem with this kind of interpretation though is that there's not any code that checks any specific location that isn't known about from decompiling the game, nor any code that references the eye data in the entire engine. Since there is no reference to the eye data anywhere, nor any place the data is repeated, there can't be any kind of in-game feedback from following them as directions, so even if you did it, nothing would happen.

This all points to the eyes really just being encrypted messages and nothing else.
