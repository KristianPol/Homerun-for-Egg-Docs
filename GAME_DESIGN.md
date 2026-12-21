# Homerun for Egg: Game Design

A Roblox simulator. Hit a baseball down a themed valley; where it stops, it turns into an egg that hatches an animal. Animals live in your stable, earn cash and make you train faster, so you hit farther and find rarer eggs.

Snapshot of place version 45, 2026-12-21, plus the pitching machine training added the same day. The code lives only in the Roblox place, not in this repo. If this document and the place disagree, the place is right: fix the document.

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

## 1. Core loop

1. Walk into the batting area. A short cinematic plays and the power bar appears.
2. Stop the arrow as close to the middle as possible.
3. The ball flies. Its distance decides the egg's theme and adds luck.
4. The egg hatches where the ball stopped. The animal goes to your stable and you get cash for the hit.
5. Train at the pitching machine, buy a luckier bat, make room for more animals, and hit again.

There are no rebirths, no trading, no offline earnings and no equipping of animals: every animal in the stable counts.

## 2. Hitting

**One plate for everybody.** Players pass through each other, and players inside the batting area can't see each other. Moving leaves the batting area at any stage; a ball already hit still lands and pays out. Asking to bat again before then puts the player next up, and the at-bat starts as soon as that ball has paid out. A full stable refuses the at-bat.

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

**The impact frame.** The player's own hit is held for 0.5 seconds with the Wooden bat and 0.1 longer with each better one, up to 1.2 seconds for Inferno and Galaxy. Celestial has the longest, 1.3 seconds, and it is never more (`impact` in `Config.Bats`): the camera cuts to the batter (from further back the better the bat, as its effects are bigger), who follows through in slow motion (`creep` in `BatPose`) while the bat's own burst flies. The ball pops a little off the bat, already the way it is going to fly, and hangs there, the screen shakes slightly, and then the ball goes. The burst is bigger the better the hit. In training, a Perfect hit gets a lighter one of 0.35 seconds: the camera leans in slightly. Only the batter and that ball are slowed: the machine keeps throwing, and the next buttons are see-through until just before they have to be hit. It is always over before the next ball can be hit, so these never overlap. Players with reduced motion get no close-up, shake or flash, and no hold in training.

**The ball.**

- Under 500 studs: it bounces twice, rolls and stops.
- It leaves the bat upward but fairly flat (`peak` and `leaves` in `BallPath`): about 43 degrees for a 30-stud hit, 25 at 500 studs and 20 at 2,000. The camera follows from above, so there is more valley than sky in view.
- 500 studs or more: it burns, slams into the ground, leaves a crater and stays there without bouncing or rolling. Fire grows with speed and is fullest near 2,000 studs.

**Luck of a hit** = bat luck x (1 + distance x 0.002) x zone luck.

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

**What hatches.** 222 animals. Each egg holds three classes of its own rarity:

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

**The hatch.** The egg only shakes; there is no side panel. The text above it starts at Common, "1 in 3", and climbs one rarity per shake until it reaches the real one. Rarer eggs shake more often but faster: about 3.4 seconds in total for a Common, 6.3 for a Transcendent. Mythical and rarer finds are announced to the whole server.

## 4. Stable and training

**Stable.** Every player gets one, in rows of four across from the batting area. More rows open by themselves when more players join.

- Holds 10 animals at level 1, and 2 more per level, up to 40 at level 16.
- The next level costs `250 * 2.5^(level - 1)` cash.
- Pays its animals' income every second while the owner is in the game.
- An animal sells for 60 seconds of its income, from the Stable window (button on the left) or the Sell Animals booth.

**Pitching machine.** Training runs along a lane across the front of the stable. Seen from the front, the machine is at the left end, the blue pad for the batter at the right end, and the upgrade sign behind the machine by the fence. Stepping on the pad puts the player in a fixed batting position; moving leaves it. Only the owner can train there.

- It starts with a ball every 1.25 seconds (0.8 per second). A Perfect adds 0.06 balls per second, a Good takes off 0.03 and a miss 0.12. It never gets slower than at the start, and never faster than a ball every 0.6 seconds. Stepping off starts over. The numbers are `pitchEvery`, `pitchFastest` and `pace` in `Tuning`.
- Every ball pays the same at any pace, so top speed earns about 2.1 times as much as the starting pace.
- Each ball arrives at a different spot, anywhere the bat can reach and a stretch further round than the last, where a ring closes on a big baseball button for 0.95 seconds. The bat meets the ball exactly at its button: the batter leans and reaches for it (`aim` in `BatPose`). Click or tap the button when the ring closes. Gamepads press L1, because they can't point.
- What a ball pays, compared with the full rate:

| Hit | Click, from the ring closing | Power | What it looks like |
|---|---|---|---|
| Perfect | within 0.08 s | 100% | the bat's full swing, the ball flies far away |
| Good | within 0.18 s | 75% | a small swing, a short hit |
| Miss, or no click at all | anything else | 50% | the ball hits the batter's head and stars circle it |

- The full swing is the same animation as at the plate: a new swing for a bat is made once, in `BatPose`, and chosen in `fullSwing` of `Controllers.BatMotion`. It has to meet the ball where the current one does.
- Standing by still pays half, on purpose: AFK training stays possible.
- Roblox disconnects players after 20 idle minutes, and a game can't stop that. So after 17.5 idle minutes (`afkMove` in `Tuning`) the player is told and moved to another server of the game, where the idle time starts over. Their save goes with them, and if they were training they are put back on their own pad and train on. It retries until it works; if public servers keep refusing, they get a new server of their own, and players in a private server go back to it. Each move counts as a new visit, so playtime rewards start over, and admin luck is lost. `Services.Afk` and `Controllers.Afk`; `/afk` in Studio moves the player at once.
- Balls are hit in the order they arrive, and one click counts for one ball. Clicks more than 0.4 seconds early are ignored.
- Full rate, per half second = `(floor(1.45^(level - 1)) + level - 1) * (1 + boosts of all animals in the stable)`, rounded. A Perfect hit pays 2.5 times that; parts of a power are carried over to the next ball.
- 20 levels. The next one costs `100 * 2.2^(level - 1)` cash, bought on the sign beside the machine.
- The machine changes its look every 4 levels.

**Golden ball.** One is thrown 6 to 12 seconds after the last one, or after its bonus ended. A Perfect hit on it doubles power for 3 to 5 seconds. The game deliberately doesn't show how long the bonus lasts.

## 5. Bats and economy

Bats are bought with cash at the Bat Shop booth. Each looks better, is luckier and has a slightly larger Perfect zone.

| Bat | Price | Luck |
|---|---|---|
| Wooden | free | x1 |
| Maple | 250 | x1.25 |
| Aluminum | 1,500 | x1.5 |
| Carbon | 8,000 | x2 |
| Candy | 40,000 | x2.5 |
| Golden | 200,000 | x3 |
| Crystal | 1,000,000 | x4 |
| Inferno | 6,000,000 | x5.5 |
| Galaxy | 40,000,000 | x7.5 |
| Celestial | 300,000,000 | x10 |

**Cash comes from** hits, stable income, selling animals, rewards and Robux packs. **It is spent on** bats, machine levels and stable levels. The 2x Money pass doubles hits and stable income, not sales or rewards.

## 6. Rewards and shop window

The HUD windows come from the UIverse kits, connected to this game's own server code.

- **Daily:** seven days, then it starts over: 1K cash, 1 spin, 10K, 2 spins, 50K, 3 spins, 250K.
- **Playtime**, counted per visit: 5 min 1K, 15 min 5K, 30 min 1 spin, 60 min 25K, 90 min 2 spins, 120 min 100K, 180 min 500K.
- **Lucky wheel:** 100 cash 30%, 1K 30%, 10K 24%, 100K 12%, 150K 4%. New players start with 1 spin, and everyone gets a free one every 30 minutes. The wheel picture and the odds shown in the shop must match `Config.Hud.Wheel`.
- **Codes:** one use per player. They are kept only on the server, in `CODES` at the top of `Services.Rewards`. Never copy them into this repo or a shared module.
- **Group reward:** 10K cash and 3 spins, once, for members of Eggsplosions Group. Players who aren't in it get Roblox's join prompt and the reward right after joining; a join request that has to be accepted gets a message to come back later. The server checks membership itself.
- **Top Donators board:** Robux donations in eight tiers, ranked E to SSS.
- **Settings:** Music and SFX sliders, each with its own mute button. They last until the player leaves the game.

Robux cash and spins lead to chance-based rewards, so players whose region restricts paid random items can't buy them. Keep that check.

## 7. Look, sound and map

- Every message to players uses one banner at the top of the screen, in front of all windows: red when something is refused, green when it worked. Client code calls `Ui.toast(text, bad)`; the kits fire `MainHUD.ShowToast`.
- Spending cash makes no sound of its own; only gains do.
- Colourful, vibrant and Christmas-themed: snow, lights and pines around the home square. Every valley section has its own theme and ground, so sections are easy to tell apart.
- Each section's 200 studs of hills and scenery are repeated five times, every second one turned around (`Decor.Farm`, `Farm2` to `Farm5`, and so on). `Controllers.Scenery` puts away what is more than about 2,000 studs from the camera. After changing a section's first stretch, its copies have to be made again.
- Fog hides the end of the valley. The current section's name is at the top of the screen (hidden while a window is open), and distance is shown while the ball flies.
- The plate is at the world origin. Balls fly toward -Z; the stables start at Z = 72.
- Fire is cartoon-style: solid outlined shapes in flat colours, no smoke textures. Landings throw chunks of earth and leave a crater, which goes when that player hits their next ball, or after 25 seconds.
- Animals, eggs and effects are built from parts by code (`AnimalFactory`, `EggFactory`, `Flames`).
- The training camera looks down from close behind the batter, so everywhere the bat can reach fills the middle of the screen, with the machine at the top (`EYE` and `TARGET` in `Controllers.Trainer`).
- Every bat has its own hit effect, shown in the impact frame and on Perfect hits in training: Wooden (a slam of wind), Maple (the same with a few red, orange and yellow maple leaves), Aluminum (sparks showering in every direction, bouncing and crackling), Carbon (black rocks with glowing cracks, streaks of lava and glowing shockwaves; no round pieces). Candy (a pink blast with a mint-striped shockwave, lollipops, mints, wrapped sweets and sprinkles), Golden (three golden shockwaves and beams of light, with a shower of coins and gems), Crystal (a crown of shiny crystals shooting out of the ball, with icy shockwaves, beams of light, diamond-shaped flashes and gleaming shards). Inferno (a whirlwind of fire around the ball's way, yellow at the root, over cracked ground, with sparks from white hot to barely glowing), Galaxy (space bends: rippling rings, light dragged in and flung out again, a spiral of stars and a glass lens behind the ball; in training a small galaxy with planets around it), Celestial (the ball gets golden-edged wings over a star turning in a circle on the ground, with swords of light coming down). In training Wooden, Maple and Crystal are kept small. Training uses fewer pieces than the plate, and fewer still when hits come fast. They are in `LOOKS` of `Controllers.HitFx`.
- Every hit begins with a slam in the bat's colours (`slam`): a solid blast right behind the ball, there and gone at once. In training it is smaller, and Wooden, Maple and Aluminum go without. At the plate a thick shockwave follows, slabs of ground are thrown up too, the camera is knocked back, the picture is stark black and white for a few frames, and a second blow follows as the ball leaves. Carbon, Golden, Crystal, Inferno and Celestial go without the glow around the ball and the second blow, because every one of them ends in its own way. The burst explodes faster than life and only then hangs in slow motion (`clock`).
- A hit at the plate adds the bat's finisher, a few huge shapes scaled by how good the hit is. The better the bat, the bigger everything is and the more beats the finisher has: Wooden (a cannon shot of wind with splinters), Maple (a giant maple leaf and a whirlwind of leaves), Aluminum (two big showers of sparks with a little lightning), Carbon (cracks in the ground, black rock breaking through, then two jets of lava), Candy (a giant lollipop and ribbons, then candy canes shooting out of the ground), Golden (a giant spinning coin, then towers of coins, then two fountains of coins out of the ground, while golden sparkles keep flying off the ball), Crystal (crystals along the ball's way, then a row of huge ones behind them, then the air behind the ball shatters like a window, while crystal keeps breaking off the ball), Inferno (one huge whirlwind of fire around the ball's way, yellow at the root, waves of fire that shoot up as they run out from the batter's feet, magma horns breaking out of the ground on both sides (`HORNS`) and burning rocks crashing down, then the whirlwind bursts wide open), Galaxy (a black hole in a giant galaxy while the view itself stretches, then planets whirling by, then space ripples and bursts), Celestial (the batter grows wings and a halo under a giant star, then swords of light, then whirling feathers, then the star on the ground in a circle of rising columns of light). With those last three the edges of the hitter's own screen glow too (`vignette`). Nothing big may cross the ball's way or cover the ball: giant things stand beyond the batter, the rest to the sides. They are in `FINISHERS` of `Controllers.HitFx`.
- Every kind of hit has its own sound, built for impact rather than realism: Perfect (a sharp bat crack with a deep thump behind it), Great (a lighter version of it), Good (punch and bat) and Weak (a thud). Training uses the same Perfect and Good. The recordings come from Roblox's library; they are kept short, with no rumble or debris after them, and the layers are set in `HITS` of `Controllers.Audio`. A player's own hits play at full volume, other players' from where they stand.
- Every ball lands with a ground slam: a deep hit, a rock and bursting earth, louder and deeper the farther it flew. Burning balls (500 studs or more) slam hardest.
- Eggs crack cleanly, not crunchily: one dry snap per shake, higher with every rarity, and a deeper snap with a breaking egg when they hatch.
- No bells when the ball crosses into a new section or while an egg opens. Mythical and rarer hatches still get their fanfare.
- Music is seven happy songs by APM Music from Roblox's own audio library, shuffled for each player (`Config.Music`). That licence covers use inside Roblox only.

## 8. Admins and name tags

**Admin panel.** The ADMIN button appears for anyone with rank 254 or higher in the group that owns the game. The server checks this on every request. It finds the group by itself, so it needs no ID.

- For one player or everyone: give cash, set power, extra luck until they leave, give an animal, choose the next egg.
- For one player: go to, bring, kick, ban for 1 day, 7 days or forever. Unban works by username.
- Admins can't kick or ban each other.

**Name tags** (UIverse kit) are separate and do need the group ID. Tags are Owner, Developer, Admin, Staff, YouTuber and Member. H opens the Roles panel.

## 9. IDs that must be added

Any entry left at `0` means "not set up". Paths are in the Roblox place. The game pass and all developer products below have been created on sale with custom 512x512 icons (source PNGs in `icons/`) and wired in; the group reward's group ID is set; the name tags' one is still `0`.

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

### Developer products, shop: 9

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

**The server decides, clients draw.** The server works out the arrow's height, distance, egg, animal and every payment. A client only says when it stopped the arrow, or how far off its click on a training ball was, and that is believed only if recent.

| Place in the game | Contents |
|---|---|
| `ReplicatedStorage.Shared.Config` | All balance numbers and content: `Tuning`, `Bats`, `Rarities`, `Zones`, `Eggs`, `Animals`, `Hud`, `Music`, `Worlds` |
| `ReplicatedStorage.Shared.Logic` | Rules without side effects, used by both sides: `HitMath`, `PowerBar`, `BallPath`, `RarityRoll`, `Hatch`, `Training`, `Pitching`, `Stable`, ... |
| `ReplicatedStorage.Shared.Net` | The one place where this game's remotes are named |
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
| Add animals | A line of exactly three names (60%, 30% and 10% class) under a rarity in `Config.Animals`, and their looks in `AnimalFactory` |
| Add a bonus to luck, money or power | `Stats.register(...)` from a service |
| Add a remote | Its name in `Net`; check every value and rate-limit it on the server |
| Give a bat its own hit effect | A function under its ID in `LOOKS` of `Controllers.HitFx` |
| Add a service or controller | A module with `start()`, and its name in that side's `Main`. Services using `Profile` callbacks come before `Profile` |
| Add something to the save | A default in `ProfileData.new()`. Raise `VERSION` and convert old saves only if existing data changes shape |

**Old names.** The save and the shop still call the pitching machine's level `dummy`, so existing progress carries over.

**Saving.** `Profiles_v1` holds each player's record, locked to one server, autosaved about every minute and on leaving. A record that can't be read is never overwritten: the player is asked to rejoin. Purchases are stored with their receipt before they are confirmed, so none is paid out twice. Other stores: `TopDonators_v1`, `OverheadTagRoles_v1`, `OverheadTagCustom_v1`.

Studio sessions don't save player progress, unless `ServerStorage` has the attribute `UseLiveSaves = true`, which writes to real players' records.

**Studio chat commands:** `/power 500`, `/cash 5000`, `/luck 50`, `/egg SpaceSecret`, `/animal Lion Giant Gold`, `/fill`.

## 11. Rules for working on the game

- The owner does the playtesting. After a change, hand over a short checklist of what to test.
- Work on the place through Roblox Studio in Edit mode. It is a Team Create place, so others may be editing.
- Keep the server in charge of every result and payment.
- Update the matching unit test with every change to a rule.
- Keep the UIverse credit in the kits.
- Update this document when the design changes.

## 12. Decisions already made

These were tried or considered, and the owner chose otherwise. Ask before bringing one back.

| Not this | But this |
|---|---|
| Several plates | One shared plate, players hidden from each other |
| Equipping animals | Every animal in the stable counts |
| An upgrade shop | Pitching machine, stable and bats are upgraded separately |
| Training while walking around | A fixed position at the pitching machine |
| A dummy that trains by itself | Timing hits on thrown balls; standing by pays half |
| A 2x circle popping up while training | A golden ball |
| Distance and luck flags or arches along the valley | Shown on screen as the ball flies |
| A hatching panel on the side | The egg shakes and the odds climb above it |
| Showing how long 2x power lasts | Not shown |
| Distance fixed by power | Timing and a random carry matter too |
| Skipping animations with a click | The wind-up, flight and hatch always play in full |
| Fire on every hit | Only from 500 studs |
| Burning balls that roll on | They stop dead in a crater |

## 13. Open points

- The name tags' group ID in section 9.
- The server size is still 60 players. With stables in rows of four, a smaller number probably fits better.
- Never tested: real purchases, saving across a rejoin, several players at once, phone layout, the move to another server when idle, joining the group from the reward button, the pitching machine training, the bat hit effects, the longer valley.
- Luck from distance was cut to a fifth on 2026-12-21, so the farthest hits give x21, the same as before the valley was made longer. How it plays is not tested yet.
- The unit tests were run in Edit mode on 2026-12-21: 155 of 157 passed. The two in `Announce_Test` need a running game, so they still have to be run there.
