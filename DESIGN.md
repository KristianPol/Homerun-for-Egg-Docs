---
name: Homerun for Egg interface
colors:
  ink: "#000000"
  text: "#FFFFFF"
  glass-top: "#969EB0"
  glass-bottom: "#3A4052"
  window-top: "#3A3F5C"
  window-bottom: "#1E2032"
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

Candy over dark glass. Everything pressable is a glossy sweet; everything else is quiet dark glass or bare text.

## Type

One font, **Fredoka One**, for everything. White, with a round black outline of about a ninth of its size. Numbers of the player are bare text without a panel: power red, cash green. In timers the name is coloured and the time white.

## Surfaces

- **Candy** (buttons, prices, headers): a gradient from a slightly lighter shade to the colour, a shine over the top half, a darker lip along the bottom, a light line inside the edge, a 4 px black outline, round corners. `Ui.plate`, `Ui.block`, `Ui.header`.
- **Glass** (the left tiles, the slots at the bottom, the goal): dark, see-through, same outline.
- **Windows:** a candy header on a dark body (`Ui.body`). A window's header colour is its own.
- No studs, no square corners, no emoji as icons.

## Colours of buttons

Green: take it or buy it, and it works now. Blue: use or go. Orange: other actions. Red: close or danger. Dark red: can't be paid for yet (`Ui.poor`). Gray: not possible now, already in use or already claimed. Yellow outline: chosen.

## Icons

Thick black outline, two-tone gradient, a small white glint, 512x512 (`icons/`). On tiles they are bigger than fits and stick out over the top.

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
- **Top centre:** the area's name inside Roblox's own top bar, under it the goal as one slim pill with a red X inside its right end. It pops once when it can be had and never hops.
- **Right, from the top:** one offer, the season pass, invite and settings.
- **Bottom right:** event, server goal and boosts as text. On a phone they are under the goal.
