# Kittens Making Biscuits

A word puzzle for young readers. Swipe or tap letters to spell the hidden words. When you finish a level, two kittens knead the floor.

The first version of the game is still playable: add `?original` to the address.

- 144 levels that get gradually harder, from 4 letters up to 8
- 432 puzzles. Each level draws one at random, and playing a level again gives new letters.
- Six rooms to fill, with a new thing for the kittens every 3 levels
- Tap anything in a room to see and hear what it does. Tap a kitten to change its fur.
- Soft sounds, with a mute button at the top
- Hints that cost fish and give a clue about what a word means
- No ads, purchases, accounts, tracking, or timer
- Works on phones, tablets, and computers

## Play

Host these files on any static site, such as GitHub Pages. You can also open `index.html` straight from a folder, but most browsers won't play the sounds that way.

## Files

- `index.html`: the whole game (page, styles, script, art, puzzles, and clues)
- `original.html`: the first version, with 24 levels. `?original` opens it.
- `snd/`: the sound clips. `SOUNDS.md` lists where each came from.
- `tools/`: the scripts that cut the clips. The game doesn't need them.
- `apple-touch-icon.png`: the Home Screen icon
- `WORD-LIST-COPYRIGHT.txt`: the notice for the word list

## Good to know

- Progress is saved in the player's browser. It does not move between devices.
- The lettering loads from Google Fonts. Without a connection, the game uses a built-in font.
- To change the puzzles, edit `SETS` in `index.html`. Each puzzle is a list of words to find, ending with the word that gives the letters. Keep them in order of difficulty, with 72 for each room. Every word needs a clue in `CLUES`. Bonus words come from `EXTRA`. Check that new letters can't spell a rude word.
- To change the rooms, edit `ROOMS`. To change what a thing does when tapped, edit `ACTS`. To change the price of a hint, edit `CLUE`.
- The new version keeps its own save. The first time it opens, it copies the fish, fur colors, and number of finished levels from the original.

## Credits

Made by Charlotte, built with Claude. Bonus words come from [SCOWL](http://wordlist.aspell.net/) by Kevin Atkinson and were filtered for children. Sounds are recordings that people shared on [freesound.org](https://freesound.org) under CC0; see `SOUNDS.md`.
