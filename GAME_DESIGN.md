# Homerun for Egg: Game Design

A Roblox simulator. Hit a baseball down a themed valley; where it stops, it turns into an egg that hatches an animal. Animals live in your stable, earn cash and make you train faster, so you hit farther and find rarer eggs.

Snapshot of 2026-12-23. The code lives only in the Roblox place, not in this repo. If this document and the place disagree, the place is right: fix the document.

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
15. [Animals of space](#15-animals-of-space)

## 1. Core loop

1. Walk into the batting area. A short cinematic plays, then the power bar appears.
2. Stop the arrow as close to the middle as possible.
3. The ball flies half a second, your companion hits it on in slow motion, it flies another half second and the luck dice roll. Then it shoots off. Its distance decides the egg's theme and the cash.
4. The egg hatches where the ball stopped. The animal goes to your stable and you get cash for the hit.
5. Train at the pitching machine, buy a bat with more dice, make room for more animals, and hit again.

There are no rebirths, no trading and no equipping of animals: every animal in the stable counts. One of them is also your companion.

**What brings players back and keeps them** is in [section 14](#14-keeping-players).

## 2. Hitting

**One wide batting arena for everybody,** 60 studs between two round pillars with a baseball on top (since 2026-12-24). The ball holder comes out of the ground beside whoever steps in, wherever that is (`Plate.spot`), and the ball leaves from there. On its way it drifts to the middle of the valley, which it reaches after 500 studs, so everything farther out is the same for all. The server works the spot out from where the player says they stand, if that is within 12 studs of where it sees them. The holder is `Assets.BallHolder`; each player's device puts it up. Players pass through each other, and players inside the batting area can't see each other. Moving leaves the batting area at any stage; a ball already hit still lands and pays out. Asking to bat again before then puts the player next up, and the at-bat starts as soon as that ball has paid out. A full stable doesn't stop anyone from batting: when the new animal arrives, the weakest one is sold for its normal price (section 4).

**Walking.** Players walk at 24 studs a second, 1.5 times the Roblox default (`StarterPlayer.CharacterWalkSpeed`).

**Stepping up.** The first at-bat has a 4.9-second wind-up: camera cuts between black bars while the batter walks in and does a flourish. Hitting again without leaving takes 2.3 seconds, and so does the first hit of a player without any egg. A player who stands at the plate for 60 seconds without swinging loses the turn.

**Shift lock and first person** never turn the batter. While a player is held at the plate or in training, and while the camera is in a shot or gliding back from one, their body does not follow the camera (`steady` in `Controllers.Batter`). Walking about, shift lock works as usual.

**Power bar.** The arrow travels up and down at 0.9 bar lengths per second. The best spot is the middle. If nobody stops it for two turns (up and back down twice, about 4.4 seconds), the bat swings by itself with the arrow at the bottom, in the red: a Weak hit.

| Zone | Distance from the middle | Luck |
|---|---|---|
| Perfect | up to the bat's sweet spot (0.055 to 0.073 of the bar) | x1.5 |
| Great | up to 3 sweet spots | x1.2 |
| Good | up to 6 sweet spots | x1 |
| Weak | anything else | x1 |

Players see distances in **meters**, and one stud is shown as one meter, so no number changes. This document and the scripts go on calling them studs.

**Distance**, clamped to 5 to 870,000 studs (the end of Neptune):

```
miss     = distance from the middle / 0.5        (0 to 1)
strength = 0.15 + 0.85 * (1 - miss)^1.6
distance = reach(power) * strength * carry * companion
carry    = random, 0.9 to 1.1
```

Boosts are always shown to players as xN, never as a percentage (`NumberFormat.times`).

Players start with 10 power, which reaches 126.5 studs. `reach` is a table of power and studs, `Config.Reach`: 1,100 power gives 650 studs, 225,000 gives 2,000, 11 million 4,530, 210 million 43,700 and 55 billion 367,000. A good companion makes that about three times as far.

**Pace.** `Config.Reach` sets how long each area takes: about 1.8 hours for the Earth, 1.8 for the Moon and 3 for the planets, for a player who trains two minutes for every minute of hitting. In the simulation (30 players, the middle one, 2026-12-23 with eight animals to a section):

| Area reached | Minute | | Area reached | Minute |
|---|---|---|---|---|
| Forest | 6 | | Alien Market | 144 |
| Jungle | 18 | | Mushroom Moon | 162 |
| Savanna | 30 | | Robot Graveyard | 171 |
| Desert | 45 | | Dark Side | 178 |
| Ocean | 60 | | The Core | 186 |
| Candy Land | 69 | | Mercury | 214 |
| Volcano | 87 | | Venus | 246 |
| North Pole | 99 | | Mars | 273 |
| Landing Site | 108 | | Jupiter | 303 |
| Cheese Craters | 114 | | Saturn | 330 |
| Moon Base | 123 | | Uranus | 363 |
| Crystal Caves | 132 | | Neptune | 390 |

The simulation uses the game's own modules: average timing, half of the 2x circles clicked, one long sitting, no Robux. Players differ by a quarter either way. Real players need checking.

Power a full-strength hit needs to reach each area, with an ordinary carry:

| Area | No companion | Companion x3 | | Area | No companion | Companion x3 |
|---|---|---|---|---|---|---|
| Forest | 6.46K | 64 | | Alien Market | 554M | 32.1M |
| Jungle | 225K | 1.2K | | Mushroom Moon | 632M | 44.1M |
| Savanna | 1.36M | 6.46K | | Robot Graveyard | 720M | 61.2M |
| Desert | 6.17M | 27.5K | | Dark Side | 821M | 86.6M |
| Ocean | 11.4M | 88.1K | | The Core | 936M | 123M |
| Candy Land | 12.4M | 225K | | Mercury | 1.21B | 245M |
| Volcano | 13.5M | 440K | | Venus | 5.76B | 752M |
| North Pole | 14.7M | 797K | | Mars | 29.9B | 1.21B |
| Landing Site | 17.5M | 2.24M | | Jupiter | 183B | 1.95B |
| Cheese Craters | 44.1M | 13.2M | | Saturn | 1.12T | 3.35B |
| Moon Base | 123M | 17.5M | | Uranus | 6.85T | 5.76B |
| Crystal Caves | 348M | 23.6M | | Neptune | 41.9T | 9.87B |

**The impact frame.** The player's own hit is held for 0.5 seconds with the Wooden bat and a little longer with each better one, up to 1.2 seconds for the last bats. Celestial has the longest, 1.3 seconds, and it is never more (`impact` in `Config.Bats`): the camera cuts to the batter (from further back the better the bat, as its effects are bigger), who follows through in slow motion (`creep` in `BatPose`) while the bat's own burst flies. The ball pops a little off the bat, already the way it is going to fly, and hangs there, the screen shakes slightly, and then the ball goes. The burst is bigger the better the hit. In training, every hit of the player's own gets a lighter one of 0.18 seconds: the camera leans in slightly. It is always over before the next ball is hit, also at double speed. Players with reduced motion get no close-up, shake or flash, and no hold in training.

**Flash frame.** A hit of 85% strength or better shows one frame of black ink with speed lines (`Controllers.ImpactFrames`). The camera keeps one angle. Only the hitter sees it, and never with reduced motion. The companion's hit has a small one of its own: a shorter flash with lines in the colour of its rarity, while the ball stays on its bat for 0.25 seconds (`blow` in `Journey`).

**Events in the air.** After the bat, things happen to the ball one after the other, from a list: `Journey.events` in `Logic.Journey`. Before each one it flies for half a second, then it hangs in slow motion until the event is over. After the last one it shoots off to where it lands.

| Event | Takes | Happens |
|---|---|---|
| `companion` | 0.7 s, the hit after 0.45 | with any animal |
| `dice` | 1.5 s, and 0.13 more per die after the first, up to 2.6; 0.4 more when some are equal | with any dice |

An event that doesn't apply is skipped, so without a companion the dice roll after the first half second. The path is a formula, so everybody sees the same ball and companion; the dice, glow, slow-motion colours and luck are only for the hitter.

**Companion.** The player picks one of their animals in the Inventory. The first one they get is used right away, and once a companion is sold the strongest takes its place. Otherwise it never changes by itself: hatching a stronger one asks SWITCH or KEEP, with the two side by side (`Controllers.CompanionAsk`), once for each animal. EQUIP BEST in the Inventory does it at any time. It is already winding up with a copy of the player's bat as the ball arrives, and multiplies the distance, up to the end of Neptune. The ball then covers twice as much of its way in the half second to the dice (`BOOST` in `Journey`), with two shockwaves, sparks, a flare of its fire and a shake. The burst of its hit, the sparks and the shockwaves are twice as large as an ordinary hit's in the air (`COMPANION` in `Controllers.Effects`, the rings in `BallCharge`). Without animals there is no second hit, only the dice. The numbers are in `Config.Companions`, the rules in `Logic.Companion`, the show in `Controllers.CompanionHit`.

The distance follows from the animal's training and from nothing else, so the animal that trains better always hits farther too:

```
distance = 1.9 * training ^ 0.182        training: what it adds, 0.1 to 144
```

| Rarity | Plain | Huge | | Rarity | Plain | Huge |
|---|---|---|---|---|---|---|
| Common | x1.25 | x1.36 | | Mythical | x2.2 | x2.35 |
| Uncommon | x1.4 | x1.55 | | Divine | x2.35 | x2.6 |
| Rare | x1.6 | x1.75 | | Celestial | x2.6 | x2.8 |
| Epic | x1.8 | x2 | | Secret | x2.85 | x3.1 |
| Legendary | x2 | x2.2 | | Transcendent | x3.1 | x3.35 |

A Giant Rainbow Transcendent has the most, x4.7. Animals hatched before 2026-12-23 keep what they had, up to x6.9 (section 3).

**Luck dice.** The bat's dice are thrown on screen and slam down one by one. Every face multiplies the luck shown above them: a 2 doubles it, a 6 makes it six times as much. Dice are white cubes. **Gold dice never show a 1** and roll high numbers a little more often (2 to 6: 18, 19, 20, 21 and 22%, `GOLD` in `Logic.Dice`). They come after the white ones and throw gold sparks. **Diamond dice never show a 1 or a 2** (3 to 6: 23.5, 24.5, 25.5 and 26.5%), glitter, and come last. The die that lands shows only its front, square on. Spinning dice are 3D pictures, which look coarse; at rest, in the BAT tab and as little pictures they are drawn with plain interface shapes in the same colours and size (`makeFront` in `DiceRoll`), so they are sharp. A 6 lights up. The server rolls them with the swing; the client only shows the result.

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

**The flight camera** (`Controllers.FlightCamera`) is always right behind the ball and a little above its path, so the fire and the trail stay under it. There is no circling and only one cut: for the last 0.85 seconds or more (a fifth of a long flight, 1.3 seconds in space) it waits low on the ground where the ball comes down, looking back up at it, with a kick as it hits. The faster the ball, the farther back it is (17 to 32 studs). The lens opens with every stud until 80% of the way (`OPENS_TO`), from about 70 to 114 degrees, so the ball seems to go faster and faster. A ball to the Moon shares that opening out by flying time, not by studs, at least half of it for the Moon (`ON_MOON`): it leaves the Earth at 88 to 97 degrees, comes in over the Moon with the same, and opens evenly to about 116 until the cut to the ground. After the companion's hit it is thrown 18 degrees wider for a moment while the ball gets 7 studs farther away. The picture shakes very slightly, and streaks of air rush past (`Controllers.SpeedLines`). Where the ball hangs in the air (`Logic.Journey`) it comes in close, and moves aside just enough to show the companion. The trail of the player's own ball ends before the camera. With reduced motion it stays behind the ball to the end, with the lens at 70 degrees and no shaking or streaks.

**How fast it flies.** The farther a hit, the faster the ball: about 380 studs a second on average for 2,000 studs and 1,250 for 10,000. A ball for the Moon needs 6 seconds for the valley if it only just gets there, and 1.6 if it goes far past it (`SLOW` and `FAST` in `Logic.BallPath`).

**On screen.** While the ball flies, the distance and the section it is over count along, with the luck of the hit under the distance: the timing at first, and the dice as well once they are down. Beating your own record shows NEW BEST!

**Luck of a hit** = zone luck x dice luck, times boosts, events and admin luck. A bat's luck is in its dice, and distance doesn't add any.

**Cash of a hit** = distance / 10 x income of the egg's rarity x what its section pays x money multiplier, at least 1. Past 10,000 studs only every 45th stud counts.

## 3. Valley, eggs and animals

The Earth is a globe that looks flat. The valley goes once around the Earth in 10,000 studs: nine sections of 1,000 studs each, then the Christmas Village comes round again (9,000 to 10,000, with the North Pole's eggs). A ball that goes farther leaves for the Moon, and past its end for the planets: 25 sections in all (`Config.Zones`).

| Part | Sections | Distance |
|---|---|---|
| The Earth | Farm, Forest, Jungle, Savanna, Desert, Ocean, Candy Land, Volcano, North Pole | 0 to 10,000 |
| The Moon, 10,000 each | Landing Site, Cheese Craters, Moon Base, Crystal Caves, Alien Market, Mushroom Moon, Robot Graveyard, Dark Side, The Core | 10,000 to 100,000 |
| The planets, 65,000 of ground each and 45,000 of open space before the next | Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune | 110,000 to 870,000 |

**Asteroids.** A ball that would come down in the open space between two planets, or in the hot light at the end of the Moon's tunnel, lands on an asteroid that arrives just there as it falls. The asteroid looks like the place before it and has its eggs.

**Rarities rise along the way.** Every section has four rarities in a row, and `first` in `Config.Zones` says with which one it starts: Common up to the Savanna, Uncommon up to the Volcano, Rare up to the Moon Base, Epic up to the Robot Graveyard, Legendary up to Mercury, Mythical up to Jupiter and Divine from Saturn on. Luck can't get more out of a section than its rarest: on the Farm that is an Epic, also with a Lucky Swing.

**What a section pays** (`pays`) grows 3.3 times with every section of the Earth, but only 1.05 times on the Moon and 1.02 times along the planets (`PAYS`, `MOON_PAYS`, `PLANET_PAYS`), because out there the rarities do the rest. **`hard`** makes the three rarer ones of a section harder to get (1 on the Farm, 6,000 on the first of the Moon, 900,000 on Neptune). It follows the luck of the bats players have by then, about a sixth of the typical luck (`Dice.typical`), so that whoever keeps up finds roughly 40, 35, 20 and 5% of the four. After changing bats or prices measure it again. Training boosts don't depend on the section. Animals remember the section of their egg (`from`).

**The trips** (`Logic.Voyage`, `Controllers.SpaceTrip`). The server remembers who has seen which, for as long as they stay, and sends the trips along with the hit.

| Trip | Seconds | When | What is seen |
|---|---|---|---|
| Moon | 6 | first hit of a visit that gets to space | the ball swings round the Earth, past a satellite and an astronaut, gathers light, is slung off through the rocks, and reaches the Moon |
| Core | 6 | first time in a visit that the Moon is destroyed | out of the white light of the core, the Moon is seen from outside as it trembles and blows up; the ball shoots out of it, all seven planets lie ahead in order from Mercury on, without the Earth, and it comes down at Mercury |
| Burst | 1.35 | every other time the Moon is destroyed | the same in short |
| Hop | 1.7 | every other time to the Moon | a jump through streaks of light |

**No stage is skipped.** A ball for the planets flies over the whole valley, takes the trip to the Moon (or a hop), races over all nine Moon areas, down into the ground and into the glowing core (all goes white), and the Moon blows up behind it. Then the planets come one after another in a single flight, with wide open space between them. The planets are never entered or destroyed: that was tried on 2026-12-23 and taken back the same day, because it made them feel like separate places. The way over the Moon takes 6.4 seconds, or 4.8 before a Burst (`OVER_MOON`, `OVER_MOON_AGAIN` in `Logic.Voyage`). Without the time for the dice, a hit to Neptune takes about 26 seconds, and 36 the first time in a visit. `SpaceStage` draws the first trip, `CoreStage` the others; `Journey.space` (its `passes`), `Journey.voyage`, `Journey.world` and `Journey.stretch` say where the ball is when. What `Journey.space` gives back is kept for the flight and must not be changed.

**Leaving the Earth.** The ball flies over the whole valley and the village, then climbs while the sky darkens evenly to black and the stars come out. First, still by day, the haze closes until the ground looks just like the sky, then `Scenery.hide` puts the valley away unseen, and only then it gets dark. The ground has to be gone: haze in front of things takes its colour from a picture of the sky that is a moment old, so it would show as a blue box in front of the black. All of this is only on the screen of the player whose ball it is. After the trip the ball comes in 130 studs above the ground, glides for 1.8 seconds and falls as far as it was hit, in 1.9 to 6 seconds, while the counter runs on.

**Two worlds in space.** The Moon is one, all seven planets together the other (`Logic.Globe`), past the end of the valley and in the same spot, one shown at a time, on the player's own screen. One stud counts for 5 on the Moon, 12 on a planet and 14 in the open space between two (`EACH`, `EACH_PLANETS`, `EACH_BETWEEN`); `Globe.places` has where each section lies in studs. So a planet is 5,400 studs long, against 2,000 for an area of the Moon. The Moon lies high up, so there is room to go down: at Crystal Caves the ground sinks under a roof of rock and comes up again (`CAVE`), and from the end of the Dark Side a tunnel leads steeply down (`SHAFT`), past lava, to the glowing core (`Globe.heart`). `Globe.ground` is the height of the ground, `Globe.floor` where a ball comes to rest: on a slope there is a flat ledge for it. The planets are slightly round, not full globes: the ground of each is a wide dome (`TILT` in `Logic.Globe`: how steep it is at its ends, 0.34; 0 would be flat) that also bends down to both sides (`Globe.aside`), so it goes down behind a horizon and the next planets are not all in view. The ball, the camera and the landing follow the curve. Below the ground lies the planet's body (`body` in `SpaceScenes`): a slim capsule as long as the ground, which closes it at the ends, the sides and below, and on the near side a globe, so that a planet looks round and not like a capsule to a ball that comes (it needn't be seen whole). The far side is only the capsule, so two planets never touch (the owner's wish). The body is there long before the ground on it. The planets lie high up (`HIGH` in `Logic.Globe`), so there is room for the globes. `Controllers.SpaceScenes` builds a world in slices of 400 studs, only as far as the ball goes, and puts only the slices near the camera into the game, at most one a frame. How the areas look is in `MoonAreas` and `PlanetAreas`. Everything is built from plain parts (`SpaceMap`).

| Planet | Feel |
|---|---|
| Mercury, Mars, Saturn | clear, under a night sky with stars |
| Venus, Jupiter, Uranus, Neptune | thick coloured fog, with a dome of the same colour round the camera because the sky ignores fog; Jupiter is the gassiest |

The section where the ball stops decides the egg's theme. Luck decides its rarity. Every section has an egg for each of its four rarities, with three looks (the most common, the two after it, the rarest).

| Place in the section | Chance at luck 1 | Animals |
|---|---|---|
| Its most common rarity | the rest, shown as 1 in 3 | 3 (60, 30 and 10%) |
| the next | 1 in 25 x `hard` | 2 (70 and 30%) |
| the next | 1 in 100 x `hard` | 2 (70 and 30%) |
| its rarest | 1 in 500 x `hard` | 1 |

| Rarity | Income per second, before what the section pays | Training | Animals now |
|---|---|---|---|
| Common | 1 | x1.1 | 12 |
| Uncommon | 5 | x1.2 | 20 |
| Rare | 25 | x1.4 | 28 |
| Epic | 120 | x1.8 | 32 |
| Legendary | 600 | x2.3 | 29 |
| Mythical | 3,000 | x3.1 | 27 |
| Divine | 15,000 | x4.4 | 15 |
| Celestial | 75,000 | x6.5 | 12 |
| Secret | 400,000 | x9.9 | 9 |
| Transcendent | 2,000,000 | x15.4 | 3 |

**The next rarity always beats this one:** a plain animal earns and trains more than even a Huge one of the rarity below, whichever animal of the egg it is (`Animals_Test` checks it).

Luck multiplies every chance except that of the most common one. The rarest tiers are filled first, so high luck squeezes out the common end, which harder sections make up for.

**What hatches.** Eight animals to a section, at most: 3, 2, 2 and 1 (`LIVING` in `Config.Animals`). That is 187 of the 513. The other 326 are finished but kept for later releases: they can't be hatched and aren't in the Index. From Divine on there aren't enough, so 13 animals live in two sections.

| Section | 3 | 2 | 2 | 1 |
|---|---|---|---|---|
| Farm | Common: Chick, Duck, Cow | Uncommon: Goat, Horse | Rare: Scarecrow Crow, Queen Bee | Epic: Golden Goose |
| Forest | Common: Hedgehog, Bunny, Puppy | Uncommon: Cat, Raccoon | Rare: Fox, Owl | Epic: Red Panda |
| Jungle | Common: Frog, Monkey, Tapir | Uncommon: Temple Turtle, Crocodile | Rare: Panda, Gorilla | Epic: Tiger |
| Savanna | Common: Meerkat, Bathing Hippo, Gazelle | Uncommon: Hyena, Zebra | Rare: Cheetah, Giraffe | Epic: Pangolin Knight |
| Desert | Uncommon: Tumbleweed, Roadrunner, Oasis Camel | Rare: Boxing Kangaroo, Dust Devil | Epic: Scorpion Queen, Basket Cobra | Legendary: Lamp Djinn |
| Ocean | Uncommon: Otter, Pufferfish, Shark | Rare: Postal Pelican, Anglerfish | Epic: Chef Octopus, Captain Orca | Legendary: Lighthouse Whale |
| Candy Land | Uncommon: Chip Cookie, Lolli Ladybug, Cupcake Hermit | Rare: Gumball Machine, Sundae Monster | Epic: Gummy Worm, Pancake Pile | Legendary: Birthday Behemoth |
| Volcano | Uncommon: Geode, Cinder Imp, Fire Ferret | Rare: Lava Lamp, Furnace Beast | Epic: Salamander, Drill Mole | Legendary: Triceratops |
| North Pole | Rare: Penguin, Nutcracker, Gift Mimic | Epic: Narwhal, Frost Wisp | Legendary: Toy Train, Mammoth | Mythical: Yeti |
| Landing Site | Rare: Flag Goat, Parachute Penguin, Astro Hamster | Epic: Golf Gopher, Lunar Lobster | Legendary: Rocket Rhino, Shuttle Shark | Mythical: Crater Dragon |
| Cheese Craters | Rare: Fondue Frog, Feta Sheep, Mozzarella Moose | Epic: Pizza Turtle, Macaroni Octopus | Legendary: Parmesan Peacock, Gouda Gorilla | Mythical: Mouse King |
| Moon Base | Rare: Solar Swan, Satellite, Laser Llama | Epic: Airlock Walrus, Cyber Panther | Legendary: Mecha Ox, Reactor Rhino | Mythical: Mecha Dragon |
| Crystal Caves | Epic: Topaz Tarantula, Crystal Koi, Jade Panda | Legendary: Diamond Ram, Crystal Cobra | Mythical: Amethyst Wyvern, Crystal Golem | Divine: Pearl Dragon |
| Alien Market | Epic: Tentacle Chef, Pixel Invader, Neon Newt | Legendary: Space Pirate, Alien Queen | Mythical: Many Eyed Beast, Alien Cyclops | Divine: Thunderbird |
| Mushroom Moon | Epic: Truffle Boar, Mycelium Spider, Lantern Fox | Legendary: Shroom Shaman, Bloom Bear | Mythical: Fungus Titan, Mushroom Hydra | Divine: Qilin |
| Robot Graveyard | Epic: Crusher Croc, Clockwork Owl, Oil Octopus | Legendary: Chainsaw Shark, Mecha Titan | Mythical: Junk Hydra, Scrap Phoenix | Divine: Pegasus |
| Dark Side | Legendary: Eclipse Panther, Dream Eater, Shadow Rhino | Mythical: Void Wyvern, Umbra Kraken | Divine: Selene Stag, Eclipse Dragon | Celestial: Eclipse Wolf |
| The Core | Legendary: Starforge Golem, Core Guardian, Planet Eater | Mythical: Zodiac Centaur, Living Orrery | Divine: Lunar Phoenix, World Turtle | Celestial: Meteor Golem |
| Mercury | Legendary: Chrome Cheetah, Solar Scorpion, Mirror Mammoth | Mythical: Hermes Horse, Sun Titan | Divine: Sun Chariot, Solar Stag | Celestial: Comet Fox |
| Venus | Mythical: Cupid Swan, Acid Hydra, Venus Empress | Divine: Phoenix, Aurora Kitsune | Celestial: Moon Bunny, Supernova Phoenix | Secret: Ghost Cat |
| Mars | Mythical: Ares Lion, Mars Worm, Red Colossus | Divine: Pegasus, Solar Stag | Celestial: Pulsar Panther, Constellation Bear | Secret: Bone Dragon |
| Jupiter | Mythical: Jupiter Jellyfish, Tempest Dragon, Zeus Eagle | Divine: Thunderbird, Nebula Manta | Celestial: Galaxy Whale, Nebula Tiger | Secret: Wormhole Serpent |
| Saturn | Divine: Planet Turtle, Sun Chariot, Eclipse Dragon | Celestial: Zodiac Dragon, Star Serpent | Secret: Dark Matter Cat, Antimatter Ram | Transcendent: Cosmic Dragon |
| Uranus | Divine: Frost Phoenix, Qilin, Aurora Kitsune | Celestial: Nebula Tiger, Star Serpent | Secret: Phantom Stag, Void Raven | Transcendent: Universe Turtle |
| Neptune | Divine: Pearl Dragon, World Turtle, Nebula Manta | Celestial: Galaxy Whale, Solar Leviathan | Secret: Void Kraken, Abyss Leviathan | Transcendent: Rainbow Kraken |

**Animals from before 2026-12-23** are marked in the save (`old`) and keep the income and training they had (`Config.Before`), also those kept for later. Nobody lost one. Income also depends on the class an animal has in its line of `Config.Animals`:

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

**The hatch.** There is no side panel: everything happens at the egg. It starts small, as the section's most common one, "1 in 3", swells and pops into a larger, rarer egg, one rarity at a time, until it reaches the real one. If the animal inside is Big, Huge or Giant, the egg then keeps growing once for each of those sizes, and the number keeps growing with it: the odds of the rarity times those of the size. Last come the materials: an egg with a Silver, Gold, Diamond or Rainbow animal turns into each of them up to its own (Gold goes through Silver), with sparks and a glitter of notes, and the odds take that in too. A Rainbow egg has colours running over it. The final number, over the animal, is that of its rarity in that section (at luck 1), so a plain Common says "1 in 3" to the end. Only a special size or a mutation makes it longer; which animal of the egg it is doesn't (`Hatch.oneIn`, rounded to four digits). The popup of a rare find shows the same number. Bigger is better, so never show the odds of one part alone. What is inside was already rolled when the ball was hit. That popup names the rarity in its first line and has the number in its last, under the animal: the number is never put next to the rarity's name, because with a special size or a mutation it is longer than the rarity's own odds.

- From the ball stopping to the end it takes about 3.4 seconds for the most common egg of a section, 4.8 for its rarest and up to 6.3 if that is a Transcendent, plus 0.75 for every size above Normal and 0.8 for every material (`Logic.HatchShow`).
- The player's own hatch has a camera of its own (`Controllers.RevealCamera`). It glides for the first rarities, cuts to a new angle at every jump from the fourth on, creeps in while the egg strains, and sweeps around the animal at the end. It never gives away what is still to come.
- What is ordinary where it was found makes less of a fuss, however rare its name: `RarityRoll.grade` is the rarity, but at most Rare, Epic and Legendary for the first three of a section. The screen darkens between black bars from the third jump and light comes out of the egg from the fourth. By grade there is confetti from Legendary, a pillar of light from Divine and rainbow colours for Transcendent.
- Announced to the whole server are the rarest egg of a section, from Mythical on (so from the North Pole on), and every find of 1 in 90 million or rarer by the odds it shows, with its size and material, whatever its egg (`announceRank` and `announceOdds` in `Tuning`). It is a show of about 7 seconds (`Controllers.RareFind`): a card drops in, in a gradient of the rarity's own colour (Transcendent is pink) with the dark and light flecks of a gem, at the top of the screen, with the egg at its corner before an explosion of three layers, deep outside and bright inside, which erupt one after another when the bat hits. The egg shakes, a bat whirls in, smashes it and stays on the card as its HOMERUN! sign, and the animal jumps out in 3D and stands on the rim of a shell of pixels, never sunk into it, with a fat black outline, with paper and baseballs flying. On the card stand who hatched it and its rarity, the animal, and its odds, which count up in notes and land with a stamp. The edge of the screen flashes, and in the world a pillar of light and fireworks stand over the finder. It should not look like Christmas: no stitches, twinkling stars or golden rays. Whoever bats or has a window open sees it afterwards; after 10 seconds, or if they start during it, it is shown smaller. More finds wait in line, at most five (the least rare one goes first), and are shorter. With reduced motion nothing shakes, flies or flashes. Admins can look at it alone: TEST, RARE FIND.
- **The very first egg** of a player is at least Uncommon and its animal at least Big; anything better stays as rolled (`Logic.FirstEgg` on the server). It goes by the number of eggs ever collected, so selling doesn't bring it back, but starting over (section 14) does.

## 4. Stable and training

**Stable.** Every player gets one, around the open square behind the batting area, outside the railway: two on each side and four along the back, all facing the middle. Their places are in `StableMap`. There are eight, so a server holds 8 players; raising the server size means adding places first. Once the first animal has hatched, a square button on the right goes both ways (`buildBaseButton` in `Controllers.Stables`): BASE takes the player home, and while they are at their stable it is GO HIT, which puts them in the batting area, where the next hit starts. It is hidden during a hit, in menus and in the admins' villa.

**The lobby grows with its players.** A place without a player is covered by a snowy hill with houses and trees, behind a hedge like the one around the lobby. When a player gets the place, its hill sinks into the snow in about 2 seconds. When they leave it comes up again after 20 seconds, but only if nobody stands there. The places nearest the plate fill first, so the back row opens with the fifth player. Nobody's stable moves, and with 8 players the lobby has its full size. The way along the back row is covered too, except where it is the way to someone's stable.
- The pieces are in `Shared.Logic.LobbyMap`. `Services.Lobby` decides what is open and stops players with invisible walls; `Controllers.Lobby` draws the hills from `ReplicatedStorage.Assets.LobbyHills`. In Studio's edit view every place is open.
- `/lobby 5` in Studio shows the lobby as if five stables were taken; `/lobby 0` is back to normal.

**No carpet.** The red path and the conveyors on it were removed on 2026-12-24 (the owner's wish): players walk over the snow at their normal speed, between the light bulbs. The old parts are in `ServerStorage.RemovedRedCarpet` and can be deleted.

- Holds 10 animals at level 1, and 2 more per level, up to 40 at level 16.
- The next level costs `400 * 7^(level - 1)` cash (4.4 before 2026-12-23, which was far too cheap late in the game): 400, 2.8K, 19.6K, 137K, 960K, 6.7M, 47M, 329M, 2.3B, 16B, 113B, 791B, 5.5T, 38.8T and 271T for the last one.
- When a hit brings an animal into a full stable, the weakest one there (lowest training boost, then lowest income) is sold for its normal price, and a message says which and for how much. That can be the new animal itself, never the companion, and at most one per hit (`makeRoom` in `Logic.AtBat`).
- Pays its animals' income every second while the owner is in the game.
- An animal sells for 60 seconds of its income, from the Inventory or the Sell Animals booth.
- The animals roam the stable, and everyone can see everyone's.
- **BASE** (orange button with a house, on the right under Settings) takes the player to their own stable at once. It shows from the first hatched animal on, while they are outside their stable, not batting and have no window open.
- **Inventory** (button on the left, B, or Y on a gamepad): everything the player owns, in three tabs that work the same way: a grid, the chosen thing beside it, and a green tick on what is in use. PETS has every animal on a card in the colour of its rarity, with a silver, gold, diamond or rainbow outline if it is of that material, with its income and training boost, strongest first, choosing the companion, EQUIP BEST, selling (the next animal in line is chosen after it, `Logic.Choice`), and more room. BATS has the bat in hand with its dice, above its skins. LOOKS has the balls, titles and stables together. Skins and looks show only what the player owns, to wear or take off.
- **Sell Animals booth:** equal animals share a row, and one button sells all ordinary ones: Common and Uncommon animals of Normal size without a mutation.
- **Fusion Machine** (since 2026-12-24): the giant machine in the middle of the lobby, right of the group crate as seen from above, and it faces the spawn. It stands at `at` in `Shared.Logic.Fusion`; move the model and that value together. Three animals from the same area become one at random, from that area too. Fusing is only there, no longer in the Inventory, and it is free.
  - **How it looks:** a ballpark built from the map's bricks (material variants `Studs` and `Inlet`) in blue and white: three see-through tanks of gold light, the middle one taller, with dark pixel bats with glowing bolts as posts and a white band with red stitches above each; a clay floor with chalk lines, and a console. The pad with batter's boxes that lay in front is gone (the owner's wish of 2026-12-25, kept as `ServerStorage.RemovedLobbyParts.FusionPad`): the base where the path ends is there instead. On top a scoreboard with the name, stadium lights and a pixel ball before two crossed golden pixel bats with pixel flames. The bats were designed in Blender (`tools/fusion_bats/bats.py`) at the pixel size of the players' bats and built again in Studio as unions, one for each colour, so nothing had to be uploaded; the originals and the ball are in `ServerStorage.FusionBats`. A small copy of ball and bats, `ReplicatedStorage.Assets.FusionBadge`, is the picture in the window's header.
  - **Stepping on the base at the end of the path opens the window** (`PAD` and `PAD_WIDE` in `Controllers.FusionMachine`), without a key. Once closed it stays closed until the player steps off and on again.
  - **The window** (`Controllers.FusionWindow`, what it does is in `FusionMachine`) follows the owner's inspiration picture: three places at the top, pipes from them into a tank that fills up, one big button, and the animals in a row below. At the right is every animal that can come out, on a card in the colour of its rarity with its chance; the rarer ones have a yellow outline. The owner turned down looks that were Christmassy, like a circus, smooth sci-fi, like a jungle, or purple. Neon shows lighter than its colour, so those parts are a darker gold.
  - **Animals in the tanks:** every animal that is picked floats up and down in its own tank, and in its place in the window. They stay when the window is closed and are taken out again by walking away. While it fuses everything spins faster and light climbs the tanks; then the new animal floats in the middle tank for 8 seconds. Only the player who fuses sees this. `Controllers.FusionMachine` needs `Liquid` (`Body` and `Light` for each `Tank`), `Bubbles` (the baseballs) and `Heart`. Six earlier looks are in `ServerStorage` (`RemovedFusionMachine` and `2` to `6`) and can be deleted.
  - **What comes out:** one of the three, picked at random, decides the rarity, and it goes one step up in 30% of cases from the area's most common rarity, 20% from its second and 10% from its third (`up` in `Shared.Logic.Fusion`). In the simulation fusing at every chance then leaves the pace as it is; 60/45/30 made the game about 4% shorter. The fourth is the area's best, so it stays. Which animal of that rarity it is follows the odds of its egg.
  - **Size and mutation are a bonus:** rolled with an egg's chances, but never worse than what one of the three has, picked at random. Three Gold ones always give at least Gold.
  - The window shows the chance of every animal, size and mutation before anything is fused, and the roll draws from those same lists. Keep that: cash is sold for Robux, so no chance may be hidden.
  - Animals from before 2026-12-23 (`old`) can't be fused, because they earn by other rules and would lose by it. They aren't shown.
  - AUTO PICK takes the three weakest ordinary animals of one area, never the companion. Fusing the companion or anything with a special size or mutation asks SURE? first; a fused companion lives on in the new animal.
  - A new species counts for the Index, like a hatched one. The server decides everything and checks that the player is within 40 studs.
- **Giant Egg gate** (since 2026-12-24): the way into the boss arena, in the alcove at the right of the lobby, where the hedge, the ground and the invisible walls go out to X = 110. It faces the square. A ballpark gate with red and white columns, and the Giant Egg in a nest on top with its gloves on the sign. While the boss is away its eyes are shut, teeth close the doorway and the sign counts down. When it comes the eyes and the doorway open, the fires burn and a light stands over it. The model is `StartingArea.BossPortal`; `Controllers.Boss` finds `Swirl` (the doorway), `Under` (the second line of the sign), `Tooth`, `Lid`, `Lava` and `Beam` by name, so those must stay. Players come back at `lobby` in `Shared.Logic.Boss`. The How to Play board stands between the arena and the Bat Shop, turned to the spawn.
- Selling anything else asks SURE? first, in both places.

**Pitching machine.** Training runs along a lane across the front of the stable. Seen from the front, the machine is at the left end, the blue pad for the batter at the right end, and the upgrade sign behind the machine by the fence. Stepping on the pad puts the player in a fixed batting position; moving leaves it. Only the owner can train there.

- Training runs by itself: a ball comes every second (`pitchEvery` in `Tuning`), the batter hits every one, and every one pays the full rate. There is nothing to time, so AFK training is possible on purpose.
- Each ball arrives at a different spot, anywhere the bat can reach and a stretch further round than the last. The batter has a swing of its own for this (`drill` in `BatPose`), 0.24 seconds to the ball with a slow wind-up and a whip of the last 0.075, or shorter when the machine is fast. The bat rests over one shoulder and swings from there, forehand or backhand; afterwards it rests on the side the ball was on. Hips and chest turn together, never more than 26 degrees apart, and the arms and legs follow by inverse kinematics (`BatRig`).
- **2x circle.** Every 5 seconds a circle pops up somewhere on the screen for 4 seconds, with a ring closing in on it. Click or tap it, or press L1 on a gamepad, and the machine throws twice as fast for 2 seconds. A faint golden aura, which the player still shows through, covers their body for as long as that lasts, on their own screen only. It ends early if they walk away from the machine. Clicking every circle earns about 40% more than AFK. The numbers are `boostGap`, `boostShown`, `boostLasts` and `boostSpeed` in `Tuning`.
- The swing at the plate is chosen in `fullSwing` of `Controllers.BatMotion`; a new one for a bat is made in `BatPose`. It has to meet the ball where the current one does, because training balls are aimed from the same spot.
- Roblox disconnects players after 20 idle minutes, and a game can't stop that. So after 17.5 idle minutes (`afkMove` in `Tuning`) the player is told and moved to another server of the game, where the idle time starts over. Their save goes with them, and if they were training they are put back on their own pad and train on. It retries until it works; if public servers keep refusing, they get a new server of their own, and players in a private server go back to it. Each move counts as a new visit, so playtime rewards start over, and admin luck is lost. `Services.Afk` and `Controllers.Afk`; `/afk` in Studio moves the player at once.
- Full rate, per half second = `(floor(1.45^(level - 1)) + level - 1) * (1 + boosts of all animals in the stable)`, rounded. A ball pays twice that; parts of a power are carried over to the next ball.
- 45 levels. Up to 20 the next one costs `150 * 3.4^(level - 1)` cash, bought on the sign beside the machine. After that steps are smaller and closer together: 1.22 times the power and 1.66 times the price each.
- The machine changes its look every 4 levels, up to level 17.

## 5. Bats and economy

Thirty bats are bought with cash at the Bat Shop booth. Each looks better, rolls better luck dice, has a slightly larger Perfect zone and holds its impact frame longer. The shop window draws the dice of every bat and opens at the one in hand. The stall itself shows no bats for sale, only a wooden box of old ones and decorations.

| Bat | Price | White | Gold | Diamond | Dice luck |
|---|---|---|---|---|---|
| Wooden | free | 1 | - | - | x1 to x6 |
| Bamboo | 1.5K | 2 | - | - | x2 to x72 |
| Maple | 2.5K | 3 | - | - | x3 to x648 |
| Bone | 11K | 2 | 1 | - | x4 to x648 |
| Fiberglass | 47K | 3 | 1 | - | x6 to x5,184 |
| Aluminum | 250K | 2 | 2 | - | x8 to x5,184 |
| Bronze | 1M | 3 | 2 | - | x12 to x38,880 |
| Carbon | 4.5M | 2 | 3 | - | x24 to x38,880 |
| Winter | 14M | 1 | 4 | - | x64 to x38,880 |
| Candy | 35M | - | 5 | - | x160 to x38,880 |
| Golden | 90M | 1 | 5 | - | x160 to x279,936 |
| Inferno | 300M | - | 6 | - | x384 to x279,936 |
| Thunder | 850M | 1 | 6 | - | x384 to x1.95M |
| Moon | 4B | - | 7 | - | x896 to x1.95M |
| Samurai | 13B | 1 | 7 | - | x896 to x13.43M |
| Neon | 42B | - | 8 | - | x2,048 to x13.43M |
| Crystal | 120B | - | 7 | 1 | x2,688 to x13.43M |
| Toxic | 280B | - | 6 | 2 | x3,456 to x13.43M |
| Phantom | 700B | - | 5 | 3 | x4,320 to x13.43M |
| Core | 1.6T | - | 4 | 4 | x5,184 to x13.43M |
| Solar | 4.8T | - | 3 | 5 | x9,720 to x13.43M |
| Wizard | 8.5T | - | 2 | 6 | x17,496 to x13.43M |
| Meteor | 14T | - | 1 | 7 | x30,618 to x13.43M |
| Cyclone | 22T | - | - | 8 | x52,488 to x13.43M |
| Ring | 34T | 1 | - | 8 | x52,488 to x90.69M |
| Time | 55T | - | 1 | 8 | x104,976 to x90.69M |
| Phoenix | 90T | - | - | 9 | x177,147 to x90.69M |
| Void | 140T | 1 | - | 9 | x177,147 to x604.66M |
| Galaxy | 220T | - | 1 | 9 | x354,294 to x604.66M |
| Celestial | 340T | - | - | 10 | x590,490 to x604.66M |

**Every bat is one step better than the last:** one more white die, a white one that turns gold, or a gold one that turns diamond. On the Earth most steps bring dice; in space most only make them finer, so ten sixes can't come up before Neptune. There are never jumps (`Shop_Test` checks it), so a new bat can only go at the end, or needs all the dice above it moved. **The owner wants to see ideas for new bats before any is made.**

**Bats last to the end of the planets.** In the simulation they came after 6, 9, 12, 18, 27, 37, 49, 57, 64, 73, 87, 94, 102, 112 (as the Moon starts), 118, 139, 160, 186, 190, 228 (Solar, as the planets start), 255, 273, 295, 321, 337, 360, 388, 411 and 435 minutes (Celestial, after Neptune is reached). The stable earns only 10% while away, so a lump of cash doesn't pay for several. Bats can be bought in any order.

**Players from before the thirty bats** (saves before version 5, `Logic.OldBats`) get the bat in the same place of today's list with all before it, and their cash, with what waits from being away, is cut to the price of the next one. Power from before version 4 is changed to what hits as far as it did (`Logic.OldPower`), and again for saves before version 6, because space now takes more power (`Logic.OldReach`).

**Cash comes from** hits, stable income, selling animals, rewards and Robux packs. **It is spent on** bats, machine levels and stable levels. The 2x Money pass doubles hits, stable income and what the stable earns while away, not sales or rewards.

**Limit.** Cash and power both stop at 10^300 (`most` in `Tuning`). Amounts are shortened with K, M, B, T, Qa, Qi, S, Sv, O, N, Dc (10^33), Udc, Ddc and so on, through Svqt (10^174), up to Nng (10^300). A number keeps about 15 digits, so adding something far smaller than that to a huge amount changes nothing. The Top Power and Top Money stores hold values above 10^15 as an exponent; only read them through `Leaderboards.unpack`.

**Bat skins.** A skin is paint: the bat keeps its own shape and only its colours and pattern change. Every skin fits every bat, one is worn at a time, and everyone sees it. The Inventory is where a player changes between the ones they own, from anywhere. The SKINS tab of the Bat Shop shows every skin, their own first, and is where they are bought. A new one is put on straight away.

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

Since 2026-12-23 all 30 bats are cube models like the animals. A bat (`ReplicatedStorage.Assets.Bats`) is an invisible `Grip`, `Barrel` and `Tip`, which hold its ribbon, sparks and light, and one to four meshes welded to the grip. All bats share one colour sheet. A skin is a painted copy of that sheet (`sheet` in `Config.Skins`): `BatSkins.dress` swaps it and gives the glowing cubes, sparks, light and ribbon the skin's `trail` colours. Meshes are never swapped, so every bat keeps its unique design, and its own hit effect. The bats before that are in `ServerStorage.OldBatModels`.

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

**Stable skins** (kind `Stable` in `Config.Looks`) change the building, the fence and the ground colours of the player's stable, and nothing else. Everyone sees them. Three are sold only for Robux, in the STABLES part of the Shop; the other seven are in the season pass, mostly in the paid lane. The LOOKS tab of the Inventory shows the ones the player owns and is where they are changed. A new one is used straight away, and the plain Little Barn can always be put back.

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

- **EXP** (`points` in the code) comes only from quests. Everyone starts at tier 1, so its reward can be claimed right away. Tiers 2 to 5 cost 5 EXP each, then 8, 11, 14, 17 and 20 for each next five: 370 in total.
- **Quests** are the same for everyone and pay by themselves: 1 hourly (2 EXP), 3 daily (3 each, new at 00:00 UTC), 3 weekly (15 each, new on Monday) and 5 for the whole season (8 each, done once). The window has a tab each for DAILY (with the hourly one), WEEKLY and SEASON, which also say how many are done. They ask for hits, Perfect hits, rarities, sizes, mutations, 2x circles or sales, or two of those at once. Standing at the pitching machine alone never counts, and nothing depends on distance or cash. Every daily, weekly and season quest together reaches tier 30 in about 21 days.
- **Adding quests while a season runs:** progress is saved by a quest's place in its hour, day or week, so a changed list could pay twice. Give new ones a `from`: a Monday after the update. The ones added in December start on 28 December 2026. Never reorder a season's own quests.
- **Rewards:** boosts, cash and looks, no spins. Cash is what the player's own stable makes in 3 to 13 minutes, without a running cash boost (twice that in the paid lane), with a small minimum per tier. The best rewards are in the paid lane.
- **Boosts** (`Logic.Boosts`): 2x Luck, 2x Training (twice the power gained from training, not twice the power a player has; `Power` in the code) or 2x Cash, for 10 minutes in the free lane and 20 or 30 in the paid one. They start when claimed. The same kind adds time and never gets stronger; different kinds run together. Time only passes while the player is in the game, and is saved. The screen counts them down among the timers.
- **Tiers for Robux:** 1 for 49 or 5 for 199. They keep the progress towards the next tier, and aren't offered when fewer tiers are left. Bought tiers that can't be used count for the next season.
- **The paid lane** costs 399 Robux and is bought again each season. Buying it late opens every tier already reached. It is a developer product, because a game pass would last forever. A payment that can't be used yet counts for the next season.
- **At the end of a season,** rewards that were reached but not claimed are given automatically, and EXP starts over.
- **A new season** is a new line in `seasons`, with an ID never used before, and new rewards in the lanes.

The HUD windows come from the UIverse kits, connected to this game's own server code and restyled (`DESIGN.md`).

**One Gifts button.** Daily, playtime, the wheel and the group reward are tabs of one window. The button counts what is ready to take and opens the tab that has it; with nothing ready it shows the time until the next gift. On the right, one banner at a time offers the Lucky Swing, x2 Money or x2 Luck and changes every 8 seconds, but not under a pointer.

**Cash rewards grow with the player.** Daily, playtime, wheel, group and code cash is worth some minutes of what the player's own stable makes, without a running boost, and has a small minimum (`Seconds` and `Cash` in `Config.Hud`, worked out in `Logic.Worth`, as in the season pass). The windows show the player's own amounts. Cash packs for Robux are fixed.

- **Daily:** seven days, then it starts over: 2 minutes of cash, 1 spin, 4 minutes, 2 spins, 8 minutes, 3 spins, 20 minutes. The pictures of the slots here and in Playtime are set in `StarterGui.MainHUD`: change them along with the rewards in `Config.Hud`.
- **Playtime**, counted per visit: 5 min gives 1 minute of cash, 15 min 2 minutes, 30 min 1 spin, 60 min 4 minutes, 90 min 2 spins, 120 min 6 minutes, 180 min 10 minutes.
- **Lucky wheel:** the Black Hole bat skin 1%, 30 minutes of cash 4%, 10 minutes 10%, 3 minutes 20%, 1 minute 22%, 30 seconds 23%, twice the power from training for 5 minutes 10%, twice the cash for 5 minutes 10% (the same boosts as in the season pass, which add up in time). Who has the skin already gets 30 minutes of cash for its slice instead, and sees that in the shop. New players start with 1 spin, and everyone gets a free one every 6 hours, saved with the player (`hud.spinNext`): the time also runs while they are away, but only one spin waits for them. Every slice shows its real chance (`Weight`), but the small ones are drawn wider than that (`Wide`), so that their prize can be seen, and a rarer one is always slimmer (`Logic.Wheel`); the wheel and the shop read odds and amounts from `Config.Hud.Wheel`. The wheel itself is a picture drawn for these widths: after changing one, draw a new one with `tools/draw_wheel.py`, whose top says what else to do. A test fails until that is done.
- **Codes:** one use per player, typed in at the end of the Shop. They are kept only on the server, in `CODES` at the top of `Services.Rewards`. Never copy them into this repo or a shared module.
- **Group reward:** 10 minutes of cash and 3 spins, once, for members of Eggsplosions Group. Players who aren't in it get Roblox's join prompt and the reward right after joining; a join request that has to be accepted gets a message to come back later. The server checks membership itself. The window and the chest name two steps, 1. LIKE the game, 2. JOIN the group, but only the second one is checked: a game can't see who liked it, and posts on the developer forum say that rewarding likes is against Roblox's rules. **The crate of baseballs** in the lobby (`StartingArea.GroupChest`, `Controllers.GroupChest`), left of the way from the spawn to the stables, leads to the same reward: stepping into the clay ring around it opens the group window at once, while the balls around the ring turn golden, one after the other, and three fast balls race around it. Once the reward is taken the ring stays golden. A wooden crate that overflows with large baseballs and gold coins, down its front and onto the ground, with crossed bats and a big ball on it and a baseball in the shape of an egg turning above. The lid flies open for who comes near and sinks onto the heap (`LidRest`) once they have taken the reward.
- **Top Power and Top Money boards:** the five best players of the whole game, on one giant scoreboard above the Bat Shop, 63 studs wide and 44 high, turned towards the spawn (the owner wants the boards comically large, with names that can be read from there). The two take turns, 8 seconds each (`TURN` in `Services.Leaderboards`), because side by side they were too narrow for the names. Five rows, each with the avatar, the name and the number. Text there is drawn at 15 pixels per stud: Roblox stops scaled text at 100 pixels, so a finer screen makes it smaller. The Top Donators board has five rows too, with the number under the name. Players in the server are up to date within 5 seconds; everybody else is stored and read every 2 minutes. The player list shows cash and power too, as text from `NumberFormat.short`: Roblox shortens numbers itself and stops at B, so 7T showed as 7000B. The exact cash is `ExactCash` in the player, which the cash counter reads. Text may not be ranked by size in the player list; the boards are. In Studio the boards only show players who are there.
- **Top Donators board:** Robux donations in eight tiers, ranked E to SSS. It hangs above Sell Animals, 48 studs high, is drawn by `Services.Donations` and shows the first five by their display names, never the names people sign in with. The avatar of the best donator dances on the stage beside it (`StartingArea.DonorStage`, built by `Services.Donations`, which looks for a new one every minute); without any donator the stage says "Will it be you?". The button to donate is in front of the stage and opens the window at once, without holding it. The window (`Controllers.Donate`, its looks in `DonateWindow`) has all eight amounts on bright cards without scrolling, each with the show it sets off, the best donator, and the player's own place with how much is missing to the next one. A tag marks the smallest amount that brings a better place. It says only what is true: no fake discounts and no countdowns.
- **Donation shows,** seen by the whole server and bigger with the amount: every donation drops a crate by parachute with the donor's picture, 500 Robux adds a blimp and confetti, 1,000 a rocket and fireworks, 10,000 a falling meteor. They happen around the part `Ground` in the board's model, because the board itself hangs over a shop.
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
| Buttons around the screen | click | D-pad towards them, then A; B lets go | tap |
| Sound sliders | drag | left and right on the bar, A mutes | drag |
| Roles panel, if allowed | H | D-pad to its button | its button |

- The look and the feel of the interface are in `DESIGN.md`, who it is for in `PRODUCT.md`. `Controllers.Ui` draws it, `Shared.Juice` makes every button lift, squash, spring and spark, and `Controllers.Timers` holds the text lines in the bottom right corner: events, boosts, the server's goal and friends. On a phone they stand on the left of the jump button, wherever Roblox puts it. A button with the attribute `Tempt` hops: use it only for something that can be taken or afforded now.
- The two slots at the bottom show the bat in hand with its dice and the companion with its distance. The dice are drawn, not written. Pressing a slot opens that tab of the inventory. BAT shows the bat with its dice and the luck they give, above its skins. Dice can't be upgraded by themselves: better bats have better dice.
- One window is open at a time. While one is open nothing counts as a swing and the HUD's buttons are hidden, and while batting the menus step aside. Screens shorter than 500 pixels (phones) get a tighter layout that keeps the thumbstick and jump button free.
- **Windows since 2026-12-26.** `Logic.WindowFit` alone decides how large a window is, from the size of the screen, so none has a size of its own for phones. `Controllers.Menus` blurs and darkens the world behind every window listed in `CALM`, and lets it grow in. It also hides the power and cash while a window would lie on their numbers.
  - Daily, Playtime, Wheel and Group are all 740 x 564, with their row of buttons beside them.
  - The Shop has the tabs SPINS, PASSES, STABLES, MONEY and CODES (`Controllers.ShopTabs`). A tab scrolls to its part, and the tab of the part in view is green.
  - The Inventory shows free places as dark tiles, 24 at most, and an animal's cash, training and distance as three bars.
  - On a narrow screen such as a tablet the guide's box moves left, so it doesn't lie on the offer.
  - `MainHUD` reaches the player later than the controllers start. A controller that needs it at the start waits for it in a thread of its own: an error there stops every controller after it.
- **Consoles and controllers** (`Controllers.Gamepad`). A and B are Cross and Circle on a PlayStation.
  - In an open window a button is always selected. When its list is drawn anew, the button now in that place is.
  - Never write the name of a controller's button: `Ui.key` and `Ui.glyph` give the name and picture for the controller in hand.
  - Anything that is dragged or only reacts to a pointer needs a way with a controller too.
  - On a television (`Shared.Tv`) 4.5% of the screen stays free at every side and everything is a little larger. Roblox's chat window is off there, as Roblox asks for consoles.
  - Studio's device simulator has a PS5: it shows PlayStation buttons and the television layout.
- **Phones.** Four rules, all found broken on 2026-12-23:
  - A window's frame has no `ZIndex` of its own. Our screens draw by `ZIndex` alone, so a frame at 2 lies in front of its own buttons at 1 and swallows every tap, although nothing is seen of it.
  - A screen that holds a high window tells `Ui.screen` its height and width, so all of the window fits on a phone.
  - Bars, fades, vignettes and flashes go in `Ui.cover`, which reaches past the notch. `IgnoreGuiInset` doesn't: it left stripes at both sides. Nothing to press or read goes in there.
  - Things measured in pixels outside `Ui.screen` are multiplied by `Ui.small()`.
- Roblox's thumbstick and jump button are put behind all of the game's screens (`Controllers.Menus`), and the jump button is hidden while batting.
- `Controllers.CameraDirector` fits every shot to the screen: on a wide phone a wide lens opens no further to the sides than on a computer, on a narrow tablet it opens a little more.

- Little arcs of lightning crackle over every pitching machine, more with each ball, and a yellow storm on the player's own at double speed (`Controllers.MachineSparks`).
- Every message to players uses one banner at the top of the screen, in front of all windows but always under the goal, never over it (`Shared.TopRow` says how much of the top is taken; the show of a rare find counts too): red when something is refused, green when it worked. Client code calls `Ui.toast(text, bad)`; the kits fire `MainHUD.ShowToast`.
- Spending cash makes no sound of its own; only gains do.
- Colourful, vibrant and Christmas-themed: snow, lights and pines around the home square, which is called Christmas Village. Every valley section has its own theme and ground, so sections are easy to tell apart.
- The hills around Christmas Village carry 26 little snowy houses with lit windows, fairy lights and smoking chimneys, plus Santa's workshop and the igloo; two hill sections on each side are turned to close off the back. The houses are in `Surroundings.VillageHouses` and have no collision. The lobby from before it was made smaller is in `ServerStorage.LobbyBackup2`.
- The space around the spawn stays plain, so a new player sees the arena and the field first. Decorations belong around the square and on the hills. What was cleared away is in `ServerStorage.SpawnDecorRemoved`.
- Santa's sleigh flies a lap around the lobby every 32 seconds, and five little trains share one closed railway, a loop around the middle of the lobby with a station in each of its four corners. `Controllers.Rides` moves them on each player's device. They have no collision, so they never block anyone. Two are passenger trains (red, and a blue streamliner) with some windows lit and some dark, one carries coal, one carries logs, a tank and parcels, and one is made of candy. Every stop has a tiny station with tiny people, who stroll along the platform, go in and out of the station house (`Shared.Logic.StationWalk`), and stop to hop while a train is there. Each train waits 5 seconds at every station, at its own moment. There are no tunnels: players walk over the rails. The line itself is in `Shared.Logic.RailRoute`; if a stop changes, the rails and stations must be laid again and `RailRoute_Test` must still pass, which also checks that trains never meet.
- The hills, stalls and board frames are built from Stud Pack V1 (Creator Store 128071741625902, by Gaelrivera135); its stud materials are in `MaterialService.StudPack`. Every hill is a cliff in its section's rock colour (chocolate in Candy Land, lava cracks in Volcano, ice at the North Pole) under an overhanging top, with snow along the edge except in Volcano. The stalls have candy-striped awnings, red for bats and green for selling, with snow and lights. The old hills and stalls are in `ServerStorage.MapBackup`.
- Each section's 200 studs of hills and scenery are repeated five times, every second one turned around (`Farm`, `Farm2` to `Farm5`, and so on). Every stretch is in two parts: its large shapes in `Decor`, and what is small (animals, presents, ornaments, parts under about 4 studs) in `DecorDetails`. `Controllers.Scenery` shows the first up to 900 studs from the camera (the denser haze before 2026-12-25 hid everything there; the thinner one no longer does), and the second up to 500, and adds no small things while the camera is faster than 1,100 studs a second. That is about 4,800 parts at a time instead of 16,400. Scenery under 8 studs casts no shadow. After changing a section's first stretch, its copies have to be made again, in both folders.
- **Light of the place** (since 2026-12-25): ClockTime 15.7, Brightness 2, Ambient 171, 179, 214, OutdoorAmbient 176, 191, 230, Atmosphere density 0.2 with haze 10, ColorCorrection contrast 0.07 and saturation 0.12. Before: 14, 2.35, 150, 146, 172, 168, 166, 190, density 0.5, contrast 0.08, saturation 0.24. All but the last two are also in `base` of `Shared.Logic.CottageMoods`.
- Fog hides the end of the valley. The old space stretch, its floor and end wall are in `ServerStorage.SpaceBackup`. The current section's name is at the top of the screen (hidden while a window is open), and distance is shown while the ball flies.
- **The lobby's plan** (since 2026-12-24, from the owner's sketch; seen from above with the field at the top). Top: the batting arena in the middle, Sell Animals at the left with the Top Donators above it, the Bat Shop at the right with Top Power and Top Money above it, and the Giant Egg gate at the far right. Middle: the spawn (Z = 33), then home plate, from which thin clay base paths, each with one unbroken white line down its middle, lead to three bases: at the group crate on the left, before the Fusion Machine on the right (X = 17, Z = 57; stepping on it opens the machine), and straight ahead at the Christmas tree, 46 studs high (Z = 95). Two more run from the sides of the spawn to a base before Sell Animals and one before the Bat Shop; they lie so low that the rails cross on top of them. All of them are the same clay (214, 108, 44, studs). The podium of the best donator (`DonorStage`, with the donate prompt) is between Sell Animals and the arena, where HOW TO PLAY is on the other side. The railway runs around the square (X = ±32, 12 studs from the stables). Outside the railway: the eight stables, then hills and houses. Nothing should stand before anything else, and the square stays open.
- What the new plan took away is in `ServerStorage.RemovedLobbyParts`: the SHOP and LEADERBOARD signs, the striped posts, the old paths, chest, rails, tunnels and fifth station, and some canes and trees; also earlier looks of the paths (`ClayPaths`), the crate, the boards (`BoardLooks`), the donation window and the Fusion Machine's bats and ball. The whole lobby and the scripts from before are in `ServerStorage.LobbyBackup_2026_12_24`. Both can be deleted once the new lobby stays.
- The middle of the arena is at the world origin. Balls fly toward -Z; the side stables start at Z = 36, the back row's fronts are at Z = 128 and the lobby ends at Z = 178.
- Fire is cartoon-style but layered: a soft glow, curved flames that run from a pale hot core to a deep edge in the player's own fire colour, then licks of flame, embers and a little smoke streaming off the back. It follows the ball: longer the faster it goes, held as it is while the ball hangs in the air, with small bursts now and then. The trails (`Controllers.Streak`) are drawn along where the ball has been (`Flight.past`), not with Roblox trails, which fade with time: so they always end at the ball and keep their shape while it hangs. Everything about a ball reads `Flight.clock`, the same time for a whole frame; `os.clock` puts effects a few studs off a fast ball. It must never cover the ball, also seen from behind. Landings throw chunks of earth and leave a crater, which goes when that player hits their next ball, or after 25 seconds.
- Since 2026-12-23 all 513 animals and all 75 egg looks (all are in use) are **cube models**: little cubes, bigger heads, big square eyes with a white shine, and on almost every animal one baseball or egg thing (cap, eggshell hat, ball stitching, bat, glove, ball, spotted egg). The eggs keep the ideas and colours they had. They are low poly, in one to six meshes each.
- Since 2026-12-24 the 187 animals that hatch and all 75 egg looks are **detailed cube models**: the same designs in cubes about half as big, with stripes, spots and drawn fur, feathers, scales or straw, so an animal can still be told when it is Gold or Rainbow. An animal has about 2,100 triangles (at most 4,000), an egg about 5,200 (at most 12,700; only one stands per hit). The other 326 animals still have the plain ones: an animal has to get a detailed model before it is made to hatch. The models that were replaced are in `ServerStorage.OldCubeModels`.
- A detailed model names its colour sheet in its `Sheet` attribute; the sheets, 16 models to each and one for every mutation, are in `Config.CubeSheets`. The plain animals share one sheet. Silver, Gold, Diamond and Rainbow only swap the sheet; eyes keep their colours. Mutated sheets are loaded when a hatch needs them, not at the start. The detailed models are drawn by `hd/make.py` and packed for upload by `hd/pack.py` in the `animal-voxels` folder.
- Effects are built from parts by code (`Flames`). The older block bodies (`AnimalBodies`, and the shapes in `EggFactory`) are still there: an animal or egg without a cube model gets one of those. Deleting `ReplicatedStorage.Assets.Animals` or `.Eggs` brings all the old ones back.
- The 90 floating eggs (`FloatingEgg`) and 180 animal statues (`Animal`) along the fields, in `Worlds.StarterField.DecorDetails`, are placed copies of the cube models, not built by the factories: a changed model has to be placed there again. That took them from 8,900 parts to 330. One of each old one is kept in `ServerStorage.OldFieldModels`. They only show animals that hatch in that section: 60 were swapped for that on 2026-12-23.
- The scenery is cube models too since 2026-12-23: trees, rocks, cacti, corals, candy, snowmen, presents, candy canes, barns, temples, pyramids, volcanoes, lighthouses, workshops and the rest, in the valley, the lobby and around it. One of each is in `ServerStorage.CubeProps`; what stands in the world are placed copies at the sizes and places of the old ones, one to four meshes each. The hills and the stud trees, bushes and rocks were already in the style. The light bulbs are cubes. Not remade: the trains, Santa's sleigh, the stalls, the stables and the places in space. Everything that was replaced is in `ServerStorage.OldScenery` (about 20,000 instances, which make the place file larger; it can be deleted once the new look stays).
- The cube bats and scenery are drawn by scripts outside Studio (`bats.py`, `props.py`, baked by `batbake.py` and `propbake.py` in the `animal-voxels` folder). Each set shares one colour sheet. Imported meshes arrive turned 180 degrees around Y.
- Every animal has a body and pose of its own, so it can be told by its outline alone, and no two are the same animal in other colours. Divine ones have one large radiant feature, Celestial ones floating planets and stars, Secret ones are dark or ghostly with a broken outline, and Transcendent ones are the grandest. Limits at Normal size (blocks, longest side): up to Legendary 70 and 8.3 studs; Mythical 70 and 8; Divine, Celestial and Secret 85 and 9; Transcendent 100 and 10. `AnimalBodies_Test` checks them.
- The training camera stands out in the square, behind the batter's left shoulder and about 15 studs away, so all of the batter, the machine and their stable are in view (`EYE` and `TARGET` in `Controllers.Trainer`).
- Every bat has its own hit effect, shown in the impact frame and on every hit in training: Wooden (a slam of wind), Maple (the same with a few red, orange and yellow maple leaves), Aluminum (cans and pipes knocked flying), Carbon (black rocks with glowing cracks, streaks of lava and glowing shockwaves; no round pieces). Candy (a pink blast with a mint-striped shockwave, lollipops, mints, wrapped sweets and sprinkles), Golden (three golden shockwaves and beams of light, with a shower of coins and gems), Crystal (a crown of shiny crystals shooting out of the ball, with a rainbow ring, beams in all colours, diamond-shaped flashes and gleaming shards). Inferno (a whirlwind of fire around the ball's way, yellow at the root, over cracked ground, with sparks from white hot to barely glowing), Galaxy (space bends: rippling rings, light dragged in and flung out again, a spiral of stars and a glass lens behind the ball; in training a small galaxy with planets around it), Celestial (golden rings turn around the ball, with swords of light coming down around it). In training Wooden, Maple and Crystal are kept small. Training uses fewer pieces than the plate, and fewer still when hits come fast. They are in `LOOKS` of `Controllers.HitFx`.
- Every hit begins with a slam in the bat's colours (`slam`): a solid blast right behind the ball, there and gone at once. In training it is smaller, and the bats up to Bronze and Winter go without. At the plate a thick shockwave follows, slabs of ground are thrown up too, a hit of 85% or better gets its flash frame (section 2), and a second blow follows as the ball leaves. Carbon, Golden, Crystal, Inferno and Celestial go without the glow around the ball and the second blow, because every one of them ends in its own way. The burst explodes faster than life and only then hangs in slow motion (`clock`).
- A hit at the plate adds the bat's finisher, scaled by how good the hit is. **What a hit is known by is never a flat picture or icon, but solid things that stand, turn, fall and break in the world around the ball** (the owner's wish of 2026-12-23). Small flat accents, such as sparkles and the edges of the screen, are fine and cheaper. The bats' own models have no part in this. From worst to best: Wooden (a white shockwave and two or three pieces of wood, plain on purpose), Bamboo (stalks shoot out of the ground), Maple (only maple leaves that burst off the ball and flutter down; no tree and no tornado), Bone (the skeleton of a T-Rex lunges), Fiberglass (a short, wide double spring bounces among whipping rods), Aluminum (three giant cans are knocked flying, with only a few sparks), Bronze (a log swings into a giant gong), Carbon (cracks, black rock and two jets of lava), Winter (snowmen, a rolling snowball that breaks on ice, flat snowflakes with bold arms), Candy (fountains of peppermints and lollipops, ribbons of candy that wind into the sky, rolling doughnuts, hammering canes), Golden (a treasure chest bursts open, coins roll out), Inferno (a whirlwind of fire, horns of magma), Thunder (a storm that ends in one great bolt), Moon (the Moon falls and smashes), Samurai (a temple gate is cut in two among a storm of slashes as a red dragon passes), Neon (a tunnel of cubes, monsters in 3D, a floor of glowing lines), Crystal (a giant jewel spins and explodes), Toxic (tentacles of slime, a mushroom, barrels; all of it round, no blocks), Phantom (ghosts are the show: they tear around the ball and rise from graves on both sides, while a giant one just floats behind the ball; white ghosts, everything else purple), Core (a small planet opens layer by layer, land, mantle and molten shell, its heart of white iron spreads the lines of a magnetic field, and plugs of ground ride up on jets of lava on both sides), Solar (a boiling sun with loops of fire and a moon around it), Wizard (a tower of magic circles, a staff, a hat), Meteor (a boulder with a tail of fire dives through rings of plasma among falling stars, smaller ones strike left and right, and a column of light stands where it lands), Cyclone (a whirlwind that carries off houses and cows, well to the left so that the ball's way stays open), Ring (Saturn, whose rings fly off, smaller ringed worlds on both sides and a belt of rocks and ice across the whole view), Time (a clock on the ground, gears and an hourglass; everything stops, runs back and goes off), Phoenix (a bird of fire climbs in a crown of flames, throws burning feathers, then dives; two young ones rise on both sides behind walls of flame), Void (space tears open: a black crack with an eye in it and arms of darkness, and smaller ones left and right, while the colours turn inside out; black, white and violet), Galaxy (two small galaxies come in from the sides and collide with a great one; a wave of light and stars going off all over the view; blue and gold, so that it is not mistaken for Void), Celestial (rings of gold and blue turn around a star circled by jewels, under a fan of light from the sky that sweeps over the whole view; swords fall, then beams and columns of light everywhere). **From about the Core Bat on, a hit fills the sides of the view too** (`HitShapes.flank` gives a place in the impact frame by how far left or right it is seen, on any screen), not only the middle. Nothing big may cover the ball: giant things stand beyond the batter, the rest to the sides.
- The code: `Controllers.HitFx` has `play`, the slams, the small hits of training (`LOOKS`) and a few finishers; `EarlyHits` the finishers of most bats up to Celestial, `SpaceHits` those from the Moon on, and `HitShapes` the solid shapes they are all built from (`gem`, `torus`, `tube`, `fly`, `blast`...). They are modules of their own because `HitFx` is as big as a script should be. The first bats are kept simple on purpose, so that later ones feel better.
- **Better has to look cooler.** After a change, compare a bat with its neighbours from pictures, blind. What makes the good ones good: one giant solid thing beside the ball that can be told at a glance, that does something (falls, bursts, is cut) and that is seen long enough before it does. What makes weak ones weak: thin hoops, loose sticks and lumps of balls. Asked blind on 2026-12-23, a critic gave most of the reworked ones 6 to 8 of 10; Core, Meteor, Phoenix, Void, Galaxy and Celestial were changed again after that and not graded.
- **Edges of the screen** (`Controllers.HitEdges`): from Toxic on, the edges of the hitter's own screen glow in the bat's colour and the picture takes on a tint. The bats before it have none. The last three have their own: Solar (tongues of fire that flare up at the eclipse), Galaxy (stars and streaks dragged around the edges), Celestial (beams from above, golden borders with gems in the corners, sinking feathers). There is none with reduced motion.
- Every kind of hit has its own sound, built for impact rather than realism: Perfect (a sharp bat crack with a deep thump behind it), Great (a lighter version of it), Good (punch and bat) and Weak (a thud). Training always uses the Perfect one. The recordings come from Roblox's library; they are kept short, with no rumble or debris after them, and the layers are set in `HITS` of `Controllers.Audio`. A player's own hits play at full volume, other players' from where they stand.
- Every ball lands with a ground slam: a deep hit, a rock and bursting earth, louder and deeper the farther it flew. Burning balls (500 studs or more) slam hardest.
- Eggs crack cleanly, not crunchily: one dry snap per shake, higher with every rarity, and a deeper snap with a breaking egg when they hatch.
- The luck dice rattle while they spin, clack as each one lands, and end in a punch.
- No bells when the ball crosses into a new section or while an egg opens. Mythical and rarer hatches still get their fanfare.
- **The bat through the air** (since 2026-12-26): every swing of a player's own bat has a swish, loudest 0.03 seconds before the bat meets the ball, at the plate and in training, where it is quieter. One of three takes at a slightly different speed each time; a Great or Perfect swing gets a deep, slow layer under it, and the show before a swing has a twirl. The layers are in `SWINGS`, `TAKES` and `swish` of `Controllers.Audio`; `Pitches.onSwing` tells when a training swing starts. They use recordings from Roblox's library (Pro Sound Effects). Six sounds of our own, made from shaped noise by `sounds/make.py`, are in `sounds/` but not uploaded yet: the folder has to be shared with the Assistant in Studio first. When they are, their IDs and `peak` times go in `SOUNDS`.
- Music is twelve competitive sports songs without singing (since 2026-12-26), shuffled for each player (`Config.Music`): five hip-hop and trap tracks, four of them with big brass, two of trap with rock guitar, and five of rock, among them one written for baseball and one with an organ. None is described as having a piano. The owner found cheerful ukulele and bells too much like a children's show, so stay away from those. All are by APM Music from Roblox's own audio library; they are not free of copyright. Roblox's licence lets games use them for free, [inside Roblox only](https://en.help.roblox.com/hc/articles/360000927163): don't put them in trailers, ads or videos elsewhere, and a player's video with the music on may get a copyright claim. A song's volume is 0.05 divided by its own loudness (`AudioAnalyzer.RmsLevel`), as loud as the first ones on average. The seven classical pieces from before, and the sound scripts, are in `ServerStorage.SoundBackup_2026_12_26`.

## 8. Admins and name tags

**Admin panel.** The shield button, left of Invite and Settings, appears for anyone with rank 254 or higher in the group that owns the game. The server checks this on every request. It finds the group by itself, so it needs no ID. The window is built from the same parts as the other windows (`Ui`): pick a player or everyone on the left, then a tab. What can't be done to who is picked is grey. Pets, bats and skins are picked from a grid of pictures, pets by rarity or by searching.

- **GIVE:** for one player or everyone: give cash, set power, luck times up to 1Qa until they leave, give an animal, choose the next egg. Amounts can be typed as `5000`, `2.5m`, `3 Svqt`, `1e256` or `10^256`. With a minus in front (`-2.5m`) cash or power is taken away, never below 0 (`Admin.left`), and the message says what is left. An animal's section can be chosen, because it sets what the animal earns; it starts at the farthest one it lives in. The list of pets and the card show what a pet earns a second and how many times farther it hits the ball, for the chosen section, size and mutation. For one player: choose the exact pet or the dice of the next hit, and give every boost for 5 minutes.
- **PLAYER:** go to, bring, kick, ban for 1 day, 7 days or forever. Unban works by username.
- Admins can't kick or ban each other.
- **TEST,** for trying out features on one player at a time, in Studio and in the live game: hold or own any bat, wear or own any skin, own every ball, title, decoration and stable skin, set the level of the pitching machine or the stable, fill the stable, add season EXP, open the paid lane, start one's own pass over, 10 spins, make the daily and playtime rewards ready, fill a page of the Index, pretend 8 hours away, move to another server like an idle player, and see the question whether to start over. What it gives is real and is saved. RARE FIND shows the popup of a rare find on the admin's own screen only, with a made-up animal: another rarity with every press, from Transcendent down to Common. Its odds can be below what is announced.
- **SERVER:** start any event for a minute, or bring the server goal to its last hit. Donation shows can be played here in Studio only, so real players never see a donation nobody made.
- An admin can only reset their own season pass, because a reset takes away a paid lane, and only ask themselves whether to start over.
- **Slideshow of all bat hits** (TEST, HITS; `Controllers.HitShow`): plays every bat's hit at the plate and then three small ones of training, from the bat picked above it on. PREVIOUS and NEXT go to another bat, REPEAT stays with this one. The admin's own character swings with a lent bat (`LentBat`), with the game's own swing, camera, sound and effects; the server hears of nothing, though others see them stand at the plate. Afterwards they are back where they were.
- What the panel may ask for is in `Logic.Admin`; a new test tool needs a check there, an action in `Services.Admin` and a button in `Controllers.AdminPanel`.

**The admins' villa.** A modern alpine villa on a cliff behind the lobby: a trophy hall where one arrives, a living room with a glass front over the lobby and the field, and a terrace. It began as a cottage, and is still called that in the code. PLAYER, VILLA in the admin panel goes in; LEAVE IT or the door goes back to the spawn. Admins only, checked by the server on every request.

- **Nobody else sees it.** The room (`ServerStorage.CottageRoom`) is never in the world on the server: `Services.Cottage` gives a copy to admins only, and only their own game puts it up. Players don't get the cliff either. Admins inside have the attribute `Cottage`, and `Controllers.Privacy` hides them, with their tags, from everyone who isn't an admin. BRING refuses anyone who isn't an admin while the admin is in there. Not during a hit, and the bat is put away until they leave. The bat and pet icons and the BASE button are hidden in there, because the buttons of the chairs are in their place.
- **The terrace** is 7 studs lower than the living room, because at the same height it would hide the lobby from the armchairs. Steps on both sides lead down to it. An invisible wall above the rail keeps everyone from jumping down into the lobby. Snow falls there, but not in the rooms.
- **The pool** at its edge is heated. Whoever walks in it swims, slower than they run: STROKE changes how (front crawl, breaststroke, butterfly, backstroke, dolphin kick, doggy paddle), FLOAT what they do when they stop (treading water, starfish, kicking back, zen on top of the water), and SPLASH throws water. Jumping in is a cannonball. Two places at the infinity edge (looking at the view, elbows on the edge, kicking legs) and two floats that drift about (drifting, hanging in the ring, paddling) are taken like chairs, and so are the two **recliners** beside it (sunbathing, kicking back, a nap, on the tummy). There is no butler there: only POSE and GET UP.
- **The fire pit** has two sofas for four, with the same ways of sitting as the armchairs but without the butler: only POSE and GET UP.
- **The trophy hall** shows six animals of the two highest rarities on pedestals (`CottageFun.statues`).
- **Four armchairs** facing the window. Whoever sits has buttons for COFFEE, HOT CHOCOLATE, SIP, CHEERS, POSE, GET UP (jumping works too) and SCREEN (the live wall).
- **Sitting.** From the front one hops into place, turns round and sinks into the cushion; from behind or beside, one leaps over the chair into it. POSE goes through five ways of sitting: classic, legs crossed, lounging, cosy (cross-legged) and leaning in. Each chair starts with another one, and a player keeps theirs. Getting up is a push from the armrests and a stretch, or a somersault out of the lounging and cosy poses; the cup is put on the armrest first. All of it is in `Shared.Logic.Sitting`, where a new pose is one function, and `BatRig.sit` turns it into joints for any R15 body.
- **Drinking.** A cup is 5 sips, each its own movement: blowing on it first, sipping, a slow one leaning back, and the last drop with the cup right up. Hot chocolate has marshmallows and is held in both hands. Two who raise their cups together make sparks. The drinks do nothing for the game.
- **The robot butler** brews at the counter, brings a new cup on his tray and pours it before the chair. An empty cup he fills again by himself; asking for the other drink swaps it. He serves one at a time, the longest waiting first.
- **Butler tricks.** At his dock he can be asked to dance, juggle mugs, tell a joke or bow. Drinks go first: no trick during a round, and an order waits for the end of one (6 seconds at most). He greets every admin by name.
- **Marshmallows.** Held over the fire on a stick: white, golden after 4 seconds, brown after 8, burning after 11. Then it is eaten, or dropped into one's own hot chocolate from the chair, where it floats until the cup is filled again. Walking off takes it out.
- **The pet by the fire** is the equipped animal of the admin who has been in there the longest (a Tiger without one), always at the same small size. It sleeps, and stroking wakes it for 4 seconds.
- **The telescope** at the rail of the terrace looks at any player who isn't in the cottage, at three zooms, and follows their ball when they hit, as far as the edge of space. It is only that admin's camera: nothing is sent, so nobody can know.
- **The lever** starts a show over the lobby for everyone: a snowstorm (30 seconds), fireworks (12), northern lights (30), a giant snowball that rolls across the field before the arena and bursts (12), or Santa's sleigh (15; the everyday one is out of sight meanwhile). One a minute. All that players receive is the attribute `LobbyShow` of workspace with the kind and the time, never who did it; `Controllers.LobbyShow` draws it, the last three with `Controllers.LobbySights`. None of them can be touched or changes the light or the time of day. The snowball's way (`CottageFun.snowball`) follows the steps of the first hills by hand: when those are moved, change it too.
- **The mood dial** (since 2026-12-25), on the back wall: Golden evening (when a server starts), Starry night, Snowstorm or Bright morning, for everyone in the villa. Each has its own light, sky, lamps, snow and sounds. **The time of day changes only for the admins inside**, a rule of the owner: the server keeps only the name (attribute `Mood` of `CottageSeats`), and `Controllers.CottageMood` changes the light on the screens of those inside. It sets it every frame, because donation shows change the hour from the server. Through the telescope and on leaving, the game's own light is back at once. That light is also written in `base` of `Shared.Logic.CottageMoods`: after changing the lighting of the place, change it there too, or `Cottage_Test` fails.
- **Sounds in the villa:** the fires, the edge of the pool, wind outside and birds in the morning, each from its own place, with the SFX slider. The game's music goes on.
- **The live wall** over the window shows who is online, the longest hit since the server started, the server goal, and the last five announced finds in turn. The cord beside it or SCREEN rolls it up, for oneself only (`Controllers.CottageBoard`). `AtBat.onLanded` and `Announce.onFound` tell `Services.Cottage`.
- **Egg pairs** (since 2026-12-25), at the round table by the fire: a memory game with 20 closed eggs, ten animals twice, for two to four admins on the stools (seats 15 to 18). Whoever is alone plays the butler, who forgets now and then. A pair is yours and you go again; a turn lasts 20 seconds at most. If someone leaves, the others play on, and the last one gets the butler in their place. Drinks come first: he serves an order before he takes his turn. The server shuffles, and tells what is in an egg only once it is open (`ServerScriptService.Logic.EggPairs`, attribute `Pairs` of `CottageSeats`). `Controllers.CottageTable` draws the eggs, and the view from above in which every egg is a button.
- **The snowball range** (since 2026-12-25), at the snow heap on the terrace: START lets eggs float over the lobby for 60 seconds, and anyone on the terrace can join. A big egg is 10 points, a small fast one 25, the golden one 50. The board by the rail shows the scores and the best one since the server started. Outside a round one throws at friends or at the butler, who comes out while somebody has snowballs: they get snow on them and aren't pushed. Nobody indoors or in the pool can be hit. There is no physics in it: eggs and snowballs follow paths worked out from the shared clock (`Shared.Logic.Snowballs`), and the server decides what was hit (`ServerScriptService.Logic.Snowballs`). `Controllers.CottageSnow` draws it, for admins only, so players in the lobby see and hear nothing. Throwing is the input context `ReplicatedStorage.Input.Snow`.
- **The bedrooms** (since 2026-12-25), up the stairs beside the fireplace: four rooms in a row with a window over the lobby, on a new floor over the living room. They belong to the owner of the group and its three admins, whose names are always on the doors. Each room is kept for its owner; while they are in the lobby it looks as they left it, and while they aren't in the server it is plain. In one's own room DECORATE offers eight colours, six beds, and up to three of one's own animals for the shelf and bats for the wall. They are only shown: the real ones keep earning, and what is sold is gone from the room. The cups show the best round of snowballs and the won games of egg pairs, both saved. In bed there are four ways to lie; SLEEP dims the lamp and lets Zs rise. Everyone in the villa sees lamp and door. A closed door is opened by its owner or by whoever is inside; anyone else can knock.
- **How the bedrooms work:** the room is saved in `room` of the profile (`ProfileData`; an old save gets an empty one). Whose the rooms are is the list of user ids `belongs` in `ServerScriptService.Logic.Bedrooms`: when an admin changes, change it there. A 0 is a room for any admin who isn't in the list. Who is in is in the same module, places, colours and beds in `Shared.Logic.Bedrooms`, and `Controllers.CottageRooms` draws them from the attributes `Room1` to `Room4` and `Knock` of `CottageSeats`. The beds are seats 19 to 22. The six beds are in `CottageRoom.Beds` and are copied from there. A part named Paper, Curtain, Cloth, Door, Rug, RugEdge or Trim in a bedroom or a bed takes the colours of the room. A light with the attribute `Dim` shines only that much (`CottageMood`).
- Both games are only for fun: no cash, power or items.
- The window panes are see-through SmoothPlastic, because Roblox doesn't draw particles behind Glass.
- Places, the butler's rounds and the movements are in `Shared.Logic.Cottage`, who sits and drinks what in `ServerScriptService.Logic.Cottage`, and what admins see in `Controllers.Cottage`. The extras have their times and movements in `Shared.Logic.CottageFun` and are shown by `Controllers.CottageExtras`; statues, snow, pool and swimming by `Controllers.CottageVilla`. Ways of sitting and lying are in `Shared.Logic.Sitting`, one list for each kind of seat, and strokes and floats in `Shared.Logic.Swimming`. The butler, the cup and the marshmallow stick are placed by the pivots of their models, so when they are moved in Studio the pivot must move along. Whoever is in one of the boxes of `Cottage.inside` counts as in the villa, and anyone else but an admin is sent back from there, so they must stay high above everything players can reach. When the room's model is changed, its attribute `Pieces` must be the number of its descendants, because the game waits for all of them.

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
| `Spins3` | 3 spins | 39 | `3749451425` |
| `Spins10` | 10 spins | 99 | `3749451432` |
| `Spins50` | 50 spins | 399 | `3749451478` |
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
| `branding/logo_christmas.png` | Christmas game/group icon (Santa-hat Bacon Hair + candy cane bat + rainbow `?` egg in the snow), for the season until 22 January 2027 | `1024×1024` |
| `branding/logo_normal.png` | Normal game icon (Bacon Hair + Golden bat + rainbow `?` egg) | `1024×1024` |
| `branding/thumbnail_4_noob_vs_pro.png` | Thumbnail (NOOB on the farm with the wooden bat, a chick and `10m`, against PRO on the Moon with the Galaxy bat, a Rainbow Phoenix, a rainbow `???` egg and `67,000m!`) | `1920×1080` |
| `branding/thumbnail_3_crater_mystery.png` | Thumbnail (Volcano crater + black mystery `?` egg + `1 in ???`) | `1920×1080` |
| `branding/thumbnail_2_evolution.png` | Thumbnail (`100m → 2,000m!` split screen + `$5,000,000/s!`) | `1920×1080` |
| `branding/thumbnail_1_valley.png` | Thumbnail (Bacon Hair mid-swing with the Golden bat down the valley) | `1920×1080` |

Since 2026-12-23 the icons and thumbnails are in the cube style, rendered in Blender from the game's own cube models.

## 10. How the code is organised

**The server decides, clients draw.** The server works out the arrow's height, distance, egg, animal and every payment. A client only says when it stopped the arrow, and that is believed only if recent, or that it clicked a 2x circle, which only counts while that circle is open.

| Place in the game | Contents |
|---|---|
| `ReplicatedStorage.Shared.Config` | All balance numbers and content: `Tuning`, `Bats`, `Rarities`, `Zones`, `Eggs`, `Animals`, `Skins`, `Looks`, `Boosts`, `Season`, `Hud`, `Music`, `Worlds` |
| `ReplicatedStorage.Shared.Logic` | Rules without side effects, used by both sides: `HitMath`, `PowerBar`, `BallPath`, `Journey`, `Globe`, `Voyage`, `Companion`, `RarityRoll`, `Dice`, `Hatch`, `HatchShow`, `NumberFormat`, `Training`, `Pitching`, `Stable`, ... |
| `ReplicatedStorage.Shared.WindowSize` | Gives the windows of `MainHUD` the size from `Logic.WindowFit` |
| `ReplicatedStorage.Shared.Net` | The one place where this game's remotes are named |
| `ReplicatedStorage.Shared.AnimalFactory` | Builds any animal from its cube model, or from its block body if it has none, with its size and mutation |
| `ReplicatedStorage.Shared.CubeModels` | Finds the cube models in `ReplicatedStorage.Assets.Animals` and `.Eggs`, dresses them in a mutation's colour sheet, and loads them ahead of time |
| `ReplicatedStorage.Shared.Config.CubeSheets` | The colour sheets of the detailed cube models |
| `ReplicatedStorage.Shared.AnimalBodies` | The bodies, one function per animal: a module per section up to Legendary (drawn with the helpers in `Kit`) and a module per tier from Mythical up (`Shapes`); a section's module also holds its newer Mythicals. In space each area has one module with everything up to Mythical, and `Cosmic` holds the shared ones from Divine up |
| `ReplicatedStorage.Assets` | Models of the bats, animals, eggs, stables and pitching machine |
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
| Add animals | An animal only hatches once it is in `LIVING` too (next rows). A line of exactly three names (60%, 30% and 10% class) under a rarity in `Config.Animals`, and a body for each in the section's or tier's module of `AnimalBodies`. The ID is the name without spaces and is saved with every animal, so to rename one keep its old ID in brackets: `Lava Lamp (LavaFox)`. A new animal shows its block body until it gets a cube model, which is made from that body outside Studio; `CubeModels_Test` names the ones without |
| Add a bonus to luck, money or power | `Stats.register(...)` from a service |
| Add a bat skin | An entry in `Config.Skins` with its own `sheet`: a painted copy of the bats' colour sheet with the same layout; for Robux also a product in `Config.Hud`, for the wheel a slice there, for the pass also a tier in `Config.Season` |
| Add a stable skin | A model in `Assets.Stables` in stable space, with the attributes of the others, and an entry with the same ID in `Config.Looks`: `Robux` with a product in `Config.Hud` and a card in `MainHUD.ShopMenu` (`Controllers.StableShop` draws its picture), or a tier in `Config.Season`. `StableSkins_Test` checks that it stays on its plot and leaves the gate open. To make it move, add a folder `Live` with a Model for each joint and a module of the same name in `Shared.StableRig` |
| Add a window | `Ui.screen(name, order, tall, wide)` with the window's height and width, and the screen's name in `CALM` of `Controllers.Menus` |
| Add a part to the Shop | The part in the list of `MainHUD.ShopMenu`, and its tab in `Controllers.ShopTabs` |
| Add a remote | Its name in `Net`; check every value and rate-limit it on the server |
| Make sections harder or pay more, or give them other rarities | `hard` and `first` of each section, `PAYS`, `MOON_PAYS` and `PLANET_PAYS` in `Config.Zones` |
| Bring out an animal that is kept for later | Put its ID in the line of its section in `LIVING` in `Config.Animals`, in place of one of the same rarity. For more than eight to a section change `COUNTS` and `SHARES` there too. The statues along the field are placed by hand |
| Change how a place in space looks | `MoonAreas` or `PlanetAreas` |
| Change how long a trip takes | `lasts` in `Logic.Voyage`, and the moments of it in `trips` of `CoreStage`; over the Moon `OVER_MOON` and `OVER_MOON_AGAIN` |
| Change how long areas take | `Config.Reach` (saved players then need their power converted, like `Logic.OldReach`), and the prices in `Config.Bats`, `Logic.Training` and `Logic.Stable` with it |
| Add something that happens to the ball in the air | `Journey.events` in `Logic.Journey`; show it with `Flight.onEvent` |
| Give a bat its own hit effect | A function under its ID in `LOOKS` of `Controllers.HitFx` or `look` in `SpaceHits` for training, a `finisher` in `EarlyHits` or `SpaceHits` for the plate, and its colours in `SLAMS` (`slam`). Watch it in the admins' slideshow |
| Change which finds are announced, or how that looks | `announceRank` and `announceOdds` in `Tuning`; the colours are in `LOOKS` of `Controllers.RareFind`. Look at it with TEST, RARE FIND in the admin panel |
| Add a service or controller | A module with `start()`, and its name in that side's `Main`. Services using `Profile` callbacks come before `Profile` |
| Add something to the save | A default in `ProfileData.new()`. Raise `VERSION` and convert old saves only if existing data changes shape |

**Old names.** The save and the shop still call the pitching machine's level `dummy`, so existing progress carries over.

**Saving.** `Profiles_v1` holds each player's record, locked to one server, autosaved about every minute and on leaving. A record that can't be read is never overwritten: the player is asked to rejoin. Purchases are stored with their receipt before they are confirmed, so none is paid out twice. Other stores: `TopPower_v1`, `TopMoney_v1`, `TopDonators_v1`, `OverheadTagRoles_v1`, `OverheadTagCustom_v1`.

Studio sessions don't save player progress, unless `ServerStorage` has the attribute `UseLiveSaves = true`, which writes to real players' records.

**Studio chat commands:** `/power 500`, `/cash 5000` (or `1e256`), `/luck 50`, `/egg SpaceSecret`, `/animal Lion Giant Gold`, `/first`, `/fill`, `/afk`, `/points 50`, `/skin Santa`, `/stable StableIce` (or `None`), `/season pass` (the paid lane for free), `/season reset`, `/lucky 3` (Lucky Swings), `/restart` (shows the window that offers to start over).

## 11. Rules for working on the game

- The owner does the playtesting. After a change, hand over a short checklist of what to test.
- Work on the place through Roblox Studio in Edit mode. It is a Team Create place, so others may be editing.
- Keep the server in charge of every result and payment.
- Update the matching unit test with every change to a rule.
- What moves in every frame moves with one `BulkMoveTo`, and only while the camera can see it (`Logic.Sight`). A thing of many parts is welded to one root, on the player's device. Animations of the interface run only in windows that are open, and a gradient of one flat colour is never turned (`Logic.Gradients`). A large window is built when it is first opened, as the Season Pass is.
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
- Never tested: the season pass with its boosts and bought tiers, bat skins, balls, titles, stable decorations and stable skins in a running game, real purchases, saving across a rejoin, several players at once, phone layout, the move to another server when idle, joining the group from the reward button, the pitching machine training, the bat hit effects in training, the painted bat skins, the training camera, the BASE and GO HIT button, batting with a full stable, the cube bats in hand and how the cube scenery runs on phones, the longer valley, amounts above 10^15 on the boards and in Roblox's own player list.
- **The interface of 2026-12-23** (pass, Inventory, Index, codes in the Shop, the goal that takes the player there, the machine's window) was only drawn in Edit mode with made-up progress. Its opening animation, the trips and the phone layout still have to be played. The versions from before are in `ServerStorage.UiBackup_2026_12_23`, to delete once it is approved.
- **Pace.** The times in section 2 are simulated, not played.
- **Space, never played:** the nine Moon areas, the planets, asteroids, the trips, the 270 or so new animals, the ten new bats and the conversion of old saves were only looked at in Edit mode. The flight over the whole Moon and the new way out of the core were only looked at there too. The new way over the Moon, down into it, and past the planets was played in Studio on 2026-12-23 (landings in The Core, on Mars, Jupiter and Neptune and on an asteroid), without errors.
- **Pages of the Index are smaller** since only animals that can be hatched count (187). Found ones that are kept for later no longer show there.
- **Selling in late sections:** the button that sells all ordinary animals only takes Common and Uncommon ones, which no longer hatch from the North Pole on, so there every sale is one by one and asks SURE?.
- **A full Index** now doubles cash and training, up from 1.5 times. The pace in section 2 was simulated without it.
- **Easy quests in late sections:** "Hatch 5 Epic or better" and the like ask for rarities that are ordinary there.
- **What comes after Neptune** isn't decided: hits end at 870,000.
- **Laser Bat:** approved, but kept back for later. Turned down: Cheese, Mirror, Rose, Glacier and Trident.
- **Publishing** while someone else is halfway through a change puts unfinished things in the live game. It happened on 2026-12-23: agree on it first.
- **Cash packs.** They give fixed amounts (24K to 8M) that were chosen for the old prices. 8M now buys the first seven bats after the Wooden one and nothing later.
- Never tested in a running game: everything in section 14.
- The server size is 16 players.
- The companion makes hits up to about 4.7 times as long (6.9 for animals from before 2026-12-23), so a very lucky animal early on brings an area forward by a lot.
- D4 dice and a window for upgrading single dice were dropped on 2026-12-22 for gold dice.
- Selling dice separately from bats was tried and dropped on 2026-12-22: a better bat has better dice.
- Still to be played: the trip to the Moon, the Moon, the camera behind the ball, the new flight speeds, and how much smoother the game runs with less scenery (frame rate was not measured).
- The admins' villa was played in Studio by one admin (`Cottage_Test`, 17 passed, `Sitting_Test`, 7 passed). It still has to be played by two admins and one player who isn't, on a real server, and with a controller.
- **The villa's moods, sounds, live wall and three new lobby shows, 2026-12-25:** checked in Edit mode: `Cottage_Test` 25, `Sitting_Test` 7 and `Retention_Test` 17 passed, the moods and shows were seen in pictures, and the light was tested with a stand-in for the player. Not played yet. To look at: the sounds and how loud they are (the wind most of all), that a player in the lobby sees no change while an admin turns the dial, two admins with the same mood, leaving during Starry night, and the wider rows of buttons on a phone. The room and scripts from before are `CottageRoomBefore` and `VillaBackup_2026_12_24` in `ServerStorage`.
- **Egg pairs and the snowball range in the villa, 2026-12-25:** checked in Edit mode: `Cottage_Test` 28, `EggPairs_Test` 13, `Snowballs_Test` 7 and `Sitting_Test` 7 passed; both games were run with stand-ins for the players and seen in pictures. Not played yet. To look at: two admins at the table and one alone against the butler, an order from an armchair during his turn, throwing with mouse, touch and controller, two admins in one round, and that a player in the lobby sees and hears nothing. The room and scripts from before are in `ServerStorage.VillaBackup_2026_12_25`.
- **The bedrooms in the villa, 2026-12-25:** checked in Edit mode: `Bedrooms_Test` 13 (also old and damaged saves, and a body that walks up the stairs into every room), `Cottage_Test` 28 and `Sitting_Test` 7 passed, and so did all other suites, 456 tests in all (`Announce_Test` and `FlightCamera_Test` with a stand-in for `Net`). Server and screen were run with stand-ins for the players and seen in pictures. Not played yet. To look at: walking up the stairs and the camera in the small rooms, getting in and out of every bed, the doors with two admins, that a room is the same after rejoining, and the window on a phone and with a controller. The room and scripts from before are in `ServerStorage.VillaBackup_2026_12_25b`.
- The unit tests were run in Edit mode on 2026-12-22: all 259 that can run there passed. `Announce_Test` and `FlightCamera_Test` need a running game and still have to be run there. On 2026-12-23, after the dice, first egg, materials, training and rarity changes, 277 passed (without `ProfileSessions_Test`, which passed earlier that day). After the space update 295 passed, and `FlightCamera_Test` (6) on a copy; the same after the Moon and the planets became one way. After the cube models the tests of models, eggs, animals and config ran again (35 passed); the hatch, stables and menus still have to be played with them. After the change to eight animals to a section 318 passed, and 326 after the limits and the bonus for sections: all but `Announce_Test` and `FlightCamera_Test`. After the cube bats and scenery, the full stable that sells and the new room prices, 330 passed, again without those two, and the same 330 after skins became paint. Nothing of it has been played yet, above all the hatch, the admin panel and loading an old save. After every planet became a world of its own 332 passed, and `FlightCamera_Test` (6) on a copy.
- **Speed, measured 2026-12-23.** Putting the valley away took 112 milliseconds in one frame and a world in space 100 to 180. Now both are spread over many frames: a flight past all planets runs at about 55 frames a second on the owner's computer, with a worst frame of about 60 milliseconds (once 118). 1,263 small parts of the home square no longer cast shadows. A real phone still has to be measured.
- **Tests on 2026-12-23, after the open space between planets, phones and new bat hits:** all test files passed except five that build animal models (`AnimalBodies`, `Animals`, `CubeModels`, `Companion`, `EggFactory`), which were too slow to finish with this many animals, and `Announce_Test` and `ProfileSessions_Test`, which were not run. The hits of all 30 bats were played in a running game without errors.
- **Round and larger planets, 2026-12-23:** the ball, the trips and the shape pass their unit tests (`BallPath`, `Voyage`, `Journey`), the camera's way was checked by numbers, and all planets were built without errors and drawn roughly from the flight camera. `FlightCamera_Test` could not run in Edit mode. Nobody has looked at them in the game yet, nor with low graphics, where far parts are not drawn.
- **How the map loads.** `Workspace.Worlds.StarterField` must stay `Nonatomic`, and the pieces in it `Persistent`. Until 2026-12-23 the whole model was `Persistent` too: Roblox then sends its 28,800 instances as one lump, and on a slow device nothing of the map is there until the last one is ("Infinite yield possible on WaitForChild("StarterField")" in the logs of a live game).
- **Trying `SpaceTrip` in Edit mode changes the place itself:** it puts away the sky, `ValleyFloor`, `HillsEnd` and `Surroundings`. Bring the camera back to the plate and run its step once more before throwing the test away, then check that they are all there. On 2026-12-23 they were lost that way and put back from the copy Studio had saved the evening before.
- **Solid bat hits and the slideshow, 2026-12-23:** The slideshow was played through in Studio with all 30 bats, plate and training: 58 frames a second, no errors, no frame longer than 37 ms; the heaviest are Phoenix (about 1,200 pieces at once), Meteor (1,100) and Void (1,000), which dip for a moment on a PC. 76 unit test cases on bats, poses, flames, pitching and the panel pass. Not tried on a real phone.
- Touch: until 2026-12-23 the tap area for the swing only appeared while Roblox called touch the preferred input, which it doesn't on a touchscreen with a keyboard or mouse. Now every touch counts (`onTouch` in `Controllers.AtBat`). Every window was tried on simulated phones (iPhone 14, Galaxy A06) on 2026-12-23; a real phone, a tablet and a touchscreen laptop still have to be tried.
- **The first swing** (2026-12-23) was played in Studio on simulated phones and an iPad: with a tap, without one, with a reset in space, on a simulated 3G connection and at the lowest graphics. It was never tried on a real phone, and a simulator doesn't show how fast one is, so do that before publishing. 339 unit tests passed with it, without `Announce_Test` and `FlightCamera_Test`.
- **The new interface, the group chest and the popup of a rare find, 2026-12-23:** checked in Edit mode, with stand-ins for the player and the server. The popup was run with all 79 animals that hatch from Mythical eggs up, and with all ten rarities. 360 of 362 unit tests passed without `FlightCamera_Test`; the other two are in `Announce_Test`, which waits for the remotes and runs out of time in Edit mode, and their checks passed with a stand-in for them. Still to be seen in a running game: the explosion and the animal's outline in the popup, its sounds, the pillar and fireworks over the finder, how often it comes up with many lucky players, and the golden aura.
- **The new lobby, 2026-12-24:** seen in pictures and played by the owner; the boards, the rails, the tree, the crate, the donation window and the pixel bats were changed after that and seen in pictures only. Unit tests pass; `Announce_Test` and `FlightCamera_Test` need stand-ins for the remotes in Edit mode. To look at in a running game: stepping into the arena at its edges, two players batting at once, the dancing donator (Studio has no donators), a purchase in the donation window, the crate opening, the trains in the corners, and the way into the Giant Egg gate.
- **Faster scripts, 2026-12-26:** measured in Studio on a PC with the same fixed camera, looking at the crate: the game's controllers take 62 ms of a second instead of 97, and the HUD 1.6 instead of 7.9. The frame rate there did not change, as drawing the picture takes the most time. The controllers start in 0.3 seconds instead of 3.1: `Audio` waited for a sound group. The interface starts with 7,550 pieces instead of 10,800. 432 unit tests passed in a running game, without the five slow ones about models. The scripts from before are in `ServerStorage.PerfBackup_2026_12_26`. Not tried on a real phone or with several players; to look at: the crate opening, the trains and tiny people, the pass window on a phone, name tags while others bat.
- **The rewritten windows, 2026-12-26:** seen in Studio in the wide, low view, and in part on a simulated iPhone 13, an iPad and a 1080p screen. In the same Studio view the Daily window went from 421 x 285 to 508 x 388 pixels and the Shop from 457 x 304 to 581 x 388. Also mended: the Giant Egg's timer lay on the guide's words, the guide lay on the offer on an iPad, windows cut the power and cash in half there, the wheel's window sat 30 pixels to the right, and the turning rays in the Shop stuck out of the cards' corners. 438 unit tests passed in a running game, `WindowFit_Test` among them, without the five slow ones about models. The interface from before is in `ServerStorage.UiBackup_2026_12_26`. Not published yet when this was written. Not seen: the windows of the Bat Shop and Sell Animals, the Shop's tabs with a controller, and anything on a real phone.
- **Bat swishes, sports music and the unforced guide, 2026-12-26:** the swishes were played in a running game: in training they start 0.10 to 0.17 seconds before each hit, at the plate the loudest moment came about 0.05 seconds before it, and the twirl played. The deep layer of a Great or Perfect swing did not come up. All twelve songs load and their loudness was measured, but the new list was not played through in the game. The guide's scripts compile; they were not played and no unit tests were run after that change. Not published yet when this was written. To look at, as a new player: hitting again while the guide says to train, training on after 40 power, buying the bat early, that nothing throws them out, and that the arrows always show the next place; and how the swishes and songs sound and how loud they are.
- Still to be played: the glow of equal dice, eggs turning into materials, the larger companion hit, the outlines in the inventory, the first egg.

## 14. Keeping players

**Old saves.** Players whose save is from before the longer pace are asked once, as they join, whether to start over or keep everything (`Logic.Restart`, `Controllers.Restart`). Starting over takes two presses and resets power, cash (bought cash too), bats, animals, machine, stable and distance records. Passes, skins, looks, the season pass, the animal book, spins and boosts stay. Closing the window without choosing asks again next time.

**First swing.** A player who never hatched an egg starts at the plate with the Celestial Bat and the bar already running: "TAP TO SWING!". Any tap is a perfect hit, and without one the bat swings by itself. The ball burns in every colour, leaves the Earth and is slung off to the Moon. Just before it gets there the screen flashes white, the bat is wooden, "NOW EARN IT!", and the real first hit begins. At most about 14 seconds.

- It is only a show on their own screen (`Controllers.FirstSwing`, rules in `Shared.Logic.FirstSwing`): the server never hears of the ball, so there is no egg, cash or record, and nobody else sees it.
- Moving doesn't end it, so a key held while loading can't skip it. It waits for ads to end (`Player.Presence`). Without a character and bat within 8 seconds they start with the arrow as before.
- Whoever leaves before their first egg sees it again next time.
- The thumbstick and jump button are off during it, so a tap there swings too.
- With low graphics, as on many phones, no part farther than about 500 studs is drawn. On the trip to the Moon, the Moon is therefore a small one close to the camera, which looks the same (`Controllers.SpaceStage`). The trips to the planets were not checked for this.
- `firstSwing` in `Config.Tuning` turns it off. `/first` in Studio plays it again.

**First visit.** A big box of dark, see-through glass at the top and `>` shapes on the ground lead through three steps: hit a ball, train to 40 power, buy the second bat. The box says each in **four words at most, with the one that counts in yellow** (`say` and `key` in `Shared.Logic.Goals`): "Hit balls, get EGGS!", "Training gives you POWER!", "Hits give you CASH!", "Buy a better BAT!", and has a green bar for how far they are. The timers wait until the guide is done. **It only shows, it never forces** (the owner's wish of 2026-12-26): players may hit, train and shop at any time, whatever step they are at, and nothing throws them out or turns their camera. While they go on training after that step is done, the arrows already show the next place. Until then `push` in `GoalLine`, `Trainer.bar` and `AtBat.bar` did force them; those scripts are in `ServerStorage.GuideBackup_2026_12_26`. The `>` shapes are yellow with a thick black outline and lie on **one flat ribbon of beams** (`buildArrow` in `GoalLine`): the graphics card moves their picture, where 45 separate models looked chunky and jerked. The ribbon follows the player in every frame, bends round corners (`GuidePath.legs`), fades in at the player and out at the place, and rolls out when the place changes. A beam is as wide as its attachments' Y axis looks, and its picture runs along it lengthwise, not from left to right. The ribbon goes round the crate, the Fusion Machine, the tree, the pillars and the podium (`Shared.Logic.GuidePath`: after moving one of them, change `blocks` there). The same arrow floats above the place. **The end:** once the second bat is bought and the shop's window is closed, the box turns green for five seconds with a check mark, "You're ALL DONE!" and "Now find RARE animals!", with confetti (`Reveal.confetti`) and four rising notes (`Audio.cheer`); then it goes away for good. The steps are read from the profile (`Shared.Logic.Goals`), so nothing is saved for them. The offers, shop, daily, codes, wheel, playtime, pass and book buttons appear once the first animal has hatched.

**After the guide** nothing tells players what to do next: the owner had the bar with the closest goal ("Upgrade your machine!") removed on 2026-12-25. Only what players set themselves, a hunt or a limit on their luck or power, still shows as a bar in the middle of the top bar, with an X that ends it. `Goals.next` still works out the closest goal, but `GoalLine` doesn't show it.

**Animal book** (Index button; players only ever see the word Index, the code says Book). The 187 animals that can be hatched now, in two tabs: AREAS has a page for each of the 25 sections with its eight animals, RARITIES a page for every rarity with rewards on the way; only the pictures near what is on the screen are drawn. AREAS lists the sections reached and the next one. Missing animals are dark shapes. Pressing a card shows the animal below the grid, with where it lives. Animals hatched before the book existed count.

| Share of a page | Reward |
|---|---|
| 25% | 2x Cash, 5 min |
| 50% | 2x Training, 10 min |
| 75% | 2x Luck, 10 min |
| 100% | +5% cash and training for good, and a title |

**Clearing a section.** Finding all eight animals of a section gives 2% cash and power from training for good (`AREA` in `Shared.Logic.Book`), without claiming, and a message once. All 25 make 50%, and the ten rarity pages another 50% (5% each), so a full Index doubles both. An animal that lives in two sections counts in both, and animals found before this count too. HIT HERE on a section's page aims there.

**Limits.** Two rows in the settings, Luck limit and Power limit, hold back the player's own hits, so that common animals of near sections can still be found later (`Shared.Logic.Limits`, `Services.Limits`, `Controllers.Limits`). Limits go 1, 2, 5, 10, 20... and the row says what to expect: "Jungle: mostly Common", "Best hits reach Jungle". Luck is the total of a hit: bat, timing, passes and events together. Power only counts less for hits; training and the counter don't change, and the companion still multiplies the distance. While luck is limited a Lucky Swing isn't used up. Limits are saved in `limits`, 0 for none. The bar at the top shows them, and its X switches both off. When the dice are too lucky for a hunted animal, the message names the luck limit that finds it (`Aim.goodLuck`).

**Aiming** (HIT HERE on a section's page in the Index, and STOP). A player can pick any section their best hit has reached, and hits that would go farther land in its far half. Without it the book can't be filled, because strong players always reach space. A weaker bat finds more of the common animals.

**Hunting** (choose an animal in the Index, then HUNT). Its card gets a vivid orange edge, the word HUNTING and a light that crosses it every few seconds. It makes hits land where that animal lives, if the player's best hit has reached it; otherwise the button says how far to hit first. An animal with several homes is hunted in the one with the best odds (`Aim.hunt`). The bar at the top says "Hunting for Tapir in: Jungle", or names the section picked with HIT HERE. It stays at the plate and while the ball flies too, so nobody wonders why their hits land there; its X makes hits go as far as they can again. Leaving the game ends a hunt and an aim. A hunt for a new animal ends by itself once it hatches; one for an animal they already have goes on until they stop it. With strong dice hardly any Commons are left in a near section, so then the player is told which luck limit to set. Saved as `hunt` next to `aim`.

**While away.** The stable earns 10% of its normal income for up to 8 hours, shown in a Welcome Back window. Less than 5 minutes away doesn't count, so neither does the move of idle players. The 2x Money pass and full book pages count; boosts, events and friends don't.

**Server events.** Every 15 minutes, for 3 minutes, in turn: 2x Luck, 2x Training, 2x Cash, 5x mutation chance. They follow the clock, so every server has the same one. They multiply with a player's own boosts.

**Server goal.** Everyone's hits fill one bar: 40 for every player there when it starts, less when players leave. Everyone with 3 hits or more gets 2x Cash for 5 minutes. The next one starts 5 minutes later.

**Friends.** 10% more cash for each friend in the same server, up to 70%, and a button to invite them. The button shows "+10% CASH", in green once friends are here, and a line among the events at the bottom right says "+10% Cash each" or how many are here; pressing it explains it, and so does a message when a friend comes.

**Measuring.** `Services.Analytics` sends how far players get in the first swing (custom events `FirstSwingShown`, `FirstSwingSwung`, `FirstSwingFinished`), the steps of the first visit, every new best bat and every new section to the Creator Dashboard (Analytics, Funnels and Custom events). Retention and session length are there already.

| Part | Rules | Services | Screen |
|---|---|---|---|
| Guide and goals | `Shared.Logic.Goals`, `Shared.Logic.GuidePath` | - | `GoalLine` |
| Book and aiming | `Shared.Logic.Book`, `Shared.Logic.Aim`, `Logic.Book` | `Book` | `BookMenu` |
| Fusion Machine | `Shared.Logic.Fusion`; the model is `StartingArea.FusionMachine` | `Fusion` | `FusionMachine` |
| Limits | `Shared.Logic.Limits` | `Limits` | `Limits`, `GoalLine` |
| While away | `Logic.Away` | `Away` | `WelcomeBack` |
| Events, server goal | `Shared.Logic.Events`, `Logic.TeamGoal` | `Events` | `GoalLine` |
| Friends | `Shared.Logic.Friends` | `Friends` | `GoalLine` |

`Retention_Test` and `Limits_Test` cover all of these rules.

**Later:** Roblox notifications, such as "your stable is full". They need 100 visits, an API key and players of 13 or over who opted in.

## 15. Animals of space

Everything made for space, in every row the 60%, 30% and 10% class. Which of them can be hatched now is in section 3.

| Section | Common | Uncommon | Rare | Epic | Legendary | Mythical |
|---|---|---|---|---|---|---|
| Landing Site | Space Pug, Cool Star, Helmet Hermit | Rover Crab, Moon Buggy, Little Rocket | Flag Goat, Parachute Penguin, Astro Hamster | Golf Gopher, Capsule Snail, Lunar Lobster | Rocket Rhino, Orbit Eagle, Shuttle Shark | Lunar Lion, Apollo Horse, Crater Dragon |
| Cheese Craters | Moon Cheese, Nacho Newt, Cheese Chick | Cracker Crab, Swiss Mole, Pretzel Snake | Fondue Frog, Feta Sheep, Mozzarella Moose | Pizza Turtle, Cheddar Cheetah, Macaroni Octopus | Brie Bear, Parmesan Peacock, Gouda Gorilla | Cheese Wyrm, Mouse King, Nacho Titan |
| Moon Base | Battery Bug, Toaster Turtle, Wrench Rat | Robo Rover, Drone Bee, Vacuum Anteater | Solar Swan, Satellite, Laser Llama | Antenna Antelope, Airlock Walrus, Cyber Panther | Mecha Ox, Hologram Heron, Reactor Rhino | Mecha Mantis, Station Whale, Mecha Dragon |
| Crystal Caves | Quartz Quail, Gem Gecko, Pebble Pup | Geode Tortoise, Prism Bat, Ruby Crab | Sapphire Stag, Opal Owl, Emerald Toad | Topaz Tarantula, Crystal Koi, Jade Panda | Diamond Ram, Garnet Gorilla, Crystal Cobra | Amethyst Wyvern, Prism Unicorn, Crystal Golem |
| Alien Market | Goo Blob, Antenna Ant, Coupon Cat | Slime Merchant, Bubble Alien, Snack Robot | Flying Saucer, Three Eyed Cat, Noodle Alien | Tentacle Chef, Pixel Invader, Neon Newt | Space Pirate, Alien Queen, Bounty Hunter | Many Eyed Beast, Alien Cyclops, Market Baron |
| Mushroom Moon | Spore Bunny, Button Mushroom, Glow Worm | Lantern Snail, Toadstool Toad, Moss Mouse | Puffball Sheep, Morel Monkey, Spore Moth | Truffle Boar, Mycelium Spider, Lantern Fox | Shroom Shaman, Glowcap Stag, Bloom Bear | Fungus Titan, Spore Dragon, Mushroom Hydra |
| Robot Graveyard | Rust Rat, Bolt Beetle, Tin Can Crab | Scrap Hound, Spring Snake, Gear Gecko | Magnet Mantis, Junk Vulture, Wrecking Bull | Crusher Croc, Clockwork Owl, Oil Octopus | Chainsaw Shark, Mecha Titan, Forklift Elephant | Junk Hydra, Rust Colossus, Scrap Phoenix |
| Dark Side | Shadow Bunny, Dust Ghost, Night Newt | Eclipse Moth, Gloom Frog, Lantern Fish | Umbra Lynx, Midnight Owl, Shade Snake | Nightmare Horse, Whisper Wolf, Black Hole | Eclipse Panther, Dream Eater, Shadow Rhino | Void Wyvern, Shadow Giant, Umbra Kraken |
| The Core | Ember Pebble, Magnet Mouse, Pulse Jelly | Gravity Gecko, Plasma Pup, Comet Crab | Meteor Ram, Flare Falcon, Fusion Ferret | Gravity Whale, Starlight Stag, Plasma Serpent | Starforge Golem, Core Guardian, Planet Eater | Zodiac Centaur, Moon Emperor, Living Orrery |
| Mercury | Quicksilver Slug, Sunscreen Seal, Dash Hare | Chrome Duck, Solar Lizard, Scorch Mouse | Mirror Fox, Sprint Ostrich, Heat Hornet | Quicksilver Cat, Sunspot Leopard, Thermo Turtle | Chrome Cheetah, Solar Scorpion, Mirror Mammoth | Hermes Horse, Quicksilver Dragon, Sun Titan |
| Venus | Acid Slug, Steam Piglet, Rose Beetle | Sulfur Skunk, Love Bird, Acid Frog | Cloud Ray, Perfume Fox, Vapor Viper | Venus Flytrap, Acid Axolotl, Heart Moth | Pressure Crab, Rose Panther, Toxic Toucan | Cupid Swan, Acid Hydra, Venus Empress |
| Mars | Dust Bunny, Potato Pal, Little Martian | Red Rover, Mars Meerkat, Canyon Goat | Rust Camel, Dune Dolphin, Colony Cow | Phobos Wolf, Deimos Bat, Sandstorm Stallion | Martian Tripod, Olympus Ram, War Elephant | Ares Lion, Mars Worm, Red Colossus |
| Jupiter | Cloud Puff, Gas Guppy, Balloon Bird | Storm Swallow, Fog Frog, Thunder Sheep | Helium Hippo, Breeze Fox, Blimp Whale | Lightning Eel, Ammonia Ape, Cyclone Cat | Red Spot Bear, Storm Stallion, Gas Giant | Jupiter Jellyfish, Tempest Dragon, Zeus Eagle |
| Saturn | Ring Worm, Hoop Hamster, Disc Duck | Halo Hedgehog, Saturn, Titan Tadpole | Ring Dancer, Orbit Otter, Record Rabbit | Halo Horse, Ice Ring Serpent, Juggler Monkey | Cassini Crane, Ring Master, Hula Hippo | Chronos Tortoise, Ring Dragon, Titan King |
| Uranus | Sideways Sheep, Ice Cube, Mint Mouse | Tilted Turtle, Frost Gecko, Slushie Seal | Rolling Panda, Methane Moose, Diamond Duck | Glacier Goat, Upside Sloth, Frozen Jester | Blizzard Bison, Mint Mammoth, Crystal Narwhal | Frost Giant, Tilted Titan, Glacier Griffin |
| Neptune | Bubble Fish, Sea Star, Tide Turtle | Coral Cat, Wave Penguin, Trident Crab | Storm Stingray, Deep Diver, Lantern Eel | Space Jelly, Abyss Angler, Siren Seal | Tsunami Tiger, Coral Colossus, Leviathan Lobster | Triton, Tidal Dragon, Kraken King |

Shared, Divine and rarer: the Moon has Selene Stag, Lunar Phoenix, Eclipse Dragon (Divine) and shares the rest with the Earth. The planets have Sun Chariot, Planet Turtle, Nebula Manta (Divine), Zodiac Dragon, Pulsar Panther, Solar Leviathan (Celestial), Dark Matter Cat, Wormhole Serpent, Antimatter Ram (Secret) and Big Bang Phoenix, Universe Turtle, Infinity Dragon (Transcendent).
