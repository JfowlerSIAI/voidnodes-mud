# Checks and growth · A Library of Lost Ends

[Back to the trails](../READING.md) · [Campaign question](https://github.com/eleanorkonik/voidnodes-mud/issues/165) · [First visits](First-visits.pdf)

**Spoilers below.** The first page of the PDF is for the reader. Keep the second page for the host. The three downloads on that sheet are the original, individually reviewed versions. Each still has a free choice of light. This branch uses the newer four-light sky.

## What changed

[Base 029207d](https://github.com/eleanorkonik/voidnodes-mud/tree/029207d97263268e34d47fa830c4c59ab0b92855) has 20 lights, including Snow Hall, Silk School and Dusk Creel. [The 37 additions](https://github.com/JfowlerSIAI/voidnodes-mud/tree/9043249c7e6a7011b0672f771c69911bf1470afe) bring 266 rooms, 830 fixed features and 139 mystery steps. Across the forty there are **289 rooms, 913 fixed features and 152 steps**. The set has the same places as the [earlier fork](https://github.com/JfowlerSIAI/voidnodes-mud/tree/7ddbb5815ae92c96102bc4901b8a8486388c6ecc). Choose one copy of each. This one keeps main’s versions of the three merged places. Old saves retain their own room text.

Configuration | `python3 -m unittest discover`
:---|---:
Clean base | 644 passed
One new pair on that base, all 37 tried separately | 646 passed each
All 37, including the separate dawn test change | 718 passed
Also the [36 other zone files](https://github.com/eleanorkonik/voidnodes-mud/tree/7a03f29b3d45f854a479ca023441582d69633d23) in a disposable copy | 718 passed
Also the eight optional stories from that same draft | 718 passed

The extra 36 and eight stories stay on their own branch. For the two mixed checks I copied just those 36 JSON files into `data/zones/added/`. For the last check I also used that branch’s `data/old_zone_stories.json`.

**Why the [two test changes](https://github.com/JfowlerSIAI/voidnodes-mud/commit/f388343ffd39b394c1727dc967294a3e51da708a)?** A larger shuffle moves later random rolls. In the combined game a growth spurt put three more motes in the seed on Snow Hall’s free trip home. Void debris put wire in the steward’s pack during a test of a one-scrap debt. To see the unguarded cases, use the 37-pair commit above and run the two tests below. The extra commit sets aside random steward events for just those two commands. The exact fare and inventory assertions stand. Atlas Tide and Stair Sale use the same precaution in their own tests.

```sh
python3 -m unittest test_zone_snow_hall.SnowHallTrips.test_old_world_feed
python3 -m unittest test_steward_home.StewardHomeTests.test_a_bad_roll_costs_one_scrap_and_can_be_made_up
```

## Play through maturity

Use the complete reading copy with 57 lights. Start in the folder with `main.py`.

```sh
python3 reading/replay.py 1
python3 reading/replay.py 4
```

Use 2 or 3 for the other shared tables. Add `--show` for every command and its reply. The script starts at `BOND` with random seed 19. It uses the game’s ordinary shuffle, rolls and parser. Each line of play gets a save and a reload in a temporary folder. There are no gifts of state. The [routes](trips.txt) include solutions.

All five original pools together rolled **46**, the bottom of the range. All 57 places got a visit in the order dealt, including four short trips that left the find behind. Nobody had to let an unseen light go. A household kept **31 finds** and fed **22**. It built water collection, made tools, stocked a pond and joined five places. Both roles walked the five new paths in both directions. Each short offer of 39 failed, 40 worked, and a second payment failed.

Seats | First reach of 300 | Lifetime at day 58 | Spendable after five joins | Reloads
:---|:---|---:|---:|---:
Solo | Day 58, 297 → 316 | 316 | 44 | 170
Shared keyboard, 2, 3 or 4 | Day 53, 297 → 305 | 331 | 59 | 171
Separate local clients, 2, 3 or 4 | Day 53, 297 → 305 | 331 | 59 | 23 host restarts

Separate clients were an additional loopback check. Each seat led trips and made choices. The replay above is for one keyboard. The seed starts at 30 lifetime and 15 spendable. Finds supplied 282, food 1 and dawn events 3 solo or 18 shared. The 57 outward trips cost 57. Joining cost another 200. Solo was still at 121 after 30 finds. Early keeps and the order of lights can make growth feel slow.

In separate continuations, ordinary materials fed by the explorer solo and the steward at two and four seats raised 297 to exactly 300. Both roles saw mature status after reload. The mixed 93-place run below also tested the ending at dawn.

## How much can stay home?

I enumerated all 81 original draws. These figures count finds and the starting 30 only. They assume every place remains reachable. They do not include dawn events, food, travel money or the work needed to open a path.

Lights | Lifetime if all finds go to the seed | Safe to keep any | Worst lifetime with one more kept
:---|---:|---:|---:
20 on main | 321–337 | 1 | 280
57 with this set | 583–599 | 18 | 292
93 in the test mix | 927–943 | 53 | 296

The 37 add 262 possible motes. The full forty account for 284. On a poor draw, keeping the wrong 19 of 57 can leave you eight short. On the mixed low draw I kept the 53 dearest finds and fed the 40 cheapest for 274. At each table size I visited 93 lights, finished 91 zone mysteries plus Verdant Bloom, joined five places and reached day 94. Solo crossed at dawn on day 82, 298 → 301, and finished with 36 to spend. Two, three and four at one keyboard crossed on day 81, 296 → 307, and finished with 39.

## What got tried

- **Automated checks.** Each of the 37 also went through `git cherry-pick` and `git am` on its own, with a byte comparison and both tests. I ran `python3 main.py` in fresh copies for each of the forty, on its own base, together and in the 93-light mix. I restarted carrying the find, tried both decisions in separate worlds, restarted again and tried claiming twice.
- In further parser checks I tried each answer and miss bare, with `USE` and with `SAY`. I checked room details, an extra wrong word, a single `HINT`, detours, maps, an empty return, a second trip and beacon visits after both decisions. The bonus tests used controlled rolls, injuries and supplies. The campaigns above used real rolls.
- In the 57-light build each journey had both endings tested with 2, 3 and 4 seats at one keyboard and on local sockets. A 17-place save with six keeps kept its assignments and decisions. It reached day 58 with all 57 places cleared. On that upgrade I saw known lights return to the tail of the internal deck after reload. The order of unseen places held. The names `SEEK SNOW HALL` and `SEEK MOTHERS HALL` both worked together. Just `SEEK HALL` was ambiguous and cost nothing.
- **Agent readers.** During editing, other readers played each trip without a solution. In Silk School four walked into class without getting on the roll. All four got through on a return after changes. Two later groups of two and four took turns over forty trips each on the earlier free-choice engine. Both kept seven and joined five places. They did not agree on what to keep. I replayed their commands on revised copies and checked all 160 saved turns. These were agent sessions. Earlier readers already knew some places.
- **Open questions for people.** No human play results yet. How long does the first choice take? At what point does the steward want the keyboard? Some verbs only work during the relevant question. A bare `LISTEN` elsewhere may still get a stock reply. Please keep real names and saves off feedback sheets.

## Finds and the choice at home

Supplies arrive once on the pad. A daily bonus goes to one eligible roll, even if the roll fails. The household shares it. `FEED` is a one-time value in motes.

Light | Rooms | Steps | Find | KEEP | FEED
:---|---:|---:|---|---|---:
[Snow Hall · #205](https://github.com/eleanorkonik/voidnodes-mud/pull/205) | 7 | 3 | Thaw Nail | frozen water, 2 × crystal shards | 8
[Atlas Tide](https://github.com/JfowlerSIAI/voidnodes-mud/commit/d4c33b4248ba29729a489baeb662b3168ed77ad7) | 7 | 4 | Cape Clip | +1 upgrade daily | 7
[Stair Sale](https://github.com/JfowlerSIAI/voidnodes-mud/commit/e6f28dab823229cd0b4bb3dd7b6e546f8ace2b59) | 7 | 4 | Sunday Yard | 2 × torn fabric, rope | 6
[Shade Loft](https://github.com/JfowlerSIAI/voidnodes-mud/commit/b2c42e5b678a76f247a3c48ae3886734b3bc2399) | 7 | 4 | Shade Punch | +1 craft daily | 8
[Cheap Seats](https://github.com/JfowlerSIAI/voidnodes-mud/commit/2160b7d793adae7ea50108369dc2f4095573485a) | 6 | 4 | Thunder Pin | wire, rope | 7
[Bean Stakes](https://github.com/JfowlerSIAI/voidnodes-mud/commit/470d789da2a2b9cda89fd2c040ca8a83f10cc84e) | 7 | 3 | Mill Deed | 2 × plant fiber, metal scraps | 8
[Cuff Lane](https://github.com/JfowlerSIAI/voidnodes-mud/commit/dbec87ce56e52a8bc7769a476b4e47807f16a03c) | 6 | 3 | Gilt Cuff | +1 heal daily | 6
[Open Singles](https://github.com/JfowlerSIAI/voidnodes-mud/commit/8d340f34d9cd8e24ef48c7eb0fb1c2c68b6d019f) | 7 | 4 | Duck Strainer | +1 fish daily | 7
[Shell Law](https://github.com/JfowlerSIAI/voidnodes-mud/commit/76e6383c19bd903387d4ca30573c12c07aea9e6f) | 8 | 5 | Must Shell | +1 upgrade daily | 7
[Bag Race](https://github.com/JfowlerSIAI/voidnodes-mud/commit/69b59630e72e53df2873e5e309cdd661bc6e9436) | 7 | 3 | Lap Strap | hide, torn fabric | 6
[Pear Bench](https://github.com/JfowlerSIAI/voidnodes-mud/commit/10abe1950a298304f7e6cdc81888ddb856b0479c) | 7 | 4 | Pear Mold | torn fabric, resin | 7
[Pie Reel](https://github.com/JfowlerSIAI/voidnodes-mud/commit/afcb8b88ffb555ddea5932762f6349e9e07d73c4) | 7 | 4 | Hen Lens | +1 craft daily | 8
[Bat Rent](https://github.com/JfowlerSIAI/voidnodes-mud/commit/c605fa04ec4174e6caa6ad7661dac4d32592793d) | 7 | 4 | Rent Pan | +1 upgrade daily | 7
[Dawn Call](https://github.com/JfowlerSIAI/voidnodes-mud/commit/8dc337ca63540b882f4aa5b4bff7c74fd7099d66) | 7 | 3 | Pay Pin | +1 heal daily | 7
[Bread Round](https://github.com/JfowlerSIAI/voidnodes-mud/commit/161dcfee661d6e0603a4af0dfd58938a518614da) | 7 | 4 | Belt Sole | hide, torn fabric, bandages | 8
[Short Beat](https://github.com/JfowlerSIAI/voidnodes-mud/commit/29d6afc76fb3db6f9febfe87a1d5c29124a54302) | 8 | 4 | Splinter Key | +1 upgrade daily | 7
[Cab Fare](https://github.com/JfowlerSIAI/voidnodes-mud/commit/671e5756dd75d0bd2bed602a91af22072e5cf66f) | 7 | 3 | Fare Wheel | +1 craft daily | 6
[Wet Sill](https://github.com/JfowlerSIAI/voidnodes-mud/commit/52bffd75f819da49d3c5bd7a7d648d5601f72974) | 7 | 4 | Pocket Mill | 2 × metal scraps, wire | 8
[High Sound](https://github.com/JfowlerSIAI/voidnodes-mud/commit/00f7b9d4d657d960c331cc10880fa9adda2e221f) | 8 | 4 | Depth Bob | +1 fish daily | 7
[Ninth Chair](https://github.com/JfowlerSIAI/voidnodes-mud/commit/0c4daedbb901afb267c9bdd3349031db4a634df2) | 6 | 4 | Sauce Boat | 2 × preserved food | 6
[Bee Vote](https://github.com/JfowlerSIAI/voidnodes-mud/commit/293e09799469d206bffeca19089cf02786ca66a3) | 8 | 4 | Scout Comb | crystal shards, resin, metal scraps | 8
[Pepper Sea](https://github.com/JfowlerSIAI/voidnodes-mud/commit/279f01313c8a79fa8183fe1312919243e41ac8e6) | 7 | 3 | Glass Speck | +1 heal daily | 6
[Silk School · #209](https://github.com/eleanorkonik/voidnodes-mud/pull/209) | 8 | 5 | Gold Cocoon | +1 craft daily | 7
[Cup Chain](https://github.com/JfowlerSIAI/voidnodes-mud/commit/8378673e1898df7356bc4c93c22f0378159c9ee6) | 7 | 4 | Blue Handle | +1 fish daily | 7
[Acorn Ward](https://github.com/JfowlerSIAI/voidnodes-mud/commit/7e68ae5d37fe2c7bfb454375975fbc81c441ef6f) | 7 | 3 | Root Shears | 2 × torn fabric, plant fiber | 7
[Packet Road](https://github.com/JfowlerSIAI/voidnodes-mud/commit/46b3da3e489b4c5652b96172e3c41371831403bf) | 8 | 5 | Pocket Log | +1 fish daily | 7
[Taste Cape](https://github.com/JfowlerSIAI/voidnodes-mud/commit/1942942425e45bd1372c6f316be62ab3e92c7bea) | 8 | 3 | Salt Chime | +1 heal daily | 8
[Good Measure](https://github.com/JfowlerSIAI/voidnodes-mud/commit/bc8af9915883cd7dcb402c9f666479f88796b180) | 7 | 4 | Bread Fan | preserved food, wire | 6
[Red Foot](https://github.com/JfowlerSIAI/voidnodes-mud/commit/c8f21454df66c6e3b0a3867402c5c56771f11f90) | 7 | 3 | Down Chart | +1 fish daily | 7
[Salt Pleat](https://github.com/JfowlerSIAI/voidnodes-mud/commit/c86d307a1208ea9cde640a3eb668d301255e5b60) | 7 | 4 | Hill Thimble | +1 craft daily | 8
[Fine Chase](https://github.com/JfowlerSIAI/voidnodes-mud/commit/cce7f1a3215d2523564ded9a78b6ad50e04934f3) | 8 | 4 | Ink Spur | bone needles, hide | 7
[Town Cut](https://github.com/JfowlerSIAI/voidnodes-mud/commit/9415dd21e6c3d9ef852a0d67c5c070dbac1205c6) | 7 | 4 | Proof Block | +1 upgrade daily | 7
[Sound Pit](https://github.com/JfowlerSIAI/voidnodes-mud/commit/a596b5f534b32ff425f5cbb4cc34700494f13a6d) | 8 | 4 | Gate Bell | metal scraps, wire, rope | 8
[Bath Talk](https://github.com/JfowlerSIAI/voidnodes-mud/commit/90fee328c5f029473251c4c7cab91de966988bbc) | 8 | 3 | Moon Peg | frozen water, luminous moss | 7
[Penny Show](https://github.com/JfowlerSIAI/voidnodes-mud/commit/dcb9d251175abd780ca46dcf6e9c2875abd87e17) | 7 | 5 | Palm Stage | +1 craft daily | 8
[Root Fair](https://github.com/JfowlerSIAI/voidnodes-mud/commit/33d2552e58b3eb65365205bfddc416ba1be6974b) | 8 | 3 | Sash Hook | +1 upgrade daily | 7
[Bowl Wood](https://github.com/JfowlerSIAI/voidnodes-mud/commit/a4b69d0521e1ba9d8b06ae0b80de7024a0b4763c) | 7 | 4 | Salt Seam | resin, coral fragments | 6
[Whisper Cliff](https://github.com/JfowlerSIAI/voidnodes-mud/commit/5eacc4d44c0cda6703d142811816cfa4c0655df7) | 7 | 4 | Word Coat | +1 heal daily | 8
[Dusk Creel · #210](https://github.com/eleanorkonik/voidnodes-mud/pull/210) | 8 | 5 | Hill Loop | +1 fish daily | 7
[Last Word](https://github.com/JfowlerSIAI/voidnodes-mud/commit/9043249c7e6a7011b0672f771c69911bf1470afe) | 7 | 3 | Supper Tin | preserved food, luminous moss | 7
