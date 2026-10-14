# Eye Portal Room Background Noise

- category: silmä-secrets-storehouse
- channel id: 1407287411557273640
- messages: 23

---

[2025-08-19 09:57] Mr. Shyness
Ok, Maybe Im just throwing something at the wall to see if yall think it'll stick. But I'm looking for anything thats Eye Related or "Absence"  related from the Cipher "SEEKING TRUTH, THE WISE FIND INSTEAD ITS PROFOUND ABSENCE." One thing I noticed in this room within its boundaries is this low frequency noise. Feel free to delete this if this theory is completely blank but the absence of noise in a eye room. I don't know of any other uses, if this has ever been datamined, or if the specific frequency of noise that gets played to suppress all other noises is a detail thats elsewhere that I just haven't noticed yet.
  📎 Screen_Recording_2025-08-19_015114.mp4 (18466296 B)  https://cdn.discordapp.com/attachments/1407287411557273640/1407287412648050709/Screen_Recording_2025-08-19_015114.mp4?ex=6a52ae49&is=6a515cc9&hm=beb7a3784273ad2d604c0cb198d253aebf92dce17993f61e04d4069c3c63b9da&
  (react: eyeglyph_up×1)

[2025-08-19 10:50] NathanSnail 🐌
```xml
    <AudioLoopComponent
        file="data/audio/Desktop/fx.snd"
        event_name="fx/fx_concentration"
        calculate_material_lowpass="0"
        auto_play="1" >
    </AudioLoopComponent>

    <AudioLoopComponent
        file="data/audio/Desktop/misc.snd"
        event_name="misc/teleport_emitter_loop"
        calculate_material_lowpass="0"
        auto_play="1" >
    </AudioLoopComponent>
```
its presumably the fx_concentration thing

[2025-08-19 10:50] NathanSnail 🐌
i assume the overall effect is mostly done in the fmod project

[2025-08-19 11:01] Mr. Shyness
I see. Dont see how it could be related then to the eye gliph besides  the fact that the room itself is a eye. With 8 spells that are seed based.

[2025-08-19 11:01] Mr. Shyness
Oh well. I think Ill close the chat then if thats all there is to that room.

[2025-08-19 18:12] Abyssaloid
8 spells? An eye?

[2025-08-19 18:13] Abyssaloid
https://cdn.discordapp.com/attachments/817530812454010910/1324931490295058432/EyeSpy.gif

[2025-08-19 18:13] Abyssaloid
I wonder if there’s a 3 anywhere.

[2025-09-02 09:54] https://noita.wiki.gg/User:UserK
Eyes have 5 states, 8 spells take away 5 states is 3
Eye room meaning is 8 3 :spell_all_seeing_eye:
  (react: eyeglyph×1)

[2025-10-25 15:16] Mixer
It would be nice to try to look at the spectrogram, but we need "clean sound"

[2025-10-25 15:17] https://noita.wiki.gg/User:UserK
clean sounds can be extracted p sure

[2025-10-25 15:17] https://noita.wiki.gg/User:UserK  (edited)
and if not they can be simulated i think, assuming we can get a sound isolated in-game, we can use mods to summon an entity with the same sound components as that room

[2025-10-25 16:20] Mixer
This is what I got
  📎 90009a31-f51b-4618-9092-c10071b909a9.png (468823 B)  https://cdn.discordapp.com/attachments/1407287411557273640/1431663832329097216/90009a31-f51b-4618-9092-c10071b909a9.png?ex=6a530818&is=6a51b698&hm=bc49cbb85163e564e4219ccf129238e1bfe7fe8adfa40d08ad94c0fe04a5eb40&

[2025-10-29 10:05] Kaiyn  (Reply)
This kind of looks like the shape of the world, Walls on the left and right for EDR and the holy mountain on the left

[2025-10-29 13:57] Mixer  (Reply)
If you're talking about the hills at the very beginning and end, it's because I couldn't get rid of them because I turned the game on and off.

[2025-10-29 16:51] https://noita.wiki.gg/User:UserK
there have been too many times people have tried to liken noise to the world map imo, i think it is def a stretch

[2025-10-30 11:37] Kaiyn  (Reply)
Oh absolutly, I think if they did hide it in a spectrogram, it would be more obvious
  (react: thumbsup×1)

[2025-10-30 11:37] https://noita.wiki.gg/User:UserK
fair enough

[2025-10-30 11:37] https://noita.wiki.gg/User:UserK
i have def seen people genuinely argue similar ideas saying it was intended by nolla lmao

[2025-10-30 11:38] Kaiyn
Was just my first smoothbrain thought, Fantisisint that I would be one to help solve a puzzle haha

[2025-10-30 11:38] Kaiyn  (Reply)
Lol, Unless someome worked at Nolla, they talkin Kakkakikkare

[2025-10-30 11:38] https://noita.wiki.gg/User:UserK
yeah lmao, honestly im always of the personal belief that people give nolla too much credit with many of their theories, but it is a simple fact there are a lot of strange oddities in the game that have never quite led up to anything

[2025-11-02 16:29] ordity
In short, the "walls" at the beginning and the end of the audio file are an artifact of how digital audio and spectrograms work. It is entirely expected on any digital recording.

Basically due to how digital audio that is computed by your computer and how it is later translated into an analog signal that you can hear, pretty much every digital recording will have a pop / click at the beginning and the end (unless it is timed perfectly down to a `1 / 44100th` of a second, or the recording tool itself fades the audio in and out). If you analyze the frequency of that click / pop sound, it will show up as a short signal on all frequencies at once. This is what you see as the "walls" on that spectogram.

If anything was to be even remotely interesting there, it's the smaller "pillars" in the middle of the sound. They are what is actually present in the audio signal itself. However it's still very unlikely there is anything at all there, and way more plausible explanation for those is that this is just an artifact of the synth they used to generate that low-end humming, or there is a very small layered noise sample, like a vinyl crackling sound. They're interesting though in the fact that they add a bit of ambience that you can't really *hear* consciously (unless you are very experienced to look out for those), but you can definitely *feel* it, and if it was gone you would recognise that something's off with it, even if you probably wouldn't be able to point out what it is.
