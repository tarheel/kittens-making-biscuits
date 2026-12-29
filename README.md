# Kittens Making Biscuits

A word puzzle for young readers. Swipe or tap letters to spell the hidden words. When you finish a level, two kittens knead the floor.

The first version of the game is still playable: add `?original` to the address.

- 144 levels that get gradually harder, from 4 letters up to 8
- Six rooms to fill, with a new thing for the kittens every 3 levels
- Hints that cost fish and give a clue about what a word means
- No ads, purchases, accounts, tracking, or timer
- Works on phones, tablets, and computers

## Play

Open `index.html` in a browser, or host these files on any static site, such as GitHub Pages.

## Files

- `index.html`: the whole game (page, styles, script, art, puzzles, and clues)
- `original.html`: the first version, with 24 levels. `?original` opens it.
- `apple-touch-icon.png`: the Home Screen icon
- `WORD-LIST-COPYRIGHT.txt`: the notice for the word list

## Good to know

- Progress is saved in the player's browser. It does not move between devices.
- The lettering loads from Google Fonts. Without a connection, the game uses a built-in font.
- To change the puzzles, edit `LEVELS` in `index.html`. Each level has `letters`, `words` (words to find), and `bonus` (extra words that catch fish). Every word to find needs a clue in `CLUES`.
- To change the rooms, edit `ROOMS`. To change the price of a hint, edit `CLUE`.
- The new version keeps its own save. The first time it opens, it copies the fish, fur colors, and number of finished levels from the original.

## Credits

Made by Charlotte, built with Claude. Bonus words come from [SCOWL](http://wordlist.aspell.net/) by Kevin Atkinson and were filtered for children.
