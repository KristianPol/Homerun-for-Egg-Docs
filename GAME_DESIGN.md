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

**One plate for everybody.** Players pass through each other, and players inside the batting area can't see each other. Moving leaves the batting area at any stage; a ball already hit still lands and pays out. A full stable refuses the at-bat.

**Power bar.** The arrow travels up and down at 0.9 bar lengths per second. The best spot is the middle.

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

**The impact frame.** The player's own hit is held for 0.7 seconds: the camera cuts to the batter, the bat's own burst keeps flying off the ball in slow motion, the screen shakes slightly, and then the ball goes. The burst is bigger the better the hit, and a Perfect also flashes the picture. Players with reduced motion get no close-up, shake or flash.

**The ball.**

- Under 500 studs: it bounces twice, rolls and stops.
- 500 studs or more: it burns, slams into the ground, leaves a crater and stays there without bouncing or rolling. Fire grows with speed and is fullest near 2,000 studs.

**Luck of a hit** = bat luck x (1 + distance x 0.01) x zone luck.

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

- It throws a ball every 1.25 seconds. Each arrives at a different spot, where a ring closes on a big baseball button for 0.95 seconds. Click or tap the button when the ring closes. Gamepads press L1, because they can't point.
- What a ball pays, compared with the full rate:

| Hit | Click, from the ring closing | Power | What it looks like |
|---|---|---|---|
| Perfect | within 0.08 s | 100% | the bat's full swing, the ball flies far away |
| Good | within 0.18 s | 75% | a small swing, a short hit |
| Miss, or no click at all | anything else | 50% | the ball hits the batter's head and stars circle it |

- The full swing is the same animation as at the plate: a new swing for a bat is made once, in `BatPose`, and chosen in `fullSwing` of `Controllers.BatMotion`. It has to meet the ball where the current one does.
- Standing by still pays half, on purpose: AFK training stays possible.
- Clicks more than 0.4 seconds early are ignored.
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
- **Group reward:** 10K cash and 3 spins, once. Closed until the group ID is set (section 9).
- **Top Donators board:** Robux donations in eight tiers, ranked E to SSS.
- **Settings:** Music and SFX sliders.

Robux cash and spins lead to chance-based rewards, so players whose region restricts paid random items can't buy them. Keep that check.

## 7. Look, sound and map

- Colourful, vibrant and Christmas-themed: snow, lights and pines around the home square. Every valley section has its own theme and ground, so sections are easy to tell apart.
- Each section's 200 studs of hills and scenery are repeated five times, every second one turned around (`Decor.Farm`, `Farm2` to `Farm5`, and so on). `Controllers.Scenery` puts away what is more than about 2,000 studs from the camera. After changing a section's first stretch, its copies have to be made again.
- Fog hides the end of the valley. The current section's name is at the top of the screen, and distance is shown while the ball flies.
- The plate is at the world origin. Balls fly toward -Z; the stables start at Z = 72.
- Fire is cartoon-style: solid outlined shapes in flat colours, no smoke textures. Landings throw chunks of earth and leave a crater.
- Animals, eggs and effects are built from parts by code (`AnimalFactory`, `EggFactory`, `Flames`).
- Every bat has its own hit effect, shown in the impact frame and on Perfect hits in training: Wooden (a slam of wind), Maple (the same with a few red, orange and yellow maple leaves), Aluminum (metal sparks), Carbon (black shards and glowing molten coal). The other six share a plain burst until they get theirs. They are in `LOOKS` of `Controllers.HitFx`.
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

Any entry left at `0` means "not set up". Paths are in the Roblox place. The game pass and all developer products below have been created on sale with custom 512x512 icons (source PNGs in `icons/`) and wired in; the two group ID fields are still `0`.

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
| `ReplicatedStorage.Shared.Config.Hud` | `GroupId` | the group reward | no |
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
| Fire on every hit | Only from 500 studs |
| Burning balls that roll on | They stop dead in a crater |

## 13. Open points

- The two group IDs in section 9 (monetization IDs and prices are set).
- The server size is still 60 players. With stables in rows of four, a smaller number probably fits better.
- Never tested: real purchases, saving across a rejoin, several players at once, phone layout, the pitching machine training, the bat hit effects, the longer valley.
- The luck formula was not changed for the longer valley, so the farthest hits now give x101 luck from distance, not x21.
- Six bats still need their own hit effect: Candy, Golden, Crystal, Inferno, Galaxy, Celestial.
- The unit tests were run in Edit mode on 2026-12-21: 143 of 145 passed. The two in `Announce_Test` need a running game, so they still have to be run there.
