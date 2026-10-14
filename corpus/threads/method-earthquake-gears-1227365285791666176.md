# Method: Earthquake Gears

- category: silmä-secrets-storehouse
- channel id: 1227365285791666176
- messages: 4

---

[2025-11-17 02:35] Lymm
Sampled measurements of isomorph imperfection scores, measured in a way where each difference in isomorph backbones adds 1 to the score, with the number of differences averaged over all pairs of initial states. This metric was measured for random words/phrases of different lengths. I also showed the best fit line for each number of repeats in the gap patterns formed.

As a bit of an explanation of the chart, it looks like having more repeats and longer words increases the chance of isomorph backbone differences for repeated plaintext words, which is what I would expect for any imperfectly isomorphic method.

Another thing I think is notable here is that with multiple repeats in the gap pattern, it seems very unlikely to end up with perfect isomorphs at longer lengths. We see e.g. a pair of perfect isomorphs of length 24 and 26 in the eyes, which makes this method seem pretty unlikely. But these measurements are still averages, there are certainly some particular situations possible where the isomorphs are still perfect. It just seems like it would have to be kind of fine-tuned to keep the isomorphs intact if this was the method used. 

For this reason I personally think it's more likely to be a perfectly isomorphic method, as fun as this method is.
  📎 gear-cipher-imperfection-2.png (158917 B)  https://cdn.discordapp.com/attachments/1227365285791666176/1439806105046880256/gear-cipher-imperfection-2.png?ex=6a52fd6d&is=6a51abed&hm=b8ba62a7f7bbc16c48237edf296290468f132aa540c64e0206e4a378198b31a5&

[2025-11-19 20:48] orionsayshi 🗡
Would you be able to gather up everything relating to this method and pass it along? Specifically if you have generation code with adjustable parameters that'd be awesome.

[2025-11-19 21:12] Lymm
I can add some code to generate it, but I've lost the plaintext and settings for the example outputs here so you'll have to solve it if you want those

[2025-11-19 21:47] Lymm
Message limits are dumb, this isn't even that long. Anyway here you go
  📎 earthquake_gears.py (2525 B)  https://cdn.discordapp.com/attachments/1227365285791666176/1440820921865605272/earthquake_gears.py?ex=6a52ba0c&is=6a51688c&hm=f64cecceba5117f4c8e6d17ebff177eeeade1cce8396d3e0d37c5d36beb4751d&
