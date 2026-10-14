# The Mystery of the QR Noise

- category: silmä-secrets-storehouse
- channel id: 1473579690798223464
- messages: 13

---

[2026-02-18 07:19] orionsayshi 🗡  (edited)
Information to note for those interested in the noise:

• No, it doesn't secretly contain another hidden version of the original qr code exactly. The simple reason why it looked that way is that noise applied over the black pixels was inherently different than noise applied over the white pixels. This left a faint qr code in what should've been extracted noise.

• The noise matches most closely with Gaussian noise.

• The noise contains some peculiar patterns that do not occur randomly in any known noise generator. Specifically, certain rows inexplicably match with unusual similarity to other rows when looking at specific color channels.

• The entire image is 468x468 pixels.

• The qr is found in the 34 orb credits, and is loaded into memory when you obtain the 34th orb and stays there. When the qr is loaded, the very first pixel is changed to white. If you start a new game, the qr will remain loaded as long as noita doesn't restart.

• The code itself sends you to "https://noitagame.com/for_the_seekers_of_truest_of_knowledge/" which redirects to a rickroll.


Some important questions to answer about the QR are: Is it used? Does it serve any other purpose or maybe even store secret data? Was the noise made to intentionally have the weird features it has? Can we tell for sure that the noise doesn't come from anywhere else, or that the noise's weird properties don't come from any known pseudo-random generation methods? Is the noise hiding a secret or is it just a red herring?

Lots to investigate here. Good luck!
  📎 QR_noise.png (415502 B)  https://cdn.discordapp.com/attachments/1473579690798223464/1473579691032969217/QR_noise.png?ex=6a529748&is=6a5145c8&hm=da1931272c1ef3843a273bbb1cc3b53a56161b5285f1ef59143a9961bda0e561&
  📎 qr.png (504865 B)  https://cdn.discordapp.com/attachments/1473579690798223464/1473579691523707085/qr.png?ex=6a529748&is=6a5145c8&hm=a9da5c0b18d5e9c5e796f849c7fb2ac1ac4945be6a661547fa99bbe2cac79903&
  (react: eyeglyph_up×3)

[2026-02-18 08:05] orionsayshi 🗡
word file containing rgb888 values for every pixel

its a big file (couple million words) so it might be laggy! its organized by color channel, should be "red value" "blue value" "green value" (next pixel)
each paragraph is one row of the image
  📎 noisedata.docx (698101 B)  https://cdn.discordapp.com/attachments/1473579690798223464/1473591324753133628/noisedata.docx?ex=6a52a21d&is=6a51509d&hm=2faa968f4074ee26932d5421a30bd3c8311e9d68aedf7db10d6be0aa6a6df0a6&

[2026-02-18 08:06] orionsayshi 🗡
doesnt include alpha channel which ive heard is important

[2026-02-18 09:19] Lymm
About the noise being different for black and white pixels, it's not really different, it's taken from the same source, but the original noise source is *signed* and additive, clamping to the maximum value within each channel. This means that any negative noise values are effectively hidden when looking at the black part of the image and positive noise values are hidden when looking at the white part of the image. So if you try to extract an image of "just the noise" it will still be biased to showing these positive/negative sides and have the remaining unknown parts typically assumed to be zero (even though they are not, they just appear to have zero effect due to the clamping). Because of this, the QR code can be found again in the residual data of the differences between positive and negative noise regions. This doesn't really mean an additional copy of the QR code was hidden in it, more that our attempt to extract only the noise was flawed in a way that ends up still showing the original QR code as an artifact.

[2026-02-18 09:22] Lymm
By comparing the similar rows you can get pieces of the opposite signed part of the noise, and this is what was used to reconstruct the noise tables, though I haven't gone through this full process myself yet. It does seem notable that the rows are only *similar* and not exactly the same, even though at first when sliding a channel across with a difference filter it looks like a section becomes entirely black. There are still very small differences and this residual noise was why there are two noise tables, of large and small values.

[2026-02-18 09:26] Lymm
I'm not sure how significant the alpha would be. If I recall correctly, the whole image was stored with the same kind of "minimal encryption" that the cauldron images were, namely that you just had to xor it with a constant per pixel/channel to get the final image data. I think all the alpha values were 255 after this xor operation.

Probably also worth noting though that the way we extract the differences here is also with xor: xor the image with the clean QR code to get the noise only image (which still has artifacts due to the sign issue mentioned above), and xor a channel of the image with itself at some vertical offset to find a set of rows which are similar to each other.

[2026-02-19 01:52] MrJakobLaich
do we have the noise table in csv format?

[2026-02-19 01:54] Lymm
There are some messages around here on how to reconstruct the QR code with the noise included from inferred tables here (tables included)
https://discord.com/channels/453998283174576133/817530812454010910/1132756423353323530

[2026-02-19 01:58] MrJakobLaich
that's the table for the perfect QR codes, I can't find the noise table

[2026-02-19 02:04] Lymm
No, these are the noise tables

[2026-02-20 07:50] Työskentely Juho ⌾
Indiana jones and the ... type title

[2026-02-21 06:20] orionsayshi 🗡
lol yeah

[2026-02-21 06:25] Orbwave 👁  (Reply)
heh, it's been a minute hasn't it... i remember this 🙃 kept it as my lock screen for uh... four years now
  📎 Screenshot_20260221-012453_Gesture_Lock_Screen.jpg (439663 B)  https://cdn.discordapp.com/attachments/1473579690798223464/1474653139566329896/Screenshot_20260221-012453_Gesture_Lock_Screen.jpg?ex=6a533342&is=6a51e1c2&hm=e015780c92f481b6677e2ef01d61d7957331f96dd484d417b2a8c16d41d385ee&
