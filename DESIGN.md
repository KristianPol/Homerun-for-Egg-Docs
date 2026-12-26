---
name: Homerun for Egg interface
colors:
  ink: "#000000"
  text: "#FFFFFF"
  glass-top: "#969EB0"
  glass-bottom: "#3A4052"
  window-top: "#384AB2"
  window-bottom: "#222468"
  slot: "#141826"
  green: "#3CC83C"
  blue: "#3282F5"
  orange: "#F58C28"
  red: "#E13232"
  gold: "#FFC828"
  gray: "#6E707A"
  poor: "#8C161E"
typography:
  all: "Fredoka One"
rounded:
  window: 24px
  tile: 24px
  card: 16-18px
  button: 10-20px
---

# Design

Bright candy. Everything pressable is a glossy sweet in a full, saturated colour; the HUD's left tiles are dark glass and numbers are bare text. The Shop and the Daily Rewards set the level: nothing in a window is grayish unless it can't be used.

## Type

One font, **Fredoka One**, for everything. White, with a round black outline of about a ninth of its size. Numbers of the player are bare text without a panel: power red, cash green. In timers the name is coloured and the time white.

## Surfaces

- **Candy** (buttons, prices, headers): **one flat, full colour, never a gradient** (`Ui.vivid`; the popup of a rare find is the only exception), a thin darker lip along the bottom, a white line inside the edge, a 4 px black outline, round corners. `Ui.plate`, `Ui.block`, `Ui.header`. A wide button or a header may have one slanted glance of light, no more, and only where no button lies on it, such as behind a window's name: never on the X, on cards or on small buttons (`glance` in `Juice.gloss`).
- **Cards** of animals and rewards: the vivid colour of their rarity with rays of light behind the picture (`Ui.rays`). Common is gray as a rarity, so its cards are teal (`Ui.card`). What isn't found yet is the same colour, darker.
- **Rarities** (`Config.Rarities`), strong and all different, never pale: Common silver, Uncommon green, Rare blue, Epic purple, Legendary orange, Mythical red, Divine gold, Celestial cyan, Secret indigo, Transcendent pink. Cards, eggs, names, sparks and trails take them from there; only the popup of a rare find has its own shades (`LOOKS` in `Controllers.RareFind`).
- **Glass** (the left tiles, the slots at the bottom, the guide's box for new players): dark, see-through, same outline.
- **Windows are all the same:** a candy header 76 px high with its picture, a hard shadow under its name in size 38 (`Ui.title`, `Ui.top`) and one glance behind the name, on a deep blue body (`Ui.body`), radius 24, a 4 px black outline. The red X is 54 x 54 px, 12 px from the right (`Ui.closer`). Buttons take their colours from `Ui.colors`, and tabs in a header are green when open and calm blue when not (`Ui.tab`). Only the header's colour is a window's own. The windows of MainHUD and RolesPanel aren't built with `Ui` but look the same. The pass keeps its Christmas colours.
- **How large a window is** comes from `Shared.Logic.WindowFit` alone, never from a number in the window: it fills 86% of the height (94% on screens lower than 450 px) and at most 96% of the width. `Ui.screen(name, order, tall, wide)` does it for windows built with `Ui`, `Shared.WindowSize` for those of MainHUD. The four gift windows are all 740 x 564, so nothing jumps when players go from one to the next.
- **Behind every window** the world is blurred and half dark (`Controllers.Menus`, screens listed in `CALM`), always the same. A window grows in as it opens, not with reduced motion.
- **The Shop has tabs** (`Controllers.ShopTabs`): SPINS, PASSES, STABLES, MONEY and CODES scroll to their part, and the part in view is green. They have no yellow outline, because the header is gold.
- **The Inventory shows its free places** as dark tiles (24 at most), and what an animal gives as three bars: CASH, TRAINING, DISTANCE.
- Rays that turn on a card lie in a CanvasGroup with the corner of the card: a clipping frame cuts square.
- No studs, no square corners, no emoji as icons.

## Colours of buttons

Green: take it or buy it, and it works now. Blue: use or go. Orange: other actions. Red: close or danger. Dark red: can't be paid for yet (`Ui.poor`). Gray: not possible now, already in use or already claimed. Yellow outline: chosen.

## The season's window

`Controllers.PassTheme` has the look of the pass: red header with snow, candy stripes and lights, a berry body, blue tiles for the free lane and gold ones for the paid lane, and ornaments that stick out around the window. As it opens a snowstorm blows over the whole screen, large crystals in front and small ones behind. The window drops out of it with sleigh bells, with snow lying on it as on a roof, and lands in a puff of powder. The snow gives a little, stops, and then slides off in one sheet, trailing powder. The ornaments pop up and sway, and the tiles jump in one after the other. With reduced motion everything is simply there. A new season swaps this module.

## The popup of a rare find

`Controllers.RareFind`. It is shown to the whole server, so it is loud but small: one card of 680 x 160 at the top, nothing of it pressable.

- **Card:** a gradient from a light to a deep tone of the rarity's own colour, with dark and light flecks like the grain of a ruby, a 5 px black outline and a darker line inside. The five colours of each rarity are in `LOOKS`. Common is silver here.
- **Corner:** an explosion of three layers, deep outside and almost white inside, and before it the animal in 3D. It stands on the rim of the shell, never sunk into it, and has a fat black outline (`outlined`: black copies of the model behind it).
- **Shell:** pixels, to go with the cube models.
- **Sign:** HOMERUN! on a tilted bat with a black grip.
- **Text:** three centred lines: who and which rarity, the animal, the odds. They shrink to fit and are never cut off.
- Not like Christmas, although the rest of the game is: no stitches, twinkling stars or golden rays.

**No open holes in outlined text:** Roblox leaves the small holes in 8, 6, 9, a, e and the like open when an outline is thicker than they are. `Controllers.Outlines` closes them by itself, for every text in Fredoka One with a dark outline: it lays a copy with an outline of 1/17 of the text's size on top (`OutlineFill`). Nothing has to be done for a new text.

**Nothing runs through a number:** marks of a progress bar stand under it, not in it, as in the Index.

## Icons

Thick black outline, flat colours without gradients, a small white glint, upright, 512x512 (`icons/`). A picture shows what one gets: the wheel for spins, more and more cash for cash. Power is a bat with a ball (`power_bat`). The four menu buttons on the left are one set: solid things with a light, a middle and a dark side, each seen from one clear side (the backpack straight from the front, the Index lying with its far end lifted, cover up), white glints on the edges, and one fat navy outline around the whole shape, none inside (`menu_backpack` and `menu_book` were drawn to match Gifts and Shop). Numbers in a picture have a fat black outline of their own, like the 2x of `x2_luck_round`. The backpack, the gear, the bat, GO HIT and the Christmas ones are drawn as SVG in `tools/ui_icons`; `render.sh` there makes the PNGs. Those of the rare find popup are there too (`find_*`); its shell and flecks are drawn by `draw_pixels.py`. They are white and grey, and the game lays the colour over them. On tiles they are bigger than fits and stick out over the top.

## How a button feels (`Shared.Juice`)

- **Hover:** it grows 7% with a little overshoot, the icon grows and leans, the light line gets thick and white, light sweeps across, a soft tick.
- **Press:** it squashes to 88%. Presses close together climb in pitch.
- **Release:** it springs back like jelly.
- **Done:** a ring and sparks in the button's colour, and a buzz on phones and gamepads.
- **Ready** (attribute `Tempt`): it hops every 2.4 seconds. Only for things that can be taken or afforded now, the swing and 2x buttons, and the offer banner. If everything hops, nothing does.
- Buttons placed by a layout don't change size; the picture on them does. Gray buttons barely give, and don't spark.

## Layout

- **Left, one column:** Gifts (rainbow edge, a clock or READY! over it), Shop, Inventory, Index, at 84% of their size. On a phone a 2x2 square at the top.
- **Bottom left:** power, cash.
- **Bottom centre:** the bat in hand with its dice drawn above it, the companion with its distance.
- **Top centre:** inside Roblox's own top bar, so nothing lies on the view: the area's name while somebody bats, and what players hunt or limit themselves, as one bar with a picture, a few words and an X. New players have the guide's box under it instead: dark, see-through glass, a large picture, four words at most in size 42 with the one that counts in yellow, and a green bar. On a narrow screen such as a tablet the box moves left, off the offer. After the guide there is nothing (no next goal).
- **Right, from the top:** one offer, the season pass, invite and settings, and under them BASE while the player is away from their stable.
- **When a window opens or somebody bats**, everything leaves over its own side of the screen and comes back in after it (`Ui.slide`); with reduced motion it is simply gone. Power and cash stay, unless the window would lie on their numbers, as on a tablet.
- **Bottom right:** event, server goal, friend bonus and boosts as text. On a phone they stand on the left of the jump button, never in the middle of the screen.
