# Homerun for Egg: Game Design

A Roblox simulator. Hit a baseball down a themed valley; where it stops, it turns into an egg that hatches an animal. Animals live in your stable, earn cash and make you train faster, so you hit farther and find rarer eggs.

Snapshot of 2026-12-22. The code lives only in the Roblox place, not in this repo. If this document and the place disagree, the place is right: fix the document.

**Contents**

1. [Core loop](#1-core-loop)
2. [Hitting](#2-hitting)
3. [Valley, eggs and animals](#3-valley-eggs-and-animals)
4. [Stable and training](#4-stable-and-training)
5. [Bats and economy](#5-bats-and-economy)
6. [Rewards and shop window](#6-rewards-and-shop-window)
7. [Look, sound and map](#7-look-sound-and-map)
8. [Admins and name tags](#8-admins-and-name-tags)
9. [IDs that must be added](#9-ids-that-must-be-added)
10. [How the code is organised](#10-how-the-code-is-organised)
11. [Rules for working on the game](#11-rules-for-working-on-the-game)
12. [Decisions already made](#12-decisions-already-made)
13. [Open points](#13-open-points)
14. [Keeping players](#14-keeping-players)

## 1. Core loop

1. Walk into the batting area. A short cinematic plays, then the power bar appears.
2. Stop the arrow as close to the middle as possible.
3. The ball flies half a second, your companion hits it on in slow motion, it flies another half second and the luck dice roll. Then it shoots off. Its distance decides the egg's theme and the cash.
4. The egg hatches where the ball stopped. The animal goes to your stable and you get cash for the hit.
5. Train at the pitching machine, buy a bat with more dice, make room for more animals, and hit again.

There are no rebirths, no trading and no equipping of animals: every animal in the stable counts. One of them is also your companion.

**What brings players back and keeps them** is in [section 14](#14-keeping-players).

## 2. Hitting

**One plate for everybody.** Players pass through each other, and players inside the batting area can't see each other. Moving leaves the batting area at any stage; a ball already hit still lands and pays out. Asking to bat again before then puts the player next up, and the at-bat starts as soon as that ball has paid out. A full stable refuses the at-bat.

**Walking.** Players walk at 24 studs a second, 1.5 times the Roblox default (`StarterPlayer.CharacterWalkSpeed`).

**Stepping up.** The first at-bat has a 4.9-second wind-up: camera cuts between black bars while the batter walks in and does a flourish. Hitting again without leaving takes 2.3 seconds. A player who stands at the plate for 60 seconds without swinging loses the turn.

**Shift lock and first person** never turn the batter. While a player is held at the plate or in training, and while the camera is in a shot or gliding back from one, their body does not follow the camera (`steady` in `Controllers.Batter`). Walking about, shift lock works as usual.

**Power bar.** The arrow travels up and down at 0.9 bar lengths per second. The best spot is the middle. If nobody stops it for two turns (up and back down twice, about 4.4 seconds), the bat swings by itself with the arrow at the bottom, in the red: a Weak hit.

| Zone | Distance from the middle | Luck |
|---|---|---|
| Perfect | up to the bat's sweet spot (0.055 to 0.073 of the bar) | x1.5 |
| Great | up to 3 sweet spots | x1.2 |
| Good | up to 6 sweet spots | x1 |
| Weak | anything else | x1 |

Players see distances in **meters**, and one stud is shown as one meter, so no number changes. This document and the scripts go on calling them studs.

**Distance**, clamped to 5 to 100,000 studs:

```
miss     = distance from the middle / 0.5        (0 to 1)
strength = 0.15 + 0.85 * (1 - miss)^1.6
distance = reach(power) * strength * carry * companion
carry    = random, 0.9 to 1.1
```

Boosts are always shown to players as xN, never as a percentage (`NumberFormat.times`).

Players start with 10 power, which reaches 126.5 studs. `reach` is a table of power and studs, `Config.Reach`: 10,000 power gives 600 studs, 400,000 gives 1,600, 6 million 2,850, 180 million 3,200 and 2.5 billion 37,500. A good companion makes that about three times as far, so 180 million power is about the start of the Moon.

**Pace.** `Config.Reach` sets how long each area takes. The areas all stay 1,000 studs long; only the power needed for the next one grows, so each takes about 28% longer to reach than the one before. For a player who trains two minutes for every minute of hitting:

| Area reached | Minutes since the last one | Total |
|---|---|---|
| Forest | 10 | 0:10 |
| Jungle | 13 | 0:23 |
| Savanna | 16 | 0:39 |
| Desert | 21 | 1:01 |
| Ocean | 27 | 1:28 |
| Candy Land | 35 | 2:03 |
| Volcano | 45 | 2:48 |
| North Pole | 58 | 3:46 |
| The Moon | 74 | 5:00 |

On the Moon it is quick again: 10 minutes for the next 10,000 studs, then 28% longer for each 10,000 after that, and its far end after another 5 hours. New areas on the Moon should keep these times. The 28% follows from two choices: 10 minutes to the Forest and 5 hours to the Moon. Prices of bats, machine and stable were set for the same times.

The times are from a simulation with the game's own modules: average timing, half of the 2x circles clicked, visits of half an hour to one long sitting with a night between them, no Robux. In it the Moon came after 4 to 6 hours for different ways of playing (as much hitting as training, three times as much training, 2x Money, everything in one sitting). Real players need checking.

On 2026-12-23 the dice, the prices of the first bats, the first egg and the animals' training changed. A rougher simulation compared the game before and after (minutes, one long sitting): the dice, prices and first egg together keep the pace (the Moon after 282 instead of 274, the Celestial Bat after 292 instead of 286). Later that day the rarities were rebalanced (section 3), which leaves the Moon at 272 and the Celestial Bat at 273. The table above is from before that.

**The impact frame.** The player's own hit is held for 0.5 seconds with the Wooden bat and 0.05 longer with each better one, up to 1.2 seconds from Inferno to Galaxy. Celestial has the longest, 1.3 seconds, and it is never more (`impact` in `Config.Bats`): the camera cuts to the batter (from further back the better the bat, as its effects are bigger), who follows through in slow motion (`creep` in `BatPose`) while the bat's own burst flies. The ball pops a little off the bat, already the way it is going to fly, and hangs there, the screen shakes slightly, and then the ball goes. The burst is bigger the better the hit. In training, every hit of the player's own gets a lighter one of 0.18 seconds: the camera leans in slightly. It is always over before the next ball is hit, also at double speed. Players with reduced motion get no close-up, shake or flash, and no hold in training.

**Flash frame.** A hit of 85% strength or better shows one frame of black ink with speed lines (`Controllers.ImpactFrames`). The camera keeps one angle. Only the hitter sees it, and never with reduced motion. The companion's hit has a small one of its own: a shorter flash with lines in the colour of its rarity, while the ball stays on its bat for 0.25 seconds (`blow` in `Journey`).

**Events in the air.** After the bat, things happen to the ball one after the other, from a list: `Journey.events` in `Logic.Journey`. Before each one it flies for half a second, then it hangs in slow motion until the event is over. After the last one it shoots off to where it lands.

| Event | Takes | Happens |
|---|---|---|
| `companion` | 0.7 s, the hit after 0.45 | with any animal |
| `dice` | 1.9 s, and 0.22 more per die after the first, up to 3.8; 0.8 more when some are equal | with any dice |

An event that doesn't apply is skipped, so without a companion the dice roll after the first half second. The path is a formula, so everybody sees the same ball and companion; the dice, glow, slow-motion colours and luck are only for the hitter.

**Companion.** The player picks one of their animals in the Inventory. The first one they get is used right away, and once a companion is sold the strongest takes its place. Otherwise it never changes by itself: hatching a stronger one asks SWITCH or KEEP, with the two side by side (`Controllers.CompanionAsk`), once for each animal. EQUIP BEST in the Inventory does it at any time. It is already winding up with a copy of the player's bat as the ball arrives, and multiplies the distance, up to the end of the Moon. The ball then covers twice as much of its way in the half second to the dice (`BOOST` in `Journey`), with two shockwaves, sparks, a flare of its fire and a shake. The burst of its hit, the sparks and the shockwaves are twice as large as an ordinary hit's in the air (`COMPANION` in `Controllers.Effects`, the rings in `BallCharge`). Without animals there is no second hit, only the dice. The numbers are in `Config.Companions`, the rules in `Logic.Companion`, the show in `Controllers.CompanionHit`.

The distance follows from the animal's training and from nothing else, so the animal that trains better always hits farther too:

```
distance = 1.9 * training ^ 0.182        training: what it adds, 0.1 to 1,200
```

| Rarity | Plain | Huge | | Rarity | Plain | Huge |
|---|---|---|---|---|---|---|
| Common | x1.25 | x1.36 | | Mythical | x2.3 | x2.5 |
| Uncommon | x1.4 | x1.5 | | Divine | x2.6 | x2.9 |
| Rare | x1.6 | x1.75 | | Celestial | x3 | x3.25 |
| Epic | x1.8 | x2 | | Secret | x3.7 | x4.05 |
| Legendary | x2 | x2.2 | | Transcendent | x4.5 | x4.95 |

A Giant Rainbow Transcendent has the most, x6.9.

**Luck dice.** The bat's dice are thrown on screen and slam down one by one. Every face multiplies the luck shown above them: a 2 doubles it, a 6 makes it six times as much. Dice are white cubes. **Gold dice never show a 1** and roll high numbers a little more often (2 to 6: 18, 19, 20, 21 and 22%, `GOLD` in `Logic.Dice`). They always come last and throw gold sparks. The die that lands shows only its front, square on. Spinning dice are 3D pictures, which look coarse; at rest, in the BAT tab and as little pictures they are drawn with plain interface shapes in the same colours and size (`makeFront` in `DiceRoll`), so they are sharp. A 6 lights up. The server rolls them with the swing; the client only shows the result.

```
dice luck = all faces multiplied together x how many dice are equal
```

**Equal dice.** The largest group of equal dice multiplies the luck once more, by how many they are: 4 4 4 1 1 is 64 x 3. All different is x1, and of two groups as large the higher number lights up. After the last die has landed they light up with colours flowing over them, the others go dark, "3 EQUAL! x3" appears, and then the total lands. The more are equal, the hotter, faster and brighter: blue for 2, green for 3, purple for 4, fire for 5, every colour from 6 on (`EQUALS` in `DiceRoll`). With reduced motion the colours stand still.

Ten sixes, with the Celestial Bat, give x604,661,760. The numbers are meant to be huge. Which dice each bat rolls is in section 5.

**Lucky Swing** (Robux, one use). The next hit has no dice: its luck is twice the best roll of the bat in hand (`Dice.lucky`), from x12 with the Wooden Bat to x1,209,323,520 with the Celestial Bat, so it grows with the player. It is used up by the next swing, kept in the save until then (`luckySwings`), and shown among the timers. Timing, the 2x Luck pass, boosts and events multiply it as usual. In place of the dice the luck shoots up in front of turning rays (`playLucky` in `DiceRoll`, `Journey.lucky` seconds).

**The trail** (`Controllers.BallCharge`) grows along the way: two ribbons spiral behind the batter's hit, more in the colour of the animal's rarity after the companion's, and with every die it gets more ribbons, more speed and more light. From x1,000 dice luck it is a rainbow.

**The ball.**

- Under 500 studs: it bounces twice, rolls and stops.
- It leaves the bat upward but fairly flat (`peak` and `leaves` in `BallPath`): about 43 degrees for a 30-stud hit, 25 at 500 studs and 20 at 2,000.
- 500 studs or more: it burns, slams into the ground, leaves a crater and stays there without bouncing or rolling. Fire grows with speed and is fullest near 2,000 studs. Craters never overlap: a new one fills in any older one it would touch.
- The colour of the fire comes from the player's own power, not the distance. Below 1,000 power nothing burns.

| Power from | Fire |
|---|---|
| 1K | red |
| 10K | green |
| 100K | blue |
| 1M | purple, and it leaves rings of fire in the air |
| 10M | pink, with rings |
| 30M | rainbow, with rings |

**The flight camera** (`Controllers.FlightCamera`) is always right behind the ball and a little above its path, so the fire and the trail stay under it. There is no circling and only one cut: for the last 0.85 seconds or more (a fifth of a long flight, 1.3 seconds on the Moon) it waits low on the ground where the ball comes down, looking back up at it, with a kick as it hits. The faster the ball, the farther back it is (17 to 32 studs). The lens opens with every stud until 80% of the way (`OPENS_TO`), from about 70 to 114 degrees, so the ball seems to go faster and faster. A ball to the Moon shares that opening out by flying time, not by studs, at least half of it for the Moon (`ON_MOON`): it leaves the Earth at 88 to 97 degrees, comes in over the Moon with the same, and opens evenly to about 116 until the cut to the ground. After the companion's hit it is thrown 18 degrees wider for a moment while the ball gets 7 studs farther away. The picture shakes very slightly, and streaks of air rush past (`Controllers.SpeedLines`). Where the ball hangs in the air (`Logic.Journey`) it comes in close, and moves aside just enough to show the companion. The trail of the player's own ball ends before the camera. With reduced motion it stays behind the ball to the end, with the lens at 70 degrees and no shaking or streaks.

**How fast it flies.** The farther a hit, the faster the ball: about 380 studs a second on average for 2,000 studs and 1,250 for 10,000. A ball for the Moon needs 6 seconds for the valley if it only just gets there, and 1.6 if it goes all the way to 100,000 (`SLOW` and `FAST` in `Logic.BallPath`).

**On screen.** While the ball flies, the distance and the section it is over count along, with the luck of the hit under the distance: the timing at first, and the dice as well once they are down. Beating your own record shows NEW BEST!

**Luck of a hit** = zone luck x dice luck, times boosts, events and admin luck. A bat's luck is in its dice, and distance doesn't add any.

**Cash of a hit** = distance / 10 x income of the egg's rarity x what its section pays x money multiplier, at least 1. Past 10,000 studs only every 45th stud counts.

## 3. Valley, eggs and animals

The world is a globe that looks flat. The valley goes once around the Earth in 10,000 studs: nine sections of 1,000 studs each, then the Christmas Village comes round again.

Farm, Forest, Jungle, Savanna, Desert, Ocean, Candy Land, Volcano, North Pole, (Christmas Village), The Moon.

The village stretch (9,000 to 10,000) has the North Pole's eggs. A ball that goes farther flies to the Moon, which is the tenth section: 10,000 to 100,000 studs.

**Sections get harder and pay more.** In every next section all rarities above Common are 2 times as unlikely, and animals earn 4 times as much (`HARDER` and `PAYS` in `Config.Zones`). One more die is worth about 4 times the luck on average, equal dice included, and a die turned gold another 1.2 times, and several bats come along within one area, so luck grows there too, not only the distance. An Uncommon is 1 in 20 on the Farm and 1 in 10,240 on the Moon; Common always starts at 1 in 3. Training boosts don't depend on the section. Animals remember the section of their egg (`from`); those hatched before this count as from the farthest section they live in.

What an average player hatches in each section, in the simulation of section 2:

| Section | Common | Uncommon | Rare | Epic | Legendary | Mythical or better |
|---|---|---|---|---|---|---|
| Farm | 28% | 50% | 19% | 3% | 0.3% | under 0.1% |
| Jungle | 14% | 35% | 34% | 12% | 4% | 1% |
| Ocean | 4% | 14% | 32% | 29% | 15% | 6% |
| The Moon | 3% | 11% | 30% | 35% | 17% | 5% |

**The trip to the Moon** (`Journey.space`, `Controllers.SpaceTrip`). The ball flies over the whole valley and the village, then climbs while the whole sky darkens evenly to black and the stars come out. (First, still by day, the haze closes until the ground looks just like the sky. Then `Scenery.hide` puts the whole valley away, which can't be seen, and only then it gets dark. The ground has to be gone: haze in front of things takes its colour from a picture of the sky that is a moment old, so it would show as a blue box in front of the black. The haze starts to close 0.25 s before the climb, so the fade has nearly all of it. The haze going black is what darkens the sky, evenly; Roblox's own nightfall comes all at once around 18:30 and only takes the last blue at the top. At last `SpaceTrip` exchanges the sky for a black one with stars. All of this is only on the screen of the player whose ball it is; for everyone else it stays day.) The whole screen then goes dark for a moment, as it does before the Moon, which hides the cut to space. It opens as the camera pulls back to show the whole Earth. The ball swings round it and off in one bend that never turns the other way, past the camera, which turns after it; only then is the Moon there, with the ball on its way to it. The picture goes dark and gets light again over the Moon. The ball keeps its own fire and trail all the way, smaller next to the Earth and without lighting it up. It comes in 130 studs above the Moon, no higher than a ball flies, so that hills hide the edges, as fast as it left the Earth (about 890 to 1,390 studs a second) and with the lens as wide as it was then, and glides for 1.8 seconds, in which it can't fall. Only a ball that lands very near slows down in the glide. After that it falls as far as it was hit, in 1.9 to 6 seconds, and the counter, which stayed at 10,000 until then, runs on. From the last event in the air to the landing it takes about 15 to 16 seconds.

**The Moon** is one area for now, with an egg of every rarity standing along it as a placeholder. Its eggs hatch the space animals. It is a short scene of its own past the end of the valley, 18,000 studs long, where one stud counts for 5 (`Logic.Globe`). The Earth and the Moon are built from plain parts by `Controllers.SpaceMap`, on the player's own screen, the first time they are needed, and are only in the world while they can be seen.

The section where the ball stops decides the egg's theme. Luck decides its rarity. Every section has an egg of every rarity, with three looks (up to Rare, up to Mythical, above).

| Rarity | Chance on the Farm at luck 1 | Income per second on the Farm | Training | Animals |
|---|---|---|---|---|
| Common | the rest | 1 | x1.1 | 33 |
| Uncommon | 1 in 20 | 5 | x1.2 | 33 |
| Rare | 1 in 120 | 25 | x1.4 | 33 |
| Epic | 1 in 1,000 | 120 | x1.8 | 33 |
| Legendary | 1 in 8,000 | 600 | x2.5 | 24 |
| Mythical | 1 in 60,000 | 3,000 | x4 | 30 |
| Divine | 1 in 500,000 | 15,000 | x7 | 9 |
| Celestial | 1 in 5,000,000 | 90,000 | x13 | 9 |
| Secret | 1 in 25,000,000 | 1,000,000 | x41 | 9 |
| Transcendent | 1 in 250,000,000 | 10,000,000 | x121 | 9 |

**The next rarity always beats this one:** a plain animal earns and trains more than even a Huge one of the rarity below, whichever animal of the egg it is (`Animals_Test` checks it). Until 2026-12-23 a quarter of all Celestials, with their size or material, came close to a Secret, and they were ten times as common. Now it is 2%, and a Secret is only five times as rare as a Celestial.

Luck multiplies every chance except Common's. The rarest tiers are filled first, so high luck squeezes out the common end, which harder sections make up for.

**What hatches.** 228 animals, each at home in one or more sections. Up to Mythical no two sections share an animal: the Candy section hatches walking sweets, Space hatches planets, robots and aliens. From Divine up a few sections share a set. Where a section has none of that rarity, any animal of the rarity can come out. Each egg holds three classes of its own rarity:

| Class chance | Income |
|---|---|
| 60% | x1 |
| 30% | x1.25 |
| 10% | x1.5 |

Every animal also rolls a size and a mutation. All multipliers stack. All animals of a rarity train the same; only size and material add to it. How far one hits the ball as a companion follows from its training (section 2). In the stable what each one adds is summed up: two animals of x1.4 make x1.8.

| Size | Chance | Scale | Income | Training |
|---|---|---|---|---|
| Normal | 80% | 1 | x1 | x1 |
| Big | 14% | 1.4 | x2 | x1.25 |
| Huge | 5% | 2 | x3 | x1.6 |
| Giant | 1% | 3 | x10 | x2.5 |

| Mutation | Chance | Income | Training |
|---|---|---|---|
| None | 89% | x1 | x1 |
| Silver | 8% | x2 | x1.25 |
| Gold | 2% | x5 | x1.6 |
| Diamond | 0.9% | x15 | x2.5 |
| Rainbow | 0.1% | x50 | x4 |

**The hatch.** There is no side panel: everything happens at the egg. It starts small and Common, "1 in 3", swells and pops into a larger, rarer egg, one rarity at a time, until it reaches the real one. If the animal inside is Big, Huge or Giant, the egg then keeps growing once for each of those sizes, and the number keeps growing with it: the odds of the rarity times those of the size. Last come the materials: an egg with a Silver, Gold, Diamond or Rainbow animal turns into each of them up to its own (Gold goes through Silver), with sparks and a glitter of notes, and the odds take that in too. A Rainbow egg has colours running over it. The final number, over the animal, is that of its rarity in that section (at luck 1), so a plain Common says "1 in 3" to the end. Only a special size or a mutation makes it longer; which animal of the egg it is doesn't (`Hatch.oneIn`, rounded to four digits). The banner for rare finds shows the same number. Bigger is better, so never show the odds of one part alone. What is inside was already rolled when the ball was hit. The notification for the whole server names the rarity with the animal and shows the same number as the animal itself. That number is never put next to the rarity's name, because with a special size or a mutation it is longer than the rarity's own odds.

- From the ball stopping to the end it takes about 3.4 seconds for a Common and 9 for a Transcendent, plus 0.75 for every size above Normal and 0.8 for every material (`Logic.HatchShow`).
- The player's own hatch has a camera of its own (`Controllers.RevealCamera`). It glides for the first rarities, cuts to a new angle at every jump from Legendary on, creeps in while the egg strains, and sweeps around the animal at the end. It never gives away what is still to come.
- Effects unlock with rarity: a darkened screen between black bars from Epic, light out of the egg and confetti from Legendary, a pillar of light from Divine and rainbow colours for Transcendent.
- Mythical and rarer finds are announced to the whole server.
- **The very first egg** of a player is at least Uncommon and its animal at least Big; anything better stays as rolled (`Logic.FirstEgg` on the server). It goes by the number of eggs ever collected, so selling doesn't bring it back, but starting over (section 14) does.

## 4. Stable and training

**Stable.** Every player gets one, around the open square behind the batting area: two on each side and four along the back, all facing the middle. Their places are in `StableMap`. There are eight, so a server holds 8 players; raising the server size means adding places first.

**The lobby grows with its players.** A place without a player is covered by a snowy hill with houses and trees, behind a hedge like the one around the lobby. When a player gets the place, its hill sinks into the snow in about 2 seconds. When they leave it comes up again after 20 seconds, but only if nobody stands there. The places nearest the plate fill first, so the back row opens with the fifth player. Nobody's stable moves, and with 8 players the lobby has its full size. The red path along the back row is covered too, except where it is the way to someone's stable.
- The pieces are in `Shared.Logic.LobbyMap`. `Services.Lobby` decides what is open and stops players with invisible walls; `Controllers.Lobby` draws the hills from `ReplicatedStorage.Assets.LobbyHills`. In Studio's edit view every place is open.
- `/lobby 5` in Studio shows the lobby as if five stables were taken; `/lobby 0` is back to normal.

**Conveyors.** The red paths are belts that add 28 studs a second to walking (24). From the back row the right belt runs to the batting area and the left one back home, both around the big tree. Along the back row the belt next to the stables runs outward and the other one inward. The belts stop where the paths meet and just before the plate. They are the parts in `StartingArea.Conveyors`, which push by themselves; the arrows are drawn by each client. After changing a lane or a hill's place in `LobbyMap`, the parts or the hill must be built again (`LobbyMap_Test` checks most of this).

- Holds 10 animals at level 1, and 2 more per level, up to 40 at level 16.
- The next level costs `400 * 6^(level - 1)` cash.
- Pays its animals' income every second while the owner is in the game.
- An animal sells for 60 seconds of its income, from the Inventory or the Sell Animals booth.
- The animals roam the stable, and everyone can see everyone's.
- **Inventory** (button on the left, B, or Y on a gamepad): everything the player owns, in five tabs that work the same way: a grid, the chosen thing beside it, and a green tick on what is in use. PETS has every animal on a card in the colour of its rarity, with a silver, gold, diamond or rainbow outline if it is of that material, with its income and training boost, strongest first, choosing the companion, EQUIP BEST, selling (the next animal in line is chosen after it, `Logic.Choice`), more room, and two shortcuts, MY STABLE and GO HIT!, that take the player there at once. BAT has the bat in hand with its dice, above its skins. Its skins, BALLS and TITLES show only what the player owns, to wear or take off.
- **Sell Animals booth:** equal animals share a row, and one button sells all ordinary ones: Common and Uncommon animals of Normal size without a mutation.
- Selling anything else asks SURE? first, in both places.

**Pitching machine.** Training runs along a lane across the front of the stable. Seen from the front, the machine is at the left end, the blue pad for the batter at the right end, and the upgrade sign behind the machine by the fence. Stepping on the pad puts the player in a fixed batting position; moving leaves it. Only the owner can train there.

- Training runs by itself: a ball comes every second (`pitchEvery` in `Tuning`), the batter hits every one, and every one pays the full rate. There is nothing to time, so AFK training is possible on purpose.
- Each ball arrives at a different spot, anywhere the bat can reach and a stretch further round than the last. The batter has a swing of its own for this (`drill` in `BatPose`), 0.24 seconds to the ball with a slow wind-up and a whip of the last 0.075, or shorter when the machine is fast. The bat rests over one shoulder and swings from there, forehand or backhand; afterwards it rests on the side the ball was on. Hips and chest turn together, never more than 26 degrees apart, and the arms and legs follow by inverse kinematics (`BatRig`).
- **2x circle.** Every 5 seconds a circle pops up somewhere on the screen for 4 seconds, with a ring closing in on it. Click or tap it, or press L1 on a gamepad, and the machine throws twice as fast for 2 seconds. Clicking every circle earns about 40% more than AFK. The numbers are `boostGap`, `boostShown`, `boostLasts` and `boostSpeed` in `Tuning`.
- The swing at the plate is chosen in `fullSwing` of `Controllers.BatMotion`; a new one for a bat is made in `BatPose`. It has to meet the ball where the current one does, because training balls are aimed from the same spot.
- Roblox disconnects players after 20 idle minutes, and a game can't stop that. So after 17.5 idle minutes (`afkMove` in `Tuning`) the player is told and moved to another server of the game, where the idle time starts over. Their save goes with them, and if they were training they are put back on their own pad and train on. It retries until it works; if public servers keep refusing, they get a new server of their own, and players in a private server go back to it. Each move counts as a new visit, so playtime rewards start over, and admin luck is lost. `Services.Afk` and `Controllers.Afk`; `/afk` in Studio moves the player at once.
- Full rate, per half second = `(floor(1.45^(level - 1)) + level - 1) * (1 + boosts of all animals in the stable)`, rounded. A ball pays twice that; parts of a power are carried over to the next ball.
- 20 levels. The next one costs `150 * 4.4^(level - 1)` cash, bought on the sign beside the machine.
- The machine changes its look every 4 levels.

## 5. Bats and economy

Bats are bought with cash at the Bat Shop booth. Each looks better, rolls better luck dice, has a slightly larger Perfect zone and holds its impact frame longer. The shop window draws the dice of every bat, and on the stall a die with a gold one on top lies on the counter under each one (the lower one is white, or gold too if all are), with the number of dice (`Bat Shop.Dice`; placed by hand, and `BatStall_Test` checks them against `Bats`).

| Bat | Price | Dice | Dice luck |
|---|---|---|---|
| Wooden | free | 1 | x1 to x6 |
| Bamboo | 1,500 | 1, all gold | x2 to x6 |
| Maple | 6,000 | 2, 1 gold | x2 to x72 |
| Bone | 40,000 | 2, all gold | x6 to x72 |
| Fiberglass | 250,000 | 3, 2 gold | x6 to x648 |
| Aluminum | 1,000,000 | 3, all gold | x24 to x648 |
| Bronze | 4,000,000 | 4, 3 gold | x24 to x5,184 |
| Carbon | 15,000,000 | 4, all gold | x64 to x5,184 |
| Winter | 50,000,000 | 5, 4 gold | x64 to x38,880 |
| Candy | 160,000,000 | 5, all gold | x160 to x38,880 |
| Neon | 500,000,000 | 6, 5 gold | x160 to x279,936 |
| Golden | 1,400,000,000 | 6, all gold | x384 to x279,936 |
| Toxic | 4,500,000,000 | 7, 6 gold | x384 to x1,959,552 |
| Crystal | 11,000,000,000 | 7, all gold | x896 to x1,959,552 |
| Phantom | 26,000,000,000 | 8, 7 gold | x896 to x13,436,928 |
| Inferno | 60,000,000,000 | 8, all gold | x2,048 to x13,436,928 |
| Thunder | 140,000,000,000 | 9, 8 gold | x2,048 to x90,699,264 |
| Solar | 320,000,000,000 | 9, all gold | x4,608 to x90,699,264 |
| Galaxy | 750,000,000,000 | 10, 9 gold | x4,608 to x604,661,760 |
| Celestial | 1,800,000,000,000 | 10, all gold | x10,240 to x604,661,760 |

**Every bat is one step better than the last:** by turns its last white die turns gold, or it gets one more die. So every second bat is all gold, the Celestial Bat too. Gold dice add up; a bat never loses one. There are never jumps (`Shop_Test` checks it), so a new bat can only go at the end, or needs all the dice above it moved.

**Bats come at an even pace,** whatever area the player is in: about every 5 to 15 minutes at first and every 10 to 35 later. The bats up to Golden got cheaper on 2026-12-23, because one die less makes the first bats' eggs worse. In the simulation before that it was after 2, 7, 17, 30, 41, 55, 62, 84, 90, 115, 122, 148, 167, 180, 210, 238, 256, 289 and 307 minutes, with the Celestial Bat just after the first trip to the Moon. With prices this close together a lump of cash can pay for two: it happened about once per player, among all 19 bats. That is why the stable earns only 10% while away. Bats can be bought in any order.

**Cash comes from** hits, stable income, selling animals, rewards and Robux packs. **It is spent on** bats, machine levels and stable levels. The 2x Money pass doubles hits, stable income and what the stable earns while away, not sales or rewards.

**Limit.** Cash and power both stop at 10^300 (`most` in `Tuning`). Amounts are shortened with K, M, B, T, Qa, Qi, S, Sv, O, N, Dc (10^33), Udc, Ddc and so on, through Svqt (10^174), up to Nng (10^300). A number keeps about 15 digits, so adding something far smaller than that to a huge amount changes nothing. The Top Power and Top Money stores hold values above 10^15 as an exponent; only read them through `Leaderboards.unpack`.

**Bat skins.** A skin changes how a bat looks and nothing else. Every skin fits every bat, one is worn at a time, and everyone sees it. The Inventory is where a player changes between the ones they own, from anywhere. The SKINS tab of the Bat Shop shows every skin, their own first, and is where they are bought. A new one is put on straight away.

| Skin | From |
|---|---|
| Candy Cane | 100K cash |
| Gingerbread | 100M cash |
| Frostbite | 1T cash |
| Reindeer | 149 Robux |
| Santa | 249 Robux |
| Holly | season pass, free lane, tier 15 |
| Gift Wrap | season pass, paid lane, tier 1 |
| Northern Lights | season pass, paid lane, tier 15 |
| Christmas Star | season pass, paid lane, tier 30 |
| Black Hole | only the lucky wheel, 1% |

All bats are built from the same named parts. `BatSkins.dress` recolours those and adds up to 12 small pieces, listed in `Config.Skins`. The bat keeps its own hit effect.

**Balls, titles and decorations** (`Config.Looks`) are won in the season pass, kept for good, and change nothing but the look.

| Look | Kind | Tier |
|---|---|---|
| Snowball | ball | free 10 |
| Ornament Ball | ball | paid 5 |
| Gingerbread Ball | ball | paid 20 |
| String Lights | stable decoration | free 18 |
| Snowman | stable decoration | paid 10 |
| Big Christmas Tree | stable decoration | paid 25 |
| Snow Slugger | title | free 22 |
| Christmas Champion | title | free 30 |
| Santa's Slugger | title | paid 28 |

Everyone sees the ball a player hits; balls in training stay plain. Decorations each have a place of their own on the stable, so all of them show at once (`Shared.Decor` builds them; nothing collides). A title is a line above the name tag. Titles are fixed texts, never typed by players. Ten more titles come from the animal book, one for every full page.

**Stable skins** (kind `Stable` in `Config.Looks`) change the building, the fence and the ground colours of the player's stable, and nothing else. Everyone sees them. Three are sold only for Robux, in the STABLES part of the Shop; the other seven are in the season pass, mostly in the paid lane. The STABLES tab of the Inventory shows the ones the player owns and is where they are changed. A new one is used straight away, and the plain Little Barn can always be put back.

| Stable | From |
|---|---|
| Pirate Ship | Robux, 299 |
| Space Base | Robux, 399 |
| Dragon's Lair | Robux, 499 |
| Log Lodge | season pass, free 7 |
| Gingerbread House | season pass, free 21 |
| Grand Barn | season pass, paid 2 |
| Santa's Workshop | season pass, paid 8 |
| Circus Tent | season pass, paid 13 |
| Snow Globe | season pass, paid 19 |
| Ice Palace | season pass, paid 26 |

Each skin is a model in `Assets.Stables`, built in the stable's own space (`StableMap`). `ServerStorage.StableTemplate` holds only what works: ground, training lane, signs. `Shared.StableSkins` swaps the rest, and moves the Big Christmas Tree to where it fits each roof (the model's `Tree` and `TreeScale` attributes). The Little Barn and the Grand Barn take the colours of their place in the lobby.

The three stables from the shop are the only ones that move:

- **Pirate Ship:** the ship rocks on its waves, sails and flags blow, four cannons fire one after another, a kraken's arms sway around it, a parrot circles the masts and the treasure chest opens and shuts.
- **Space Base:** the rocket takes off, flies out of sight and lands again. A flying saucer borrows a cow, an alien waves from the dome, and the ring, the dish and the lights keep turning.
- **Dragon's Lair:** a dragon sits on the volcano, breathes fire, and once a round flies over the stable and lands again. Lava runs down the mountain, whose own eyes blink, and an egg rocks on the treasure.

What moves is in the folder `Live` of the model. The server leaves it out; every player's device builds and moves its own (`Shared.StableRig` with one module of movements for each skin, `Controllers.StableLife`). All players see the same moment by the shared clock. Stables far from the camera move less often or stand still. The moving parts never collide; what players can bump into is in the rest of the model, partly unseen. The models from before are in `ServerStorage.StableSkinsBackup`.

## 6. Rewards and shop window

**Season pass** (Pass button, top left). 30 tiers with a free and a paid lane. The first season, Christmas, runs from 22 December 2026 to 22 January 2027, midnight UTC. All of it is in `Config.Season`. The window's Christmas look (snow, lights, candy stripes, colours) is in `Controllers.PassTheme`; a new season needs its own.

- **Points** come only from quests. Everyone starts at tier 1, so its reward can be claimed right away. Tiers 2 to 5 cost 5 points each, then 8, 11, 14, 17 and 20 for each next five: 370 in total.
- **Quests** are the same for everyone and pay by themselves: 1 hourly (2 points), 3 daily (3 each, new at 00:00 UTC), 3 weekly (15 each, new on Monday) and 5 for the whole season (8 each, done once). They ask for hits, Perfect hits, rarities, sizes, mutations, 2x circles or sales, or two of those at once. Standing at the pitching machine alone never counts, and nothing depends on distance or cash. Every daily, weekly and season quest together reaches tier 30 in about 21 days.
- **Adding quests while a season runs:** progress is saved by a quest's place in its hour, day or week, so a changed list could pay twice. Give new ones a `from`: a Monday after the update. The ones added in December start on 28 December 2026. Never reorder a season's own quests.
- **Rewards:** boosts, cash and looks, no spins. Cash is what the player's own stable makes in 3 to 13 minutes, without a running cash boost (twice that in the paid lane), with a small minimum per tier. The best rewards are in the paid lane.
- **Boosts** (`Logic.Boosts`): 2x Luck, 2x Training (twice the power gained from training, not twice the power a player has; `Power` in the code) or 2x Cash, for 10 minutes in the free lane and 20 or 30 in the paid one. They start when claimed. The same kind adds time and never gets stronger; different kinds run together. Time only passes while the player is in the game, and is saved. The screen counts them down among the timers.
- **Tiers for Robux:** 1 for 49 or 5 for 199. They keep the progress towards the next tier, and aren't offered when fewer tiers are left. Bought tiers that can't be used count for the next season.
- **The paid lane** costs 399 Robux and is bought again each season. Buying it late opens every tier already reached. It is a developer product, because a game pass would last forever. A payment that can't be used yet counts for the next season.
- **At the end of a season,** rewards that were reached but not claimed are given automatically, and points start over.
- **A new season** is a new line in `seasons`, with an ID never used before, and new rewards in the lanes.

The HUD windows come from the UIverse kits, connected to this game's own server code and restyled (`DESIGN.md`).

**One Gifts button.** Daily, playtime, the wheel, codes and the group reward are tabs of one window. The button counts what is ready to take and opens the tab that has it; with nothing ready it shows the time until the next gift. On the right, one banner at a time offers the Lucky Swing, x2 Money or x2 Luck and changes every 8 seconds, but not under a pointer.

**Cash rewards grow with the player.** Daily, playtime, wheel, group and code cash is worth some minutes of what the player's own stable makes, without a running boost, and has a small minimum (`Seconds` and `Cash` in `Config.Hud`, worked out in `Logic.Worth`, as in the season pass). The windows show the player's own amounts. Cash packs for Robux are fixed.

- **Daily:** seven days, then it starts over: 2 minutes of cash, 1 spin, 4 minutes, 2 spins, 8 minutes, 3 spins, 20 minutes.
- **Playtime**, counted per visit: 5 min gives 1 minute of cash, 15 min 2 minutes, 30 min 1 spin, 60 min 4 minutes, 90 min 2 spins, 120 min 6 minutes, 180 min 10 minutes.
- **Lucky wheel:** the Black Hole bat skin 1%, 30 minutes of cash 4%, 10 minutes 10%, 3 minutes 20%, 1 minute 22%, 30 seconds 23%, twice the power from training for 5 minutes 10%, twice the cash for 5 minutes 10% (the same boosts as in the season pass, which add up in time). Who has the skin already gets 30 minutes of cash for its slice instead, and sees that in the shop. New players start with 1 spin, and everyone gets a free one every 30 minutes. Every slice is as wide as its chance and shows it (`Logic.Wheel`); the wheel and the shop read odds and amounts from `Config.Hud.Wheel`. The wheel itself is a picture drawn for these weights: after changing one, draw a new one with `tools/draw_wheel.py`, whose top says what else to do. A test fails until that is done.
- **Codes:** one use per player. They are kept only on the server, in `CODES` at the top of `Services.Rewards`. Never copy them into this repo or a shared module.
- **Group reward:** 10 minutes of cash and 3 spins, once, for members of Eggsplosions Group. Players who aren't in it get Roblox's join prompt and the reward right after joining; a join request that has to be accepted gets a message to come back later. The server checks membership itself.
- **Top Power and Top Money boards:** the ten best players of the whole game, in the home square. Players in the server are up to date within 5 seconds; everybody else is stored and read every 2 minutes. The player list shows cash and power too. In Studio the boards only show players who are there.
- **Top Donators board:** Robux donations in eight tiers, ranked E to SSS.
- **Donation shows,** seen by the whole server and bigger with the amount: every donation drops a crate by parachute with the donor's picture, 500 Robux adds a blimp and confetti, 1,000 a rocket and fireworks, 10,000 a falling meteor.
- **Settings:** Music and SFX sliders, each with its own mute button. They last until the player leaves the game.

Robux cash and spins lead to chance-based rewards, so players whose region restricts paid random items can't buy them. That includes the season pass and its tiers, which hold cash and luck, and the Lucky Swing and 2x Luck pass (`Luck` in `Config.Hud`), which such players don't see at all. The Lucky Swing's card shows its odds for the player's bat in the farthest section they have reached, so its banner opens the shop. Bat skins and stables are always the same item, so everyone can buy them. Keep that check.

## 7. Look, sound and map

**Controls**

| Action | Keyboard and mouse | Gamepad | Touch |
|---|---|---|---|
| Swing | left click or E | R2 | tap anywhere right of the thumbstick's 40% of the screen |
| Leave the plate or training | move | move | move |
| Inventory | B | Y | button |
| 2x circle | click it | L1 | tap it |
| Close a window | its X | B | its X |
| Roles panel, if allowed | H | - | its button |

- The look and the feel of the interface are in `DESIGN.md`, who it is for in `PRODUCT.md`. `Controllers.Ui` draws it, `Shared.Juice` makes every button lift, squash, spring and spark, and `Controllers.Timers` holds the text lines in the corner. A button with the attribute `Tempt` hops: use it only for something that can be taken or afforded now.
- The two slots at the bottom show the bat in hand with its dice and the companion with its distance. The dice are drawn, not written. Pressing a slot opens that tab of the inventory. BAT shows the bat with its dice and the luck they give, above its skins. Dice can't be upgraded by themselves: better bats have better dice.
- One window is open at a time. While one is open nothing counts as a swing and the HUD's buttons are hidden, and while batting the menus step aside. Screens shorter than 500 pixels (phones) get a tighter layout that keeps the thumbstick and jump button free.

- Little arcs of lightning crackle over every pitching machine, more with each ball, and a yellow storm on the player's own at double speed (`Controllers.MachineSparks`).
- Every message to players uses one banner at the top of the screen, in front of all windows but always under the goal, never over it (`Shared.TopRow` says how much of the top is taken; the banner of a rare find uses it too): red when something is refused, green when it worked. Client code calls `Ui.toast(text, bad)`; the kits fire `MainHUD.ShowToast`.
- Spending cash makes no sound of its own; only gains do.
- Colourful, vibrant and Christmas-themed: snow, lights and pines around the home square, which is called Christmas Village. Every valley section has its own theme and ground, so sections are easy to tell apart.
- The hills around Christmas Village carry 26 little snowy houses with lit windows, fairy lights and smoking chimneys, plus Santa's workshop and the igloo; two hill sections on each side are turned to close off the back. The houses are in `Surroundings.VillageHouses` and have no collision. The lobby from before it was made smaller is in `ServerStorage.LobbyBackup2`.
- The space around the spawn stays plain, so a new player sees the red carpet, the plate and the field first. Decorations belong around the square and on the hills. What was cleared away is in `ServerStorage.SpawnDecorRemoved`.
- Santa's sleigh flies a lap around the lobby every 32 seconds, and five little trains share one closed railway around the big tree, the three snowmen and the tree in the square. `Controllers.Rides` moves them on each player's device. They have no collision, so they never block anyone. Two are passenger trains (red, and a blue streamliner) with some windows lit and some dark, one carries coal, one carries logs, a tank and parcels, and one is made of candy. Every stop has a tiny station with tiny people, who stroll along the platform, go in and out of the station house (`Shared.Logic.StationWalk`), and stop to hop while a train is there. Each train waits 5 seconds at every station, at its own moment. The trains go underground wherever the line meets a red path or a conveyor. The line itself is in `Shared.Logic.RailRoute`; if a stop changes, the rails, stations and tunnel mouths must be laid again and `RailRoute_Test` must still pass, which also checks that trains never meet.
- The hills, stalls and board frames are built from Stud Pack V1 (Creator Store 128071741625902, by Gaelrivera135); its stud materials are in `MaterialService.StudPack`. Every hill is a cliff in its section's rock colour (chocolate in Candy Land, lava cracks in Volcano, ice at the North Pole) under an overhanging top, with snow along the edge except in Volcano. The stalls have candy-striped awnings, red for bats and green for selling, with snow and lights. The old hills and stalls are in `ServerStorage.MapBackup`.
- Each section's 200 studs of hills and scenery are repeated five times, every second one turned around (`Farm`, `Farm2` to `Farm5`, and so on). Every stretch is in two parts: its large shapes in `Decor`, and what is small (animals, presents, ornaments, parts under about 4 studs) in `DecorDetails`. `Controllers.Scenery` shows the first up to 900 studs from the camera, where the fog hides everything, and the second up to 500, and adds no small things while the camera is faster than 1,100 studs a second. That is about 4,800 parts at a time instead of 16,400. Scenery under 8 studs casts no shadow. After changing a section's first stretch, its copies have to be made again, in both folders.
- Fog hides the end of the valley. The old space stretch, its floor and end wall are in `ServerStorage.SpaceBackup`. The current section's name is at the top of the screen (hidden while a window is open), and distance is shown while the ball flies.
- The plate is at the world origin. Balls fly toward -Z; the side stables start at Z = 36, the back row's fronts are at Z = 128 and the lobby ends at Z = 178.
- Fire is cartoon-style but layered: a soft glow, curved flames that run from a pale hot core to a deep edge in the player's own fire colour, then licks of flame, embers and a little smoke streaming off the back. It follows the ball: longer the faster it goes, held as it is while the ball hangs in the air, with small bursts now and then. The trails (`Controllers.Streak`) are drawn along where the ball has been (`Flight.past`), not with Roblox trails, which fade with time: so they always end at the ball and keep their shape while it hangs. Everything about a ball reads `Flight.clock`, the same time for a whole frame; `os.clock` puts effects a few studs off a fast ball. It must never cover the ball, also seen from behind. Landings throw chunks of earth and leave a crater, which goes when that player hits their next ball, or after 25 seconds.
- Animals, eggs and effects are built from parts by code (`AnimalFactory`, `EggFactory`, `Flames`).
- Every animal has a body and pose of its own, so it can be told by its outline alone, and no two are the same animal in other colours. Divine ones have one large radiant feature, Celestial ones floating planets and stars, Secret ones are dark or ghostly with a broken outline, and Transcendent ones are the grandest. Limits at Normal size (blocks, longest side): up to Legendary 70 and 8.3 studs; Mythical 70 and 8; Divine, Celestial and Secret 85 and 9; Transcendent 100 and 10. `AnimalBodies_Test` checks them.
- The training camera looks down from close behind the batter, so everywhere the bat can reach fills the middle of the screen, with the machine at the top (`EYE` and `TARGET` in `Controllers.Trainer`).
- Every bat has its own hit effect, shown in the impact frame and on every hit in training: Wooden (a slam of wind), Maple (the same with a few red, orange and yellow maple leaves), Aluminum (sparks showering in every direction, bouncing and crackling), Carbon (black rocks with glowing cracks, streaks of lava and glowing shockwaves; no round pieces). Candy (a pink blast with a mint-striped shockwave, lollipops, mints, wrapped sweets and sprinkles), Golden (three golden shockwaves and beams of light, with a shower of coins and gems), Crystal (a crown of shiny crystals shooting out of the ball, with a rainbow ring, beams in all colours, diamond-shaped flashes and gleaming shards). Inferno (a whirlwind of fire around the ball's way, yellow at the root, over cracked ground, with sparks from white hot to barely glowing), Galaxy (space bends: rippling rings, light dragged in and flung out again, a spiral of stars and a glass lens behind the ball; in training a small galaxy with planets around it), Celestial (the ball gets golden-edged wings, with swords of light coming down around it). In training Wooden, Maple and Crystal are kept small. Training uses fewer pieces than the plate, and fewer still when hits come fast. They are in `LOOKS` of `Controllers.HitFx`.
- Every hit begins with a slam in the bat's colours (`slam`): a solid blast right behind the ball, there and gone at once. In training it is smaller, and the bats up to Bronze and Winter go without. At the plate a thick shockwave follows, slabs of ground are thrown up too, a hit of 85% or better gets its flash frame (section 2), and a second blow follows as the ball leaves. Carbon, Golden, Crystal, Inferno and Celestial go without the glow around the ball and the second blow, because every one of them ends in its own way. The burst explodes faster than life and only then hangs in slow motion (`clock`).
- A hit at the plate adds the bat's finisher, a few huge shapes scaled by how good the hit is. The better the bat, the bigger everything is and the more beats the finisher has: Wooden (a cannon shot of wind with splinters), Maple (a giant maple leaf and a whirlwind of leaves), Aluminum (two big showers of sparks with a little lightning), Carbon (cracks in the ground, black rock breaking through, then two jets of lava), Candy (a giant lollipop and ribbons, then candy canes shooting out of the ground), Golden (a giant spinning coin, then towers of coins, then two fountains of coins out of the ground, while golden sparkles keep flying off the ball), Crystal (shards fly in and lock together around the ball while a giant jewel turns beside the batter and crystals break out of the ground; it all trembles, then the air shatters like a window and the light breaks into all colours of the rainbow), Inferno (one huge whirlwind of fire around the ball's way, yellow at the root, waves of fire that shoot up as they run out from the batter's feet, magma horns breaking out of the ground on both sides (`HORNS`) and burning rocks crashing down, then the whirlwind bursts wide open), Galaxy (a black hole in a giant galaxy while the view itself stretches, then planets whirling by, then space ripples and bursts), Celestial (the batter grows wings and a halo under a giant star, then swords of light, then whirling feathers, then the star on the ground in a circle of rising columns of light). Nothing big may cross the ball's way or cover the ball: giant things stand beyond the batter, the rest to the sides. They are in `FINISHERS` of `Controllers.HitFx`.
- Six of the bats, first in training and then their finisher: Fiberglass (a springy hoop that swings tall and wide with whipping threads; two huge hoops and glass rods out of the ground), Bronze (a circle of spears that lunge ahead, with drops of hot bronze; a giant gong rings three times among old pillars), Winter (snowballs, snowflakes and a small snowman; a blizzard with a giant snowflake and five snowmen that fly to pieces), Toxic (streaks of slime, bubbles that pop and a puddle; the ground floods, slime shoots up in jets under a giant sign for danger), Thunder (lightning out of the ball and one bolt from the sky; a storm rolls in and strikes on both sides, the last bolts the biggest), Solar (the sign of the sun behind the ball with hoops and loops of fire around it; a sun rises over a turning sun on the ground, hoops of fire spin around the ball and arches leap along its way, a moon covers the sun, and then light bursts out of it and beams crash down).
- The four newest: Bamboo (wind with leaves and a few stalks; bamboo shooting out of the ground), Bone (dust and small bones; the skull of a T-Rex while ribs break out of the ground), Neon (squares that grow in steps and pixels that jump; a monster of pixels in a tunnel of squares with bars like a music player, then everything bursts into pixels), Phantom (four small ghosts and flames of souls; a giant ghost, hands out of the ground and ghosts circling the ball's way, then their souls burst free). The first bats, up to Fiberglass, are kept simple on purpose, so that later ones feel better.
- **Edges of the screen** (`Controllers.HitEdges`): from Toxic on, the edges of the hitter's own screen glow in the bat's colour and the picture takes on a tint. The bats before it have none. The last three have their own: Solar (tongues of fire that flare up at the eclipse), Galaxy (stars and streaks dragged around the edges), Celestial (beams from above, golden borders with gems in the corners, sinking feathers). There is none with reduced motion.
- Every kind of hit has its own sound, built for impact rather than realism: Perfect (a sharp bat crack with a deep thump behind it), Great (a lighter version of it), Good (punch and bat) and Weak (a thud). Training always uses the Perfect one. The recordings come from Roblox's library; they are kept short, with no rumble or debris after them, and the layers are set in `HITS` of `Controllers.Audio`. A player's own hits play at full volume, other players' from where they stand.
- Every ball lands with a ground slam: a deep hit, a rock and bursting earth, louder and deeper the farther it flew. Burning balls (500 studs or more) slam hardest.
- Eggs crack cleanly, not crunchily: one dry snap per shake, higher with every rarity, and a deeper snap with a breaking egg when they hatch.
- The luck dice rattle while they spin, clack as each one lands, and end in a punch.
- No bells when the ball crosses into a new section or while an egg opens. Mythical and rarer hatches still get their fanfare.
- Music is seven classical pieces played by orchestras (Mozart, Tchaikovsky, Grieg, Beethoven and Handel, no remixes) by APM Music from Roblox's own audio library, shuffled for each player (`Config.Music`). That licence covers use inside Roblox only.

## 8. Admins and name tags

**Admin panel.** The shield button, left of Invite and Settings, appears for anyone with rank 254 or higher in the group that owns the game. The server checks this on every request. It finds the group by itself, so it needs no ID. The window is built from the same parts as the other windows (`Ui`): pick a player or everyone on the left, then a tab. What can't be done to who is picked is grey. Pets, bats and skins are picked from a grid of pictures, pets by rarity or by searching.

- **GIVE:** for one player or everyone: give cash, set power, luck times up to 1Qa until they leave, give an animal, choose the next egg. Amounts can be typed as `5000`, `2.5m`, `3 Svqt`, `1e256` or `10^256`. An animal's section can be chosen, because it sets what the animal earns; it starts at the farthest one it lives in. For one player: choose the exact pet or the dice of the next hit, and give every boost for 5 minutes.
- **PLAYER:** go to, bring, kick, ban for 1 day, 7 days or forever. Unban works by username.
- Admins can't kick or ban each other.
- **TEST,** for trying out features on one player at a time, in Studio and in the live game: hold or own any bat, wear or own any skin, own every ball, title, decoration and stable skin, set the level of the pitching machine or the stable, fill the stable, add season points, open the paid lane, start one's own pass over, 10 spins, make the daily and playtime rewards ready, fill a page of the Index, pretend 8 hours away, move to another server like an idle player, and see the question whether to start over. What it gives is real and is saved.
- **SERVER:** start any event for a minute, or bring the server goal to its last hit. Donation shows can be played here in Studio only, so real players never see a donation nobody made.
- An admin can only reset their own season pass, because a reset takes away a paid lane, and only ask themselves whether to start over.
- What the panel may ask for is in `Logic.Admin`; a new test tool needs a check there, an action in `Services.Admin` and a button in `Controllers.AdminPanel`.

**Name tags** (UIverse kit) are separate and do need the group ID. Tags are Owner, Developer, Admin, Staff, YouTuber and Member. A title from the season pass is a separate line above it (`Services.Looks`). One tag is shown per player, with a microphone bubble for voice chat. Country flags are switched off, because they tell strangers where a player lives.

**Roles panel** (H, only for the Owner and Admins):

- **Give role:** the Owner can give any role except Owner; Admins can give Staff, YouTuber and Member. Nobody but the Owner can change their own role. Roles given here are saved and win over the lists in `TagConfig`.
- **Create tag:** the Owner can make up to 20 tags with a name of up to 14 letters, an image and a colour. The Owner and Admins can give them to players.

## 9. IDs that must be added

Any entry left at `0` means "not set up". Paths are in the Roblox place. The game pass and all developer products below have been created on sale and wired in, with custom 512x512 icons (source PNGs in `icons/`); the season pass's is a Christmas one, to change with the season; the group reward's group ID is set; the name tags' one is still `0`.

Products and passes must be created in this experience: [Creator Dashboard](https://create.roblox.com/dashboard/creations) > Homerun for Egg > Monetization. IDs from another game won't work.

### Known IDs

| What | ID |
|---|---|
| Experience (universe) | `10792024591` |
| Place | `73994971968937` |
| Group that owns the game (Eggsplosions Group) | `795503816` |

### Group ID: 2 places

Both take the group ID above.

| Where | Field | What it switches on | Added? |
|---|---|---|---|
| `ReplicatedStorage.Shared.Config.Hud` | `GroupId` | the group reward | yes |
| `ReplicatedStorage.OverheadTags.TagConfig` | `Config.GroupId` | automatic name tags by group rank | no |

Before setting the second one: the group's Admin role is rank 254, and `TagConfig` gives rank 254 the **Developer** tag. To show **Admin** instead, raise Developer's `MinRank` to 255 (Owner, listed first, still wins at 255). `UserIds` in the same file gives a tag to specific people, for example YouTubers.

### Game passes: 2

In `ReplicatedStorage.Shared.Config.Hud`, `Products.<key>.Id`.

| Key | Gives | Price | ID |
|---|---|---|---|
| `x2Money` | 2x cash from hits and stable income, forever | 199 | `2130546346` |
| `x2Luck` | 2x the luck of every hit, forever | 299 | `2130685371` |

### Developer products, shop: 21

Same file and field as the game pass.

| Key | Gives | Price | ID |
|---|---|---|---|
| `Spin2` | 2 spins, on the wheel's window | 29 | `3750506960` |
| `Spin5` | 5 spins, on the wheel's window | 59 | `3750506973` |
| `Spin10` | 10 spins, on the wheel's window | 99 | `3750506982` |
| `Spins1` | 1 spin | 19 | `3749451420` |
| `Spins3` | 3 spins | 49 | `3749451425` |
| `Spins10` | 10 spins | 149 | `3749451432` |
| `Spins50` | 50 spins | 499 | `3749451478` |
| `Cash24K` | 24,000 cash | 29 | `3749451486` |
| `Cash200K` | 200,000 cash | 149 | `3749451490` |
| `Cash800K` | 800,000 cash | 399 | `3749451528` |
| `Cash4M` | 4,000,000 cash | 1,199 | `3749451532` |
| `Cash8M` | 8,000,000 cash | 1,999 | `3749451536` |
| `SeasonPass` | the paid lane of the current season | 399 | `3749979566` |
| `PassTier1` | 1 tier of the current season's pass | 49 | `3750007955` |
| `PassTier5` | 5 tiers of the current season's pass | 199 | `3750007963` |
| `SkinReindeer` | the Reindeer bat skin | 149 | `3749979571` |
| `SkinSanta` | the Santa bat skin | 249 | `3749979576` |
| `StablePirate` | the Pirate Ship stable | 299 | `3750254630` |
| `StableSpace` | the Space Base stable | 399 | `3750254635` |
| `StableDragon` | the Dragon's Lair stable | 499 | `3750254640` |
| `LuckySwing` | 1 Lucky Swing | 19 | `3750493364` |

The real price is the one set in the Creator Dashboard; `Price` in `Config.Hud` matches it and is shown until Roblox's product info loads (and on the right-side offer buttons).

### Developer products, donations: 8

In `ReplicatedStorage.UIverseDonate.Config`, `Tiers[n].ProductId`. The product's price in the dashboard must equal `Robux`, because that is the amount the board counts.

| Tier | Robux | ID |
|---|---|---|
| E | 5 | `3749451598` |
| D | 10 | `3749451601` |
| C | 15 | `3749451604` |
| B | 50 | `3749451661` |
| A | 100 | `3749451665` |
| S | 500 | `3749451670` |
| SS | 1,000 | `3749451728` |
| SSS | 10,000 | `3749451733` |

### While an ID is 0

- Shop items: hidden outside Studio, and can't be bought.
- Donations: a free test donation in Studio, "not set up" in the live game.
- Group reward: closed. Name tags: only the group owner gets one automatically.

After adding IDs, save and publish the place, then check each purchase window shows the right item and price.

### Icons & thumbnails (`branding/`)

| File | Role | Size |
|---|---|---|
| `branding/logo_christmas.png` | Christmas game/group icon (Santa-hat Bacon Hair + candy-cane bat + rainbow `?` egg) | `1024×1024` |
| `branding/logo_normal.png` | Normal game icon (Bacon Hair + golden bat + rainbow `?` egg) | `1024×1024` |
| `branding/thumbnail_3_crater_mystery.png` | Thumbnail 1 (top-down Volcano crater + obsidian-black mystery `?` egg + `1 in ???`) | `1920×1080` |
| `branding/thumbnail_2_evolution.png` | Thumbnail 2 (`100m → 2,000m!` split-screen evolution + `$5,000,000/s!`) | `1920×1080` |
| `branding/thumbnail_1_valley.png` | Thumbnail 3 (real 3D mid-swing Bacon Hair on BatterBox down the valley) | `1920×1080` |

## 10. How the code is organised

**The server decides, clients draw.** The server works out the arrow's height, distance, egg, animal and every payment. A client only says when it stopped the arrow, and that is believed only if recent, or that it clicked a 2x circle, which only counts while that circle is open.

| Place in the game | Contents |
|---|---|
| `ReplicatedStorage.Shared.Config` | All balance numbers and content: `Tuning`, `Bats`, `Rarities`, `Zones`, `Eggs`, `Animals`, `Skins`, `Looks`, `Boosts`, `Season`, `Hud`, `Music`, `Worlds` |
| `ReplicatedStorage.Shared.Logic` | Rules without side effects, used by both sides: `HitMath`, `PowerBar`, `BallPath`, `Journey`, `Globe`, `Companion`, `RarityRoll`, `Dice`, `Hatch`, `HatchShow`, `NumberFormat`, `Training`, `Pitching`, `Stable`, ... |
| `ReplicatedStorage.Shared.Net` | The one place where this game's remotes are named |
| `ReplicatedStorage.Shared.AnimalFactory` | Builds any animal from its body, with its size and mutation |
| `ReplicatedStorage.Shared.AnimalBodies` | The bodies, one function per animal: a module per section up to Legendary (drawn with the helpers in `Kit`) and a module per tier from Mythical up (`Shapes`); a section's module also holds its newer Mythicals |
| `ReplicatedStorage.Assets` | Bat and pitching machine models |
| `ServerScriptService.Logic` | Server-only rules: `AtBat`, `ProfileData`, `ProfileSessions`, `Shop`, `Rewards`, `Admin`, ... |
| `ServerScriptService.Services` | Connect the rules to players; started in order by `ServerScriptService.Main` |
| `StarterPlayer.StarterPlayerScripts.Controllers` | Everything the player sees and hears; started in order by `Main` beside it |
| `StarterGui`, `ReplicatedStorage.OverheadTags`, `ReplicatedStorage.UIverseDonate` | UIverse kits, adapted |
| `ServerStorage.UnitTest.Cases` | Unit tests, one module per subject |
| `ServerStorage.ImportedKits` | The kits as they were imported, for reference |
| `ServerStorage.RetiredDummies` | The old training dummies, no longer used |

**Common changes**

| To do this | Do this |
|---|---|
| Change a number | Edit its `Config` module; formulas are in `Logic` |
| Add animals | A line of exactly three names (60%, 30% and 10% class) under a rarity in `Config.Animals`, and a body for each in the section's or tier's module of `AnimalBodies`. The ID is the name without spaces and is saved with every animal, so to rename one keep its old ID in brackets: `Lava Lamp (LavaFox)` |
| Add a bonus to luck, money or power | `Stats.register(...)` from a service |
| Add a bat skin | An entry in `Config.Skins`; for Robux also a product in `Config.Hud`, for the wheel a slice there, for the pass also a tier in `Config.Season` |
| Add a stable skin | A model in `Assets.Stables` in stable space, with the attributes of the others, and an entry with the same ID in `Config.Looks`: `Robux` with a product in `Config.Hud` and a card in `MainHUD.ShopMenu` (`Controllers.StableShop` draws its picture), or a tier in `Config.Season`. `StableSkins_Test` checks that it stays on its plot and leaves the gate open. To make it move, add a folder `Live` with a Model for each joint and a module of the same name in `Shared.StableRig` |
| Add a remote | Its name in `Net`; check every value and rate-limit it on the server |
| Make sections harder or pay more | `HARDER` and `PAYS` in `Config.Zones` |
| Change how long areas take | `Config.Reach`, and the prices in `Config.Bats`, `Logic.Training` and `Logic.Stable` with it |
| Add something that happens to the ball in the air | `Journey.events` in `Logic.Journey`; show it with `Flight.onEvent` |
| Give a bat its own hit effect | A function under its ID in `LOOKS` of `Controllers.HitFx` for training, one in `FINISHERS` for the plate, and its colours in `SLAMS` |
| Add a service or controller | A module with `start()`, and its name in that side's `Main`. Services using `Profile` callbacks come before `Profile` |
| Add something to the save | A default in `ProfileData.new()`. Raise `VERSION` and convert old saves only if existing data changes shape |

**Old names.** The save and the shop still call the pitching machine's level `dummy`, so existing progress carries over.

**Saving.** `Profiles_v1` holds each player's record, locked to one server, autosaved about every minute and on leaving. A record that can't be read is never overwritten: the player is asked to rejoin. Purchases are stored with their receipt before they are confirmed, so none is paid out twice. Other stores: `TopPower_v1`, `TopMoney_v1`, `TopDonators_v1`, `OverheadTagRoles_v1`, `OverheadTagCustom_v1`.

Studio sessions don't save player progress, unless `ServerStorage` has the attribute `UseLiveSaves = true`, which writes to real players' records.

**Studio chat commands:** `/power 500`, `/cash 5000` (or `1e256`), `/luck 50`, `/egg SpaceSecret`, `/animal Lion Giant Gold`, `/fill`, `/afk`, `/points 50`, `/skin Santa`, `/stable StableIce` (or `None`), `/season pass` (the paid lane for free), `/season reset`, `/lucky 3` (Lucky Swings), `/restart` (shows the window that offers to start over).

## 11. Rules for working on the game

- The owner does the playtesting. After a change, hand over a short checklist of what to test.
- Work on the place through Roblox Studio in Edit mode. It is a Team Create place, so others may be editing.
- Keep the server in charge of every result and payment.
- Update the matching unit test with every change to a rule.
- Keep the UIverse credit in the kits.
- Update this document when the design changes.
- AI assistants may always commit and push to this repo without asking first. They never credit an AI in commits, and never commit redeem codes or other secrets.

## 12. Decisions already made

These were tried or considered, and the owner chose otherwise. Ask before bringing one back.

| Not this | But this |
|---|---|
| Several plates | One shared plate, players hidden from each other |
| Equipping animals to earn or train | Every animal in the stable counts; only the companion is chosen |
| Dice while stepping up | Dice while the ball hangs in the air |
| Camera cuts between the bat and the last event | One angle at the bat, then one flowing move |
| An upgrade shop | Pitching machine, stable and bats are upgraded separately |
| Training while walking around | A fixed position at the pitching machine |
| Timing hits on training balls, with half pay for standing by | Every ball is hit and pays in full |
| A golden training ball | A 2x circle that pops up |
| Distance and luck flags or arches along the valley | Shown on screen as the ball flies |
| A hatching panel on the side | The egg shakes and the odds climb above it |
| Distance fixed by power | Timing and a random carry matter too |
| Skipping animations with a click | The wind-up, flight and hatch always play in full |
| Fire on every hit | Only from 500 studs |
| Burning balls that roll on | They stop dead in a crater |

## 13. Open points

- The name tags' group ID in section 9.
- Never tested: the season pass with its boosts and bought tiers, bat skins, balls, titles, stable decorations and stable skins in a running game, real purchases, saving across a rejoin, several players at once, phone layout, the move to another server when idle, joining the group from the reward button, the pitching machine training, the bat hit effects, the longer valley, amounts above 10^15 on the boards and in Roblox's own player list.
- **Pace.** The times in section 2 are simulated, not played. The Moon has 5 hours of distance but no areas or bats of its own yet, and what comes after it isn't decided.
- **Cash packs.** They give fixed amounts (24K to 8M) that were chosen for the old prices. 8M now buys the first six bats after the Wooden one and nothing later.
- Never tested in a running game: everything in section 14.
- The server size is 16 players.
- The companion makes hits up to about 6.9 times as long, so a very lucky animal early on brings an area forward by a lot.
- D4 dice and a window for upgrading single dice were dropped on 2026-12-22 for gold dice.
- Selling dice separately from bats was tried and dropped on 2026-12-22: a better bat has better dice.
- Still to be played: the trip to the Moon, the Moon, the camera behind the ball, the new flight speeds, and how much smoother the game runs with less scenery (frame rate was not measured).
- The unit tests were run in Edit mode on 2026-12-22: all 259 that can run there passed. `Announce_Test` and `FlightCamera_Test` need a running game and still have to be run there. On 2026-12-23, after the dice, first egg, materials, training and rarity changes, 277 passed (without `ProfileSessions_Test`, which passed earlier that day).
- Touch: until 2026-12-23 the tap area for the swing only appeared while Roblox called touch the preferred input, which it doesn't on a touchscreen with a keyboard or mouse. Now every touch counts (`onTouch` in `Controllers.AtBat`). Still to be tried on a phone, a tablet and a touchscreen laptop.
- Still to be played: the glow of equal dice, eggs turning into materials, the larger companion hit, the outlines in the inventory, the first egg.

## 14. Keeping players

**Old saves.** Players whose save is from before the longer pace are asked once, as they join, whether to start over or keep everything (`Logic.Restart`, `Controllers.Restart`). Starting over takes two presses and resets power, cash (bought cash too), bats, animals, machine, stable and distance records. Passes, skins, looks, the season pass, the animal book, spins and boosts stay. Closing the window without choosing asks again next time.

**First visit.** A line under the area's name and an arrow lead through three steps: hit a ball, train to 40 power, buy the second bat. The steps are read from the profile (`Shared.Logic.Goals`), so nothing is saved for them. The offers, shop, daily, codes, wheel, playtime, pass and book buttons appear once the first animal has hatched.

**Next goal.** After the guide the same slim pill shows what the player is closest to: the next bat, machine level, stable level or section. When everything is bought, it is the page of the Index closest to full. The progress fills the pill, and it turns green, with one pop, when the goal can be paid for, and then says so: "You can get the Bone Bat!", "You can upgrade your machine!". Pressing it swings the camera round towards the place (`CameraDirector.face`, not while training) and shows the way for 30 seconds: the arrow, and a yellow glow on the thing itself, seen through walls (the upgrade board of the player's own machine, or the Bat Shop). For more room and for the Index it opens the window instead. Its X puts that goal away for the visit and all goals for 3 minutes; the steps of the first visit have no X.

**Animal book** (Index button; players only ever see the word Index, the code says Book). All 228 animals, a page for every rarity. Missing ones are dark shapes with the section they live in. Animals hatched before the book existed count.

| Share of a page | Reward |
|---|---|
| 25% | 2x Cash, 5 min |
| 50% | 2x Training, 10 min |
| 75% | 2x Luck, 10 min |
| 100% | +5% cash and training for good, and a title |

**Aiming** (AIM in the book). A player can pick any section their best hit has reached, and hits that would go farther land in its far half. Without it the book can't be filled, because strong players always reach the Moon. A weaker bat finds more of the common animals. In the simulation 30 hours gave about 200 of the then 222 animals with aiming, and about 30 without.

**Hunting** (HUNT on every animal in the Index). One press makes hits land where that animal lives, if the player's best hit has reached it; otherwise the card says how far to hit first. An animal with several homes is hunted in the one with the best odds (`Aim.hunt`). The pill under the area's name says "Hunting for Tapir in: Jungle", or names the section picked with AIM. It stays at the plate and while the ball flies too, so nobody wonders why their hits land there; its X makes hits go as far as they can again. Leaving the game ends a hunt and an aim. A hunt for a new animal ends by itself once it hatches; one for an animal they already have goes on until they stop it. With strong dice hardly any Commons are left in a near section, so then the player is told to hold a weaker bat. Saved as `hunt` next to `aim`.

**While away.** The stable earns 10% of its normal income for up to 8 hours, shown in a Welcome Back window. Less than 5 minutes away doesn't count, so neither does the move of idle players. The 2x Money pass and full book pages count; boosts, events and friends don't.

**Server events.** Every 15 minutes, for 3 minutes, in turn: 2x Luck, 2x Training, 2x Cash, 5x mutation chance. They follow the clock, so every server has the same one. They multiply with a player's own boosts.

**Server goal.** Everyone's hits fill one bar: 40 for every player there when it starts, less when players leave. Everyone with 3 hits or more gets 2x Cash for 5 minutes. The next one starts 5 minutes later.

**Friends.** 10% more cash for each friend in the same server, up to 30%, and a button to invite them.

**Measuring.** `Services.Analytics` sends the steps of the first visit, every new best bat and every new section to the Creator Dashboard (Analytics, Funnels and Custom events). Retention and session length are there already.

| Part | Rules | Services | Screen |
|---|---|---|---|
| Guide and goals | `Shared.Logic.Goals` | - | `GoalLine` |
| Book and aiming | `Shared.Logic.Book`, `Shared.Logic.Aim`, `Logic.Book` | `Book` | `BookMenu` |
| While away | `Logic.Away` | `Away` | `WelcomeBack` |
| Events, server goal | `Shared.Logic.Events`, `Logic.TeamGoal` | `Events` | `GoalLine` |
| Friends | `Shared.Logic.Friends` | `Friends` | `GoalLine` |

`Retention_Test` covers all of these rules.

**Later:** Roblox notifications, such as "your stable is full". They need 100 visits, an API key and players of 13 or over who opted in.
