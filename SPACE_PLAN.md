# Plan: Moon areas and the solar system

Working plan for the big space update (asked for on 2026-12-23). Each phase leaves the place working, and is checked before the next one starts. Finished parts move into `GAME_DESIGN.md`; this file goes away at the end.

## Decided

- All 9 Moon areas, then 7 planets: Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune.
- 18 animals for each area: 3 per rarity from Common to Mythical. A few shared ones from Divine up.
- A ball that would come down between two planets lands on an asteroid that passes just there. It looks like the planet before it and has that planet's eggs.
- After the last Moon area: the ball flies into the core, the screen goes white, the Moon explodes, then the planets go by from Mercury on (no Earth). About as long as the trip from the Earth to the Moon (7 s).
- Both trips are shown in full once per session, and again after rejoining. Otherwise a short hop.
- Earth 1.5 hours, Moon 2 hours, solar system 3 hours. The Celestial Bat comes at about the end of the Earth. More bats later.
- Old saves: power is converted, so everybody hits about as far as before. Animals, bats and cash stay.

## Layout

| Part | Distance | Real length |
|---|---|---|
| Earth, 9 sections and the village | 0 to 10,000 | 1 to 1 |
| Moon, 9 areas of 10,000 | 10,000 to 100,000 | 1 to 5 |
| Gap (10,000), then a planet (100,000), 7 times | 100,000 to 870,000 | 1 to 10 |

A gap belongs to the section before it. All space scenes use the same stretch of the world, one at a time, on the player's own screen; balls of players in another scene are hidden there.

## Phases

- [ ] **1. Rules.** `Zones` (25 sections, gaps), `Globe` (scenes), `Voyage` (which trips a hit shows, and how long), `BallPath`, `Journey`, server memory of the trips seen, `Aim`. Tests.
- [ ] **2. Balance.** Simulation with the game's modules, new `Reach`, prices of bats, machine and stable, pay per section, conversion of old saves. Tests.
- [ ] **3. Eggs.** 3 looks for each new section.
- [ ] **4. Scenery.** 9 Moon areas, 7 planets, asteroids; own fog, sky and light. Jupiter very gassy.
- [ ] **5. Trips.** Core cutscene, short hop, once per session.
- [ ] **6. Animals.** About 270 bodies, section by section, each looked at.
- [ ] **7. Menus.** Area name, Index, hunting, goals, admin with 25 sections.
- [ ] **8. Finish.** All tests, docs, checklist for playing.

## Animals

In every row the 60%, 30% and 10% class. Names in *italics* are the old space animals, which move to the area that fits them.

| Section | Common | Uncommon | Rare | Epic | Legendary | Mythical |
|---|---|---|---|---|---|---|
| Landing Site | Space Pug, *Cool Star*, Helmet Hermit | Rover Crab, Moon Buggy, *Little Rocket* | Flag Goat, Parachute Penguin, *Astro Hamster* | Golf Gopher, Capsule Snail, Lunar Lobster | Rocket Rhino, Orbit Eagle, Shuttle Shark | Lunar Lion, Apollo Horse, Crater Dragon |
| Cheese Craters | *Moon Cheese*, Nacho Newt, Cheese Chick | Cracker Crab, Swiss Mole, Pretzel Snake | Fondue Frog, Feta Sheep, Mozzarella Moose | Pizza Turtle, Cheddar Cheetah, Macaroni Octopus | Brie Bear, Parmesan Peacock, Gouda Gorilla | Cheese Wyrm, Mouse King, Nacho Titan |
| Moon Base | Battery Bug, Toaster Turtle, Wrench Rat | *Robo Rover*, Drone Bee, Vacuum Anteater | Solar Swan, *Satellite*, Laser Llama | Antenna Antelope, Airlock Walrus, Cyber Panther | Mecha Ox, Hologram Heron, Reactor Rhino | Mecha Mantis, Station Whale, Mecha Dragon |
| Crystal Caves | Quartz Quail, Gem Gecko, Pebble Pup | Geode Tortoise, Prism Bat, Ruby Crab | Sapphire Stag, Opal Owl, Emerald Toad | Topaz Tarantula, Crystal Koi, Jade Panda | Diamond Ram, Garnet Gorilla, Crystal Cobra | Amethyst Wyvern, Prism Unicorn, Crystal Golem |
| Alien Market | Goo Blob, Antenna Ant, Coupon Cat | Slime Merchant, Bubble Alien, Snack Robot | *Flying Saucer*, Three Eyed Cat, Noodle Alien | Tentacle Chef, *Pixel Invader*, Neon Newt | Space Pirate, Alien Queen, Bounty Hunter | Many Eyed Beast, *Alien Cyclops*, Market Baron |
| Mushroom Moon | Spore Bunny, Button Mushroom, Glow Worm | Lantern Snail, Toadstool Toad, Moss Mouse | Puffball Sheep, Morel Monkey, Spore Moth | Truffle Boar, Mycelium Spider, Lantern Fox | Shroom Shaman, Glowcap Stag, Bloom Bear | Fungus Titan, Spore Dragon, Mushroom Hydra |
| Robot Graveyard | Rust Rat, Bolt Beetle, Tin Can Crab | Scrap Hound, Spring Snake, Gear Gecko | Magnet Mantis, Junk Vulture, Wrecking Bull | Crusher Croc, Clockwork Owl, Oil Octopus | Chainsaw Shark, *Mecha Titan*, Forklift Elephant | Junk Hydra, Rust Colossus, Scrap Phoenix |
| Dark Side | Shadow Bunny, Dust Ghost, Night Newt | Eclipse Moth, Gloom Frog, Lantern Fish | Umbra Lynx, Midnight Owl, Shade Snake | Nightmare Horse, Whisper Wolf, *Black Hole* | Eclipse Panther, Dream Eater, Shadow Rhino | Void Wyvern, Shadow Giant, Umbra Kraken |
| The Core | Ember Pebble, Magnet Mouse, Pulse Jelly | Gravity Gecko, Plasma Pup, Comet Crab | Meteor Ram, Flare Falcon, Fusion Ferret | Gravity Whale, Starlight Stag, Plasma Serpent | Starforge Golem, Core Guardian, *Planet Eater* | *Zodiac Centaur*, Moon Emperor, *Living Orrery* |
| Mercury | Quicksilver Slug, Sunscreen Seal, Dash Hare | Chrome Duck, Solar Lizard, Scorch Mouse | Mirror Fox, Sprint Ostrich, Heat Hornet | Quicksilver Cat, Sunspot Leopard, Thermo Turtle | Chrome Cheetah, Solar Scorpion, Mirror Mammoth | Hermes Horse, Quicksilver Dragon, Sun Titan |
| Venus | Acid Slug, Steam Piglet, Rose Beetle | Sulfur Skunk, Love Bird, Acid Frog | Cloud Ray, Perfume Fox, Vapor Viper | Venus Flytrap, Acid Axolotl, Heart Moth | Pressure Crab, Rose Panther, Toxic Toucan | Cupid Swan, Acid Hydra, Venus Empress |
| Mars | Dust Bunny, Potato Pal, *Little Martian* | Red Rover, Mars Meerkat, Canyon Goat | Rust Camel, Dune Dolphin, Colony Cow | Phobos Wolf, Deimos Bat, Sandstorm Stallion | *Martian Tripod*, Olympus Ram, War Elephant | Ares Lion, Mars Worm, Red Colossus |
| Jupiter | Cloud Puff, Gas Guppy, Balloon Bird | Storm Swallow, Fog Frog, Thunder Sheep | Helium Hippo, Breeze Fox, Blimp Whale | Lightning Eel, Ammonia Ape, Cyclone Cat | Red Spot Bear, Storm Stallion, Gas Giant | Jupiter Jellyfish, Tempest Dragon, Zeus Eagle |
| Saturn | Ring Worm, Hoop Hamster, Disc Duck | Halo Hedgehog, *Saturn*, Titan Tadpole | Ring Dancer, Orbit Otter, Record Rabbit | Halo Horse, Ice Ring Serpent, Juggler Monkey | Cassini Crane, Ring Master, Hula Hippo | Chronos Tortoise, Ring Dragon, Titan King |
| Uranus | Sideways Sheep, Ice Cube, Mint Mouse | Tilted Turtle, Frost Gecko, Slushie Seal | Rolling Panda, Methane Moose, Diamond Duck | Glacier Goat, Upside Sloth, Frozen Jester | Blizzard Bison, Mint Mammoth, Crystal Narwhal | Frost Giant, Tilted Titan, Glacier Griffin |
| Neptune | Bubble Fish, Sea Star, Tide Turtle | Coral Cat, Wave Penguin, Trident Crab | Storm Stingray, Deep Diver, Lantern Eel | *Space Jelly*, Abyss Angler, Siren Seal | Tsunami Tiger, Coral Colossus, Leviathan Lobster | Triton, Tidal Dragon, Kraken King |

Shared, Divine and rarer: the Moon has Selene Stag, Lunar Phoenix, Eclipse Dragon (Divine) and shares the rest with the Earth. The planets have Sun Chariot, Planet Turtle, Nebula Manta (Divine), Zodiac Dragon, Pulsar Panther, Solar Leviathan (Celestial), Dark Matter Cat, Wormhole Serpent, Antimatter Ram (Secret) and Big Bang Phoenix, Universe Turtle, Infinity Dragon (Transcendent).
