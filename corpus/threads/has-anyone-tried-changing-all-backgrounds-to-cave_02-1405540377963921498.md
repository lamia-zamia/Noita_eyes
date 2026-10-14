# Has anyone tried changing all backgrounds to cave_02?

- category: silmä-secrets-storehouse
- channel id: 1405540377963921498
- messages: 4

---

[2025-08-14 14:15] Wanano 🤠
First of all, I'm sorry if this is not the place for questions, please remove this if this is out of place.

Has anyone tries that? Make the game use background_cave_02 on every background, would that make the eyes spawn, as soon as you travel to a parallel world? This would work only through a custom mod of course, together with "disable mod restrictions" mod.

[2025-08-14 14:22] sdlwdr  (Reply)
That would allow them to spawn anywhere in the world, but wouldn’t force them to spawn immediately upon reaching a PW.  Their locations would still be randomized based on the seed, just with more possible placements

[2025-08-14 14:24] Wanano 🤠  (Reply)
Thanks for the clear and quick answer! So coordinates are fixed, no matter where bg is

[2025-08-14 14:25] sdlwdr
For each message it randomly generates a set of coordinates, checks if the biome at those coords has the correct background, and retries if not (up to some max number of attempts per message)
  (react: txt_nice×1)
