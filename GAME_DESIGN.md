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

1. Walk into the batting area. A short cinematic plays while your luck dice are rolled, then the power bar appears.
2. Stop the arrow as close to the middle as possible.
3. The ball flies. Its distance decides the egg's theme and adds luck.
4. The egg hatches where the ball stopped. The animal goes to your stable and you get cash for the hit.
5. Train at the pitching machine, buy a luckier bat, make room for more animals, and hit again.

There are no rebirths, no trading and no equipping of animals: every animal in the stable counts.

**What brings players back and keeps them** is in [section 14](#14-keeping-players).

## 2. Hitting

**One plate for everybody.** Players pass through each other, and players inside the batting area can't see each other. Moving leaves the batting area at any stage; a ball already hit still lands and pays out. Asking to bat again before then puts the player next up, and the at-bat starts as soon as that ball has paid out. A full stable refuses the at-bat.

**Stepping up.** The first at-bat has a 4.9-second wind-up: camera cuts between black bars while the batter walks in and does a flourish. Hitting again without leaving takes 2.3 seconds. A player who stands at the plate for 60 seconds without swinging loses the turn.

**Luck dice.** While stepping up, the bat's dice are thrown on screen and slam down one by one, each multiplying the luck shown above them. Sixes burn gold. The server rolls them; the client only shows the result.

```
dice luck = all faces multiplied together
```

Eight sixes give x1,679,616. An earlier version took the square root of it (x1,296); whether the stronger dice stay is an open point (section 13). How many dice each bat rolls is in section 5.

**Power bar.** The arrow travels up and down at 0.9 bar lengths per second. The best spot is the middle. If nobody stops it for two turns (up and back down twice, about 4.4 seconds), the bat swings by itself with the arrow at the bottom, in the red: a Weak hit.

| Zone | Distance from the middle | Luck |
|---|---|---|
| Perfect | up to the bat's sweet spot (0.055 to 0.073 of the bar) | x1.5 |
| Great | up to 3 sweet spots | x1.2 |
| Good | up to 6 sweet spots | x1 |
| Weak | anything else | x1 |

**Distance**, clamped to 5 to 10,000 studs:

```
miss     = distance from the middle / 0.5        (0 to 1)
strength = 0.15 + 0.85 * (1 - miss)^1.6
distance = 126.5 * (power / 10)^0.3 * strength * carry
carry    = random, 0.9 to 1.1
```

Players start with 10 power. Ten times the power doubles the distance: 1,000 power gives about 500 studs, 100,000 power about 2,000, and about 22 million power reaches the end of the valley.

**The impact frame.** The player's own hit is held for 0.5 seconds with the Wooden bat and 0.1 longer with each better one, up to 1.2 seconds for Inferno and Galaxy. Celestial has the longest, 1.3 seconds, and it is never more (`impact` in `Config.Bats`): the camera cuts to the batter (from further back the better the bat, as its effects are bigger), who follows through in slow motion (`creep` in `BatPose`) while the bat's own burst flies. The ball pops a little off the bat, already the way it is going to fly, and hangs there, the screen shakes slightly, and then the ball goes. The burst is bigger the better the hit. In training, every hit of the player's own gets a lighter one of 0.35 seconds: the camera leans in slightly. It is always over before the next ball is hit, also at double speed. Players with reduced motion get no close-up, shake or flash, and no hold in training.

**Flash frames.** A hit of 85% strength or better adds a run of flash frames, like an anime blow (`Controllers.ImpactFrames`). For a moment each, the picture snaps to black ink, white, red or blue with speed lines, and the camera jumps to a new angle. There are 2 at 85% and one more for every 5%, up to 5 for a dead-on hit, then a last white one as the ball leaves. Only the hitter sees them, and never with reduced motion.

**The ball.**

- Under 500 studs: it bounces twice, rolls and stops.
- It leaves the bat upward but fairly flat (`peak` and `leaves` in `BallPath`): about 43 degrees for a 30-stud hit, 25 at 500 studs and 20 at 2,000.
- 500 studs or more: it burns, slams into the ground, leaves a crater and stays there without bouncing or rolling. Fire grows with speed and is fullest near 2,000 studs.
- The colour of the fire comes from the player's own power, not the distance. Below 1,000 power nothing burns.

| Power from | Fire |
|---|---|
| 1K | red |
| 10K | green |
| 100K | blue |
| 1M | purple, and it leaves rings of fire in the air |
| 10M | pink, with rings |
| 30M | rainbow, with rings |

**The flight camera.** A ball with a companion or luck dice stops in the air for a moment (`Logic.Journey`): the companion hits it on, then the dice roll. The hitter's camera (`Controllers.FlightCamera`) races after the ball off the bat, frames the companion's swing and circles the ball while the dice roll. Once the ball is let go, it swings round its side, lets it fly past the lens, circles it again, dives with it and waits on the ground for the landing. Short flights get fewer of these shots. Players with reduced motion get one calm move behind the ball instead.

**On screen.** While the ball flies, the distance, the luck so far and the section it is over count along. Beating your own record shows NEW BEST!

**Luck of a hit** = zone luck x dice luck, times boosts, events and admin luck. A bat's luck is in its dice, and distance doesn't add any.

**Cash of a hit** = distance / 10 x income of the egg's rarity x money multiplier, at least 1.

## 3. Valley, eggs and animals

The valley is 10,000 studs long: ten sections of 1,000 studs each, in this order.

Farm, Forest, Jungle, Savanna, Desert, Ocean, Candy Land, Volcano, North Pole, Outer Space.

The section where the ball stops decides the egg's theme. Luck decides its rarity. Every section has an egg of every rarity, with three looks (up to Rare, up to Mythical, above).

| Rarity | Chance at luck 1 | Income per second | Training boost | Animals |
|---|---|---|---|---|
| Common | the rest | 1 | 10% | 33 |
| Uncommon | 1 in 6 | 4 | 20% | 33 |
| Rare | 1 in 32 | 20 | 40% | 33 |
| Epic | 1 in 200 | 90 | 80% | 33 |
| Legendary | 1 in 1,000 | 400 | 150% | 24 |
| Mythical | 1 in 5,000 | 2,000 | 300% | 30 |
| Divine | 1 in 25,000 | 10,000 | 600% | 9 |
| Celestial | 1 in 100,000 | 60,000 | 1,200% | 9 |
| Secret | 1 in 1,000,000 | 400,000 | 2,500% | 9 |
| Transcendent | 1 in 10,000,000 | 5,000,000 | 6,000% | 9 |

Luck multiplies every chance except Common's. The rarest tiers are filled first, so high luck squeezes out the common end.

**What hatches.** 222 animals, each at home in one or more sections: a Farm egg gives farm animals, a North Pole egg arctic ones. Where a section has none of that rarity, any animal of the rarity can come out. Each egg holds three classes of its own rarity:

| Class chance | Income | Training boost |
|---|---|---|
| 60% | x1 | x1 |
| 30% | x1.5 | x1.25 |
| 10% | x3 | x1.6 |

Every animal also rolls a size and a mutation. All multipliers stack.

| Size | Chance | Scale | Income | Training boost |
|---|---|---|---|---|
| Normal | 80% | 1 | x1 | x1 |
| Big | 14% | 1.4 | x2 | x1.25 |
| Huge | 5% | 2 | x5 | x1.6 |
| Giant | 1% | 3 | x15 | x2.5 |

| Mutation | Chance | Income | Training boost |
|---|---|---|---|
| None | 89% | x1 | x1 |
| Silver | 8% | x2 | x1.25 |
| Gold | 2% | x5 | x1.6 |
| Diamond | 0.9% | x15 | x2.5 |
| Rainbow | 0.1% | x50 | x4 |

**The hatch.** There is no side panel: everything happens at the egg. It starts small and Common, "1 in 3", swells and pops into a larger, rarer egg, one rarity at a time, until it reaches the real one. If the animal inside is Big, Huge or Giant, the egg then keeps growing once for each of those sizes, with that size's odds. The text above it shows the chance of getting that far. What is inside was already rolled when the ball was hit.

- From the ball stopping to the end it takes about 3.4 seconds for a Common and 9 for a Transcendent, plus 0.75 for every size above Normal (`Logic.HatchShow`).
- The player's own hatch has a camera of its own (`Controllers.RevealCamera`). It glides for the first rarities, cuts to a new angle at every jump from Legendary on, creeps in while the egg strains, and sweeps around the animal at the end. It never gives away what is still to come.
- Effects unlock with rarity: a darkened screen between black bars from Epic, light out of the egg and confetti from Legendary, a pillar of light from Divine and rainbow colours for Transcendent.
- Mythical and rarer finds are announced to the whole server.

## 4. Stable and training

**Stable.** Every player gets one, around the open square behind the batting area: two on each side and four along the back, all facing the middle. Their places are in `StableMap`. There are eight, so a server holds 8 players; raising the server size means adding places first.

- Holds 10 animals at level 1, and 2 more per level, up to 40 at level 16.
- The next level costs `250 * 2.5^(level - 1)` cash.
- Pays its animals' income every second while the owner is in the game.
- An animal sells for 60 seconds of its income, from the Inventory or the Sell Animals booth.
- The animals roam the stable, and everyone can see everyone's.
- **Inventory** (button on the left, B, or Y on a gamepad): everything the player owns, in four tabs that work the same way: a grid, the chosen thing beside it, and a green tick on what is in use. PETS has every animal with its income and training boost, strongest first, choosing the companion, selling, more room, and two shortcuts, MY STABLE and GO HIT!, that take the player there at once. SKINS, BALLS and TITLES show only what the player owns, to wear or take off.
- **Sell Animals booth:** equal animals share a row, and one button sells all ordinary ones: Common and Uncommon animals of Normal size without a mutation.
- Selling anything else asks SURE? first, in both places.

**Pitching machine.** Training runs along a lane across the front of the stable. Seen from the front, the machine is at the left end, the blue pad for the batter at the right end, and the upgrade sign behind the machine by the fence. Stepping on the pad puts the player in a fixed batting position; moving leaves it. Only the owner can train there.

- Training runs by itself: a ball comes every second (`pitchEvery` in `Tuning`), the batter hits every one, and every one pays the full rate. There is nothing to time, so AFK training is possible on purpose.
- Each ball arrives at a different spot, anywhere the bat can reach and a stretch further round than the last. The batter leans and reaches for it (`aim` in `BatPose`).
- **2x circle.** Every 5 seconds a circle pops up somewhere on the screen for 4 seconds, with a ring closing in on it. Click or tap it, or press L1 on a gamepad, and the machine throws twice as fast for 2 seconds. The numbers are `boostGap`, `boostShown`, `boostLasts` and `boostSpeed` in `Tuning`.
- The full swing is the same animation as at the plate: a new swing for a bat is made once, in `BatPose`, and chosen in `fullSwing` of `Controllers.BatMotion`. It has to meet the ball where the current one does.
- Roblox disconnects players after 20 idle minutes, and a game can't stop that. So after 17.5 idle minutes (`afkMove` in `Tuning`) the player is told and moved to another server of the game, where the idle time starts over. Their save goes with them, and if they were training they are put back on their own pad and train on. It retries until it works; if public servers keep refusing, they get a new server of their own, and players in a private server go back to it. Each move counts as a new visit, so playtime rewards start over, and admin luck is lost. `Services.Afk` and `Controllers.Afk`; `/afk` in Studio moves the player at once.
- Full rate, per half second = `(floor(1.45^(level - 1)) + level - 1) * (1 + boosts of all animals in the stable)`, rounded. A ball pays twice that; parts of a power are carried over to the next ball.
- 20 levels. The next one costs `100 * 2.2^(level - 1)` cash, bought on the sign beside the machine.
- The machine changes its look every 4 levels.

## 5. Bats and economy

Bats are bought with cash at the Bat Shop booth. Each looks better, rolls one more luck die, has a slightly larger Perfect zone and holds its impact frame longer.

| Bat | Price | Dice | Best dice luck |
|---|---|---|---|
| Wooden | free | 2 | x36 |
| Maple | 250 | 3 | x216 |
| Aluminum | 1,500 | 4 | x1,296 |
| Carbon | 8,000 | 5 | x7,776 |
| Candy | 40,000 | 6 | x46,656 |
| Golden | 200,000 | 7 | x279,936 |
| Crystal | 1,000,000 | 8 | x1,679,616 |
| Inferno | 6,000,000 | 9 | x10,077,696 |
| Galaxy | 40,000,000 | 10 | x60,466,176 |
| Celestial | 300,000,000 | 11 | x362,797,056 |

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

## 6. Rewards and shop window

**Season pass** (Pass button, top left). 30 tiers with a free and a paid lane. The first season, Christmas, runs from 22 December 2026 to 22 January 2027, midnight UTC. All of it is in `Config.Season`. The window's Christmas look (snow, lights, candy stripes, colours) is in `Controllers.PassTheme`; a new season needs its own.

- **Points** come only from quests. Everyone starts at tier 1, so its reward can be claimed right away. Tiers 2 to 5 cost 5 points each, then 8, 11, 14, 17 and 20 for each next five: 370 in total.
- **Quests** are the same for everyone and pay by themselves: 1 hourly (2 points), 3 daily (3 each, new at 00:00 UTC), 3 weekly (15 each, new on Monday) and 5 for the whole season (8 each, done once). They ask for hits, Perfect hits, rarities, sizes, mutations, 2x circles or sales, or two of those at once. Standing at the pitching machine alone never counts, and nothing depends on distance or cash. Every daily, weekly and season quest together reaches tier 30 in about 21 days.
- **Adding quests while a season runs:** progress is saved by a quest's place in its hour, day or week, so a changed list could pay twice. Give new ones a `from`: a Monday after the update. The ones added in December start on 28 December 2026. Never reorder a season's own quests.
- **Rewards:** boosts, cash and looks, no spins. Cash is what the player's own stable makes in 3 to 13 minutes, without a running cash boost (twice that in the paid lane), with a small minimum per tier. The best rewards are in the paid lane.
- **Boosts** (`Logic.Boosts`): 2x Luck, 2x Training (twice the power gained from training, not twice the power a player has; `Power` in the code) or 2x Cash, for 10 minutes in the free lane and 20 or 30 in the paid one. They start when claimed. The same kind adds time and never gets stronger; different kinds run together. Time only passes while the player is in the game, and is saved. The screen counts them down above the bat's line.
- **Tiers for Robux:** 1 for 49 or 5 for 199. They keep the progress towards the next tier, and aren't offered when fewer tiers are left. Bought tiers that can't be used count for the next season.
- **The paid lane** costs 399 Robux and is bought again each season. Buying it late opens every tier already reached. It is a developer product, because a game pass would last forever. A payment that can't be used yet counts for the next season.
- **At the end of a season,** rewards that were reached but not claimed are given automatically, and points start over.
- **A new season** is a new line in `seasons`, with an ID never used before, and new rewards in the lanes.

The HUD windows come from the UIverse kits, connected to this game's own server code.

- **Daily:** seven days, then it starts over: 1K cash, 1 spin, 10K, 2 spins, 50K, 3 spins, 250K.
- **Playtime**, counted per visit: 5 min 1K, 15 min 5K, 30 min 1 spin, 60 min 25K, 90 min 2 spins, 120 min 100K, 180 min 500K.
- **Lucky wheel:** 100 cash 30%, 1K 30%, 10K 24%, 100K 12%, 150K 4%. New players start with 1 spin, and everyone gets a free one every 30 minutes. The wheel picture and the odds shown in the shop must match `Config.Hud.Wheel`.
- **Codes:** one use per player. They are kept only on the server, in `CODES` at the top of `Services.Rewards`. Never copy them into this repo or a shared module.
- **Group reward:** 10K cash and 3 spins, once, for members of Eggsplosions Group. Players who aren't in it get Roblox's join prompt and the reward right after joining; a join request that has to be accepted gets a message to come back later. The server checks membership itself.
- **Top Power and Top Money boards:** the ten best players of the whole game, in the home square. Players in the server are up to date within 5 seconds; everybody else is stored and read every 2 minutes. The player list shows cash and power too. In Studio the boards only show players who are there.
- **Top Donators board:** Robux donations in eight tiers, ranked E to SSS.
- **Donation shows,** seen by the whole server and bigger with the amount: every donation drops a crate by parachute with the donor's picture, 500 Robux adds a blimp and confetti, 1,000 a rocket and fireworks, 10,000 a falling meteor.
- **Settings:** Music and SFX sliders, each with its own mute button. They last until the player leaves the game.

Robux cash and spins lead to chance-based rewards, so players whose region restricts paid random items can't buy them. That includes the season pass and its tiers, which hold cash and luck. Bat skins are always the same item, so everyone can buy them. Keep that check.

## 7. Look, sound and map

**Controls**

| Action | Keyboard and mouse | Gamepad | Touch |
|---|---|---|---|
| Swing | left click or E | R2 | tap |
| Leave the plate or training | move | move | move |
| Inventory | B | Y | button |
| 2x circle | click it | L1 | tap it |
| Close a window | its X | B | its X |
| Roles panel, if allowed | H | - | its button |

- One window is open at a time. While one is open nothing counts as a swing, and while batting the menus step aside. Screens shorter than 500 pixels (phones) get a tighter layout that keeps the thumbstick and jump button free.

- Every message to players uses one banner at the top of the screen, in front of all windows: red when something is refused, green when it worked. Client code calls `Ui.toast(text, bad)`; the kits fire `MainHUD.ShowToast`.
- Spending cash makes no sound of its own; only gains do.
- Colourful, vibrant and Christmas-themed: snow, lights and pines around the home square, which is called Christmas Village. Every valley section has its own theme and ground, so sections are easy to tell apart.
- The hills around Christmas Village carry 26 little snowy houses with lit windows, fairy lights and smoking chimneys, plus Santa's workshop and the igloo; two hill sections on each side are turned to close off the back. The houses are in `Surroundings.VillageHouses` and have no collision. The lobby from before it was made smaller is in `ServerStorage.LobbyBackup2`.
- The space around the spawn stays plain, so a new player sees the red carpet, the plate and the field first. Decorations belong around the square and on the hills. What was cleared away is in `ServerStorage.SpawnDecorRemoved`.
- Santa's sleigh flies a lap around the lobby every 32 seconds, and five little trains share one closed railway around the big tree, the three snowmen and the tree in the square. `Controllers.Rides` moves them on each player's device. They have no collision, so they never block anyone. Two are passenger trains (red, and a blue streamliner) with some windows lit and some dark, one carries coal, one carries logs, a tank and parcels, and one is made of candy. Every stop has a tiny station with tiny people, who stroll along the platform, go in and out of the station house (`Shared.Logic.StationWalk`), and stop to hop while a train is there. Each train waits 5 seconds at every station, at its own moment. The trains go underground wherever the line meets the red path. The line itself is in `Shared.Logic.RailRoute`; if a stop changes, the rails, stations and tunnel mouths must be laid again and `RailRoute_Test` must still pass, which also checks that trains never meet.
- The hills, stalls and board frames are built from Stud Pack V1 (Creator Store 128071741625902, by Gaelrivera135); its stud materials are in `MaterialService.StudPack`. Every hill is a cliff in its section's rock colour (chocolate in Candy Land, lava cracks in Volcano, ice at the North Pole) under an overhanging top, with snow along the edge except in Volcano and Outer Space. The stalls have candy-striped awnings, red for bats and green for selling, with snow and lights. The old hills and stalls are in `ServerStorage.MapBackup`.
- Each section's 200 studs of hills and scenery are repeated five times, every second one turned around (`Decor.Farm`, `Farm2` to `Farm5`, and so on). `Controllers.Scenery` puts away what is more than about 2,000 studs from the camera. After changing a section's first stretch, its copies have to be made again.
- Fog hides the end of the valley. The current section's name is at the top of the screen (hidden while a window is open), and distance is shown while the ball flies.
- The plate is at the world origin. Balls fly toward -Z; the side stables start at Z = 36, the back row's fronts are at Z = 128 and the lobby ends at Z = 178.
- Fire is cartoon-style but layered: a soft glow, curved flames that run from a pale hot core to a deep edge in the player's own fire colour, then licks of flame, embers and a little smoke streaming off the back. It follows the ball: long and flat at full speed, short and standing up while the ball hangs in the air, with small bursts now and then. It must never cover the ball, also seen from behind. Landings throw chunks of earth and leave a crater, which goes when that player hits their next ball, or after 25 seconds.
- Animals, eggs and effects are built from parts by code (`AnimalFactory`, `EggFactory`, `Flames`).
- Every animal from Mythical up has a body and pose of its own, so it can be told by its outline alone; the others share a few body shapes. Divine ones have one large radiant feature, Celestial ones floating planets and stars, Secret ones are dark or ghostly with a broken outline, and Transcendent ones are the grandest. Limits at Normal size (blocks, longest side): Mythical 70 and 8 studs; Divine, Celestial and Secret 85 and 9; Transcendent 100 and 10. `AnimalBodies_Test` checks them.
- The training camera looks down from close behind the batter, so everywhere the bat can reach fills the middle of the screen, with the machine at the top (`EYE` and `TARGET` in `Controllers.Trainer`).
- Every bat has its own hit effect, shown in the impact frame and on every hit in training: Wooden (a slam of wind), Maple (the same with a few red, orange and yellow maple leaves), Aluminum (sparks showering in every direction, bouncing and crackling), Carbon (black rocks with glowing cracks, streaks of lava and glowing shockwaves; no round pieces). Candy (a pink blast with a mint-striped shockwave, lollipops, mints, wrapped sweets and sprinkles), Golden (three golden shockwaves and beams of light, with a shower of coins and gems), Crystal (a crown of shiny crystals shooting out of the ball, with icy shockwaves, beams of light, diamond-shaped flashes and gleaming shards). Inferno (a whirlwind of fire around the ball's way, yellow at the root, over cracked ground, with sparks from white hot to barely glowing), Galaxy (space bends: rippling rings, light dragged in and flung out again, a spiral of stars and a glass lens behind the ball; in training a small galaxy with planets around it), Celestial (the ball gets golden-edged wings over a star turning in a circle on the ground, with swords of light coming down). In training Wooden, Maple and Crystal are kept small. Training uses fewer pieces than the plate, and fewer still when hits come fast. They are in `LOOKS` of `Controllers.HitFx`.
- Every hit begins with a slam in the bat's colours (`slam`): a solid blast right behind the ball, there and gone at once. In training it is smaller, and Wooden, Maple and Aluminum go without. At the plate a thick shockwave follows, slabs of ground are thrown up too, the camera is knocked back, a hit of 85% or better gets its flash frames (section 2), and a second blow follows as the ball leaves. Carbon, Golden, Crystal, Inferno and Celestial go without the glow around the ball and the second blow, because every one of them ends in its own way. The burst explodes faster than life and only then hangs in slow motion (`clock`).
- A hit at the plate adds the bat's finisher, a few huge shapes scaled by how good the hit is. The better the bat, the bigger everything is and the more beats the finisher has: Wooden (a cannon shot of wind with splinters), Maple (a giant maple leaf and a whirlwind of leaves), Aluminum (two big showers of sparks with a little lightning), Carbon (cracks in the ground, black rock breaking through, then two jets of lava), Candy (a giant lollipop and ribbons, then candy canes shooting out of the ground), Golden (a giant spinning coin, then towers of coins, then two fountains of coins out of the ground, while golden sparkles keep flying off the ball), Crystal (crystals along the ball's way, then a row of huge ones behind them, then the air behind the ball shatters like a window, while crystal keeps breaking off the ball), Inferno (one huge whirlwind of fire around the ball's way, yellow at the root, waves of fire that shoot up as they run out from the batter's feet, magma horns breaking out of the ground on both sides (`HORNS`) and burning rocks crashing down, then the whirlwind bursts wide open), Galaxy (a black hole in a giant galaxy while the view itself stretches, then planets whirling by, then space ripples and bursts), Celestial (the batter grows wings and a halo under a giant star, then swords of light, then whirling feathers, then the star on the ground in a circle of rising columns of light). With those last three the edges of the hitter's own screen glow too (`vignette`). Nothing big may cross the ball's way or cover the ball: giant things stand beyond the batter, the rest to the sides. They are in `FINISHERS` of `Controllers.HitFx`.
- Every kind of hit has its own sound, built for impact rather than realism: Perfect (a sharp bat crack with a deep thump behind it), Great (a lighter version of it), Good (punch and bat) and Weak (a thud). Training always uses the Perfect one. The recordings come from Roblox's library; they are kept short, with no rumble or debris after them, and the layers are set in `HITS` of `Controllers.Audio`. A player's own hits play at full volume, other players' from where they stand.
- Every ball lands with a ground slam: a deep hit, a rock and bursting earth, louder and deeper the farther it flew. Burning balls (500 studs or more) slam hardest.
- Eggs crack cleanly, not crunchily: one dry snap per shake, higher with every rarity, and a deeper snap with a breaking egg when they hatch.
- The luck dice rattle while they spin, clack as each one lands, and end in a punch.
- No bells when the ball crosses into a new section or while an egg opens. Mythical and rarer hatches still get their fanfare.
- Music is seven classical pieces played by orchestras (Mozart, Tchaikovsky, Grieg, Beethoven and Handel, no remixes) by APM Music from Roblox's own audio library, shuffled for each player (`Config.Music`). That licence covers use inside Roblox only.

## 8. Admins and name tags

**Admin panel.** The ADMIN button appears for anyone with rank 254 or higher in the group that owns the game. The server checks this on every request. It finds the group by itself, so it needs no ID.

- For one player or everyone: give cash, set power, extra luck until they leave, give an animal, choose the next egg. Amounts can be typed as `5000`, `2.5m`, `3 Svqt`, `1e256` or `10^256`.
- For one player: go to, bring, kick, ban for 1 day, 7 days or forever. Unban works by username.
- Admins can't kick or ban each other.
- **TEST tab,** for trying out features on one player at a time, in Studio and in the live game: hold or own any bat, wear or own any skin, choose the dice or the exact pet of the next hit, add season points, give every boost for 5 minutes, own every ball, title and decoration, open the paid lane, start one's own pass over, set the level of the pitching machine or the stable, 10 spins, make the daily and playtime rewards ready, fill the stable, move to another server like an idle player, start the next server event for a minute, bring the server goal to its last hit, pretend 8 hours away, and fill a page of the book. What it gives is real and is saved.
- Donation shows can be played from the TEST tab in Studio only, so real players never see a donation nobody made. An admin can only reset their own season pass, because a reset takes away a paid lane.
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

### Game pass: 1

In `ReplicatedStorage.Shared.Config.Hud`, `Products.<key>.Id`.

| Key | Gives | Price | ID |
|---|---|---|---|
| `x2Money` | 2x cash from hits and stable income, forever | 199 | `2130546346` |

### Developer products, shop: 12

Same file and field as the game pass.

| Key | Gives | Price | ID |
|---|---|---|---|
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
| `ReplicatedStorage.Shared.Logic` | Rules without side effects, used by both sides: `HitMath`, `PowerBar`, `BallPath`, `RarityRoll`, `Dice`, `Hatch`, `HatchShow`, `NumberFormat`, `Training`, `Pitching`, `Stable`, ... |
| `ReplicatedStorage.Shared.Net` | The one place where this game's remotes are named |
| `ReplicatedStorage.Shared.AnimalFactory` | Builds any animal, with its size and mutation; holds the looks up to Legendary |
| `ReplicatedStorage.Shared.AnimalBodies` | The bodies from Mythical up, one function per animal in a module per tier, drawn with the helpers in `Shapes` |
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
| Add animals | A line of exactly three names (60%, 30% and 10% class) under a rarity in `Config.Animals`, and their looks in `AnimalFactory`; from Mythical up, a body for each in that tier's module of `AnimalBodies` instead |
| Add a bonus to luck, money or power | `Stats.register(...)` from a service |
| Add a bat skin | An entry in `Config.Skins`; for Robux also a product in `Config.Hud`, for the pass also a tier in `Config.Season` |
| Add a remote | Its name in `Net`; check every value and rate-limit it on the server |
| Give a bat its own hit effect | A function under its ID in `LOOKS` of `Controllers.HitFx` |
| Add a service or controller | A module with `start()`, and its name in that side's `Main`. Services using `Profile` callbacks come before `Profile` |
| Add something to the save | A default in `ProfileData.new()`. Raise `VERSION` and convert old saves only if existing data changes shape |

**Old names.** The save and the shop still call the pitching machine's level `dummy`, so existing progress carries over.

**Saving.** `Profiles_v1` holds each player's record, locked to one server, autosaved about every minute and on leaving. A record that can't be read is never overwritten: the player is asked to rejoin. Purchases are stored with their receipt before they are confirmed, so none is paid out twice. Other stores: `TopPower_v1`, `TopMoney_v1`, `TopDonators_v1`, `OverheadTagRoles_v1`, `OverheadTagCustom_v1`.

Studio sessions don't save player progress, unless `ServerStorage` has the attribute `UseLiveSaves = true`, which writes to real players' records.

**Studio chat commands:** `/power 500`, `/cash 5000` (or `1e256`), `/luck 50`, `/egg SpaceSecret`, `/animal Lion Giant Gold`, `/fill`, `/afk`, `/points 50`, `/skin Santa`, `/season pass` (the paid lane for free), `/season reset`.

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
| Equipping animals | Every animal in the stable counts |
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
- Never tested: the season pass with its boosts and bought tiers, bat skins, balls, titles and stable decorations in a running game, real purchases, saving across a rejoin, several players at once, phone layout, the move to another server when idle, joining the group from the reward button, the pitching machine training, the bat hit effects, the longer valley, amounts above 10^15 on the boards and in Roblox's own player list.
- **Pace.** With the current dice, a simulated player who hits once a minute, trains the rest and buys everything at once has every upgrade after 12 to 28 minutes. Real players are slower, but goals run out early. Softer dice or higher prices are to be decided after the team has played.
- Never tested in a running game: everything in section 14.
- The unit tests were run in Edit mode on 2026-12-22, after section 14 was built: all 246 that can run there passed. `Announce_Test` and `FlightCamera_Test` need a running game and still have to be run there.

## 14. Keeping players

**First visit.** A line under the area's name and an arrow lead through three steps: hit a ball, train to 40 power, buy the Maple bat. The steps are read from the profile (`Shared.Logic.Goals`), so nothing is saved for them. The offers, shop, daily, codes, wheel, playtime, pass and book buttons appear once the first animal has hatched.

**Next goal.** After the guide the same line shows what the player is closest to: the next bat, machine level, stable level or section. When everything is bought, it is the page of the book closest to full.

**Animal book** (Book button). All 222 animals, a page for every rarity. Missing ones are dark shapes with the section they live in. Animals hatched before the book existed count.

| Share of a page | Reward |
|---|---|
| 25% | 2x Cash, 5 min |
| 50% | 2x Training, 10 min |
| 75% | 2x Luck, 10 min |
| 100% | +5% cash and training for good, and a title |

**Aiming** (AIM in the book). A player can pick any section their best hit has reached, and hits that would go farther land in its far half. Without it the book can't be filled, because strong players always reach Outer Space. A weaker bat finds more of the common animals. In the simulation 30 hours gave about 200 of the 222 animals with aiming, and about 30 without.

**While away.** The stable earns 25% of its normal income for up to 8 hours, shown in a Welcome Back window. Less than 5 minutes away doesn't count, so neither does the move of idle players. The 2x Money pass and full book pages count; boosts, events and friends don't.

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
