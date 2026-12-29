# Reading room · checks and growth

[Map of the trips](../READING.md) · [Game at 804de11](https://github.com/JfowlerSIAI/voidnodes-mud/tree/804de1113db8511d48d99d0b11d8d656127771bf) · [Download](https://github.com/JfowlerSIAI/voidnodes-mud/archive/804de1113db8511d48d99d0b11d8d656127771bf.zip) · [Base at d1cbc7f](https://github.com/eleanorkonik/voidnodes-mud/tree/d1cbc7f97edca9032e68d3a7a0822372882e09c2)

All 40 trips together passed **698 tests**. Each pair alone on the base passed **620**. These are Linux runs with Python 3.12 and temporary saves. The three individual PRs also passed discovery on Python 3.10 and 3.12 in Actions.

## One quick check

Run `python3 -m unittest test_zone_snow_hall` in the game folder. For all trips run `python3 -m unittest discover`. Some of the game's tests need a free local port.

To try a handoff, start `python3 main.py` in a fresh copy. Use [PLAY.md](../PLAY.md) through the first trip. Save and quit. Open the same world. On the pad, try `PLAYERS 2` and `SEEK SNOW HALL`. Give the keyboard away with `PASS` when the first thing changes. What would your friend try with just `LOOK` and `QUESTS`?

## A whole campaign · [#165](https://github.com/eleanorkonik/voidnodes-mud/issues/165)

Use the **reading room** copy for these optional checks. [The replay](replay.py) takes ordinary commands through the game loop, quits and reloads after each sitting. It uses random seed 19, a temporary save folder and no grants. The [move sheet](trips.txt) and `--show` contain answers.

```sh
python3 reading/replay.py
python3 reading/replay.py 4
```

Use 2 or 3 for the other shared tables. The first five finds rolled a combined **46**, the bottom of the range. The route visits 13 earlier places and all 40 new ones, each once.

| Milestone | Lifetime | Spendable |
|---|---:|---:|
| Start | 30 | 15 |
| After 10 trips | 99 | 74 |
| After 20 | 205 | 170 |
| After 30 | 286 | 241 |
| After 40 | 311 | 256 |
| Day 54, after all 53 | 331 | 263 |
| After five habitats join | 331 | 63 |

**31 kept, 22 fed.** The first crossing of 300 was on day 38, from 296 to 303. Food gave 1, artifacts 282 and dawn events 18. Launches cost 53 and joins cost 200. Lifetime stayed put at each join. The solo run failed its first tool roll and tried again with more supplies. All four tables built Water Collection and a fish pond, stocked it, tried a wrong bank and an underpayment, then walked the new paths in both roles. There were 151 reloads solo and 150 at each shared table.

<details><summary>Other runs, including live sockets and an older world</summary>

- I ran the same 53 trips with two, three and four local socket clients. Each seat played both roles and made decisions. I restarted the host 19 times per game and retried moves rejected on stale prompts. All three ended at 331 lifetime with 63 left.
- On the unmodified base, day 18 after all 17 places gave 303 if all were fed and 206 with six kept. The six-keep save carried into this branch. All earlier choices held. After 40 more trips it had 25 kept and 32 fed, 377 lifetime, 305 left, day 58.
- A fresh route visiting only the 40 additions kept two and fed 38. It crossed 300 on day 40 and ended with 309 lifetime on day 41.
- A second long route used choices from agent visits during editing. It kept 34 of the 40, fed six plus 13 earlier finds, recruited and housed Varis, and joined all five habitats. One early return took an extra day. Some guesses got generic replies. Day 56 ended at 310 solo and 322 with two or four seats.
- Ordinary materials reaching exactly 300 and a find overshooting to 303 produced the growth message. An event at dawn from 298 to 301 showed mature status but skipped the big message. Both roles still saw maturity after restart. This branch leaves the shared engine alone.

</details>

## How much can a household keep?

These are bounds across all **81** starting combinations. Take every find, start at 30 and count only what is fed from artifacts. Travel and joins spend the current balance. They do not deduct lifetime growth. The forty additions contribute at most 284, with each find worth six to eight.

| Game | Finds | Feed all | Keep six | Keep twenty |
|---|---:|---:|---:|---:|
| Main | 17 | 299–315 | 181–245 | — |
| Main + these 40 | 57 | 583–599 | 465–563 | 284–468 |
| Main + 36 other drafts | 53 | 643–659 | 525–617 | 303–503 |
| Both sets | 93 | 927–943 | 809–907 | 587–812 |

With these 40 on main the household can keep **any 18** and still reach at least 300 on finds alone. At 19 keeps the low end drops to 292. Which finds you keep matters. To reproduce, use the existing [budget tool at e6fa517](https://github.com/eleanorkonik/voidnodes-mud/blob/e6fa517319d1561ccae10e182d37ec95017ad904/tools/seed_budget.py) from the game root with `--data data --keep 0 6 18 19 20 31`.

<details><summary>Trip ledger · rewards and links to tests through each commit</summary>

Supplies arrive once at the landing pad. A daily bonus helps one valid roll across the household, including a failed roll. Further finds wait their turn. All five on the last trail can also be joined for 40 spendable motes apiece after the normal gates in [ZONES.md](../ZONES.md).

Light · one commit | Rooms | Steps | Find | KEEP | FEED
:---|---:|---:|---|---|---:
[Snow Hall](https://github.com/JfowlerSIAI/voidnodes-mud/commit/bc5745da3ee1e47c644b35a11cd8c909bd9eeeb1) | 7 | 3 | Thaw Nail | frozen water, 2 × crystal shards | 8
[Atlas Tide](https://github.com/JfowlerSIAI/voidnodes-mud/commit/b58cfab29c108db4633dfc0de7a8e0a017a38ccd) | 7 | 4 | Cape Clip | +1 upgrade daily | 7
[Stair Sale](https://github.com/JfowlerSIAI/voidnodes-mud/commit/bde654e020f984761c07a8b5fe1283b5e5aa8038) | 7 | 4 | Sunday Yard | 2 × torn fabric, rope | 6
[Shade Loft](https://github.com/JfowlerSIAI/voidnodes-mud/commit/c26a213dad782ada072428ed88f7f9045e7f08b0) | 7 | 4 | Shade Punch | +1 craft daily | 8
[Cheap Seats](https://github.com/JfowlerSIAI/voidnodes-mud/commit/7e65ebf152ea37b3c539bdb0331e86ddf2ee75c1) | 6 | 4 | Thunder Pin | wire, rope | 7
[Bean Stakes](https://github.com/JfowlerSIAI/voidnodes-mud/commit/8d683e2e3e5b9703628b6ebacb28416113d3bb83) | 7 | 3 | Mill Deed | 2 × plant fiber, metal scraps | 8
[Cuff Lane](https://github.com/JfowlerSIAI/voidnodes-mud/commit/c05b82ab04b721a87e7e0f180be035ebef92c10a) | 6 | 3 | Gilt Cuff | +1 heal daily | 6
[Open Singles](https://github.com/JfowlerSIAI/voidnodes-mud/commit/ed31159d9f64bdf498e8e2c334202bddf58379de) | 7 | 4 | Duck Strainer | +1 fish daily | 7
[Shell Law](https://github.com/JfowlerSIAI/voidnodes-mud/commit/fa4694c71fb9f6f13a5739b2e5c8b07c924525cc) | 8 | 5 | Must Shell | +1 upgrade daily | 7
[Bag Race](https://github.com/JfowlerSIAI/voidnodes-mud/commit/a64f39f15d94a15d574467b2d1c443d245f533a6) | 7 | 3 | Lap Strap | hide, torn fabric | 6
[Pear Bench](https://github.com/JfowlerSIAI/voidnodes-mud/commit/cf03276df0cf8cd38ffa149ce9097ee3172974a9) | 7 | 4 | Pear Mold | torn fabric, resin | 7
[Pie Reel](https://github.com/JfowlerSIAI/voidnodes-mud/commit/b5f95de45de7c3d79c72ee72c32757373188422c) | 7 | 4 | Hen Lens | +1 craft daily | 8
[Bat Rent](https://github.com/JfowlerSIAI/voidnodes-mud/commit/79392bc5f3c4ce0c0b9b8bb4cf4efbf45c6fa1a7) | 7 | 4 | Rent Pan | +1 upgrade daily | 7
[Dawn Call](https://github.com/JfowlerSIAI/voidnodes-mud/commit/d272e4158c28fc38308f96ceda820b1dad523fc1) | 7 | 3 | Pay Pin | +1 heal daily | 7
[Bread Round](https://github.com/JfowlerSIAI/voidnodes-mud/commit/4f10dd31ba5ad7094bd4fff96ff62b0438cdc365) | 7 | 4 | Belt Sole | hide, torn fabric, bandages | 8
[Short Beat](https://github.com/JfowlerSIAI/voidnodes-mud/commit/9e78751fcca01d1f54f232914e6141ba3709ffdf) | 8 | 4 | Splinter Key | +1 upgrade daily | 7
[Cab Fare](https://github.com/JfowlerSIAI/voidnodes-mud/commit/34f332ebe4a7275a6bb65f27c38a22952f3d6da6) | 7 | 3 | Fare Wheel | +1 craft daily | 6
[Wet Sill](https://github.com/JfowlerSIAI/voidnodes-mud/commit/61f66215e20ae7bed99e7fd83eab0368c8692cef) | 7 | 4 | Pocket Mill | 2 × metal scraps, wire | 8
[High Sound](https://github.com/JfowlerSIAI/voidnodes-mud/commit/87c7be4123acdea2e02be4bce5ead540e724f2ef) | 8 | 4 | Depth Bob | +1 fish daily | 7
[Ninth Chair](https://github.com/JfowlerSIAI/voidnodes-mud/commit/d77efff17a88d26d1efd06bbe383c8cf83034bf7) | 6 | 4 | Sauce Boat | 2 × preserved food | 6
[Bee Vote](https://github.com/JfowlerSIAI/voidnodes-mud/commit/9a4cc0c47fcedba18d1c431a57b7f047459ca17c) | 8 | 4 | Scout Comb | crystal shards, resin, metal scraps | 8
[Pepper Sea](https://github.com/JfowlerSIAI/voidnodes-mud/commit/a8076e27c30efb855d7f4906d57a0702983f9926) | 7 | 3 | Glass Speck | +1 heal daily | 6
[Silk School](https://github.com/JfowlerSIAI/voidnodes-mud/commit/d6abe499ad42299ccd6412f7b3eb39fd3bb3bd5f) | 8 | 5 | Gold Cocoon | +1 craft daily | 7
[Cup Chain](https://github.com/JfowlerSIAI/voidnodes-mud/commit/a4160bb8169efe652a9f96d7c5e4fb3921967591) | 7 | 4 | Blue Handle | +1 fish daily | 7
[Acorn Ward](https://github.com/JfowlerSIAI/voidnodes-mud/commit/b9b62f20cd321577bf5429fb3c3bad8640e6b104) | 7 | 3 | Root Shears | 2 × torn fabric, plant fiber | 7
[Packet Road](https://github.com/JfowlerSIAI/voidnodes-mud/commit/1925533cc134dee76481573660d311c9caca5d01) | 8 | 3 | Pocket Log | +1 fish daily | 7
[Taste Cape](https://github.com/JfowlerSIAI/voidnodes-mud/commit/4b51628c9f37b6c2aeace78a2c0d3e094de85bc9) | 8 | 3 | Salt Chime | +1 heal daily | 8
[Good Measure](https://github.com/JfowlerSIAI/voidnodes-mud/commit/c7515c76c6ff896de9bf8c9a22fe8931f7ccdb1a) | 7 | 4 | Bread Fan | preserved food, wire | 6
[Red Foot](https://github.com/JfowlerSIAI/voidnodes-mud/commit/5d1d5d132b0afdad4cadd53a098acf5b2961d034) | 7 | 3 | Down Chart | +1 fish daily | 7
[Salt Pleat](https://github.com/JfowlerSIAI/voidnodes-mud/commit/1ff89ae9d9a1d3d0fe124d9318557c9208a8a459) | 7 | 4 | Hill Thimble | +1 craft daily | 8
[Fine Chase](https://github.com/JfowlerSIAI/voidnodes-mud/commit/b43788fec7491d3c043f7bccc0bb9ae8a2057d8a) | 8 | 4 | Ink Spur | bone needles, hide | 7
[Town Cut](https://github.com/JfowlerSIAI/voidnodes-mud/commit/55923f6d48ea7e047555a4b5edf38199c23d5069) | 7 | 4 | Proof Block | +1 upgrade daily | 7
[Sound Pit](https://github.com/JfowlerSIAI/voidnodes-mud/commit/4801645ed5e41abb379aeb8a0f4589677b3ba272) | 8 | 4 | Gate Bell | metal scraps, wire, rope | 8
[Bath Talk](https://github.com/JfowlerSIAI/voidnodes-mud/commit/77e123e2406737be74104d676942f364c99656ac) | 8 | 3 | Moon Peg | frozen water, luminous moss | 7
[Penny Show](https://github.com/JfowlerSIAI/voidnodes-mud/commit/78adbbb1c5075b611beb40263e91f1e94b833ec7) | 7 | 5 | Palm Stage | +1 craft daily | 8
[Root Fair](https://github.com/JfowlerSIAI/voidnodes-mud/commit/e36515f0f558f1e9518c80aee81ffcbb9dc644a3) | 8 | 3 | Sash Hook | +1 upgrade daily | 7
[Bowl Wood](https://github.com/JfowlerSIAI/voidnodes-mud/commit/6457f077b91ecfd9d2bb79ab4b9fcf8c35f9de4d) | 7 | 4 | Salt Seam | resin, coral fragments | 6
[Whisper Cliff](https://github.com/JfowlerSIAI/voidnodes-mud/commit/32324c49e6487a1e5be8a65a3213d9068aa03700) | 7 | 4 | Word Coat | +1 heal daily | 8
[Dusk Creel](https://github.com/JfowlerSIAI/voidnodes-mud/commit/3d1095cf7484ee72c99d472b0ebe990266ef56cc) | 8 | 5 | Hill Loop | +1 fish daily | 7
[Last Word](https://github.com/JfowlerSIAI/voidnodes-mud/commit/804de1113db8511d48d99d0b11d8d656127771bf) | 7 | 3 | Supper Tin | preserved food, luminous moss | 7

</details>

## Scope and gaps

**Automated.** I ran each pair alone with `python3 main.py` from BOND through both choices in different worlds. I restarted with the find in hand, restarted after deciding and tried to claim both. I checked every listed puzzle phrase through the parser, misses and hints, backtracking, maps, pre-existing saves, locked paths, beacons and return visits. I also ran both choices for every trip at shared and live tables of two, three and four. Separate controlled tests supplied injuries, stock and dice to exercise all 23 daily bonuses, including refused rolls, failure, a change of seat and the next day.

**Agent play.** Unbriefed readers tried each trip during editing. They asked about the undersides of things, tried to cheat at games and sometimes walked straight past a find they had uncovered. I took missed commands back to the writers. In one round, explorers kept 34 of 40 finds. In another, each partner got the last word in an independent copy just three motes from maturity. The partners kept five of 40. The players and conditions both changed.

**Human play.** No human feedback yet on comprehension, pacing or whether both roles have enough to do. A long trip list makes the pad and journal tall. A typed action at the wrong moment can still get a stock reply. For fixed details use `LOOK` or `IH`. The misleading `TAKE` advice is tracked in [#208](https://github.com/eleanorkonik/voidnodes-mud/issues/208).

**Other work.** I tried a separate copy with just the 36 new zone files from [the collection draft](https://github.com/eleanorkonik/voidnodes-mud/tree/e6fa517319d1561ccae10e182d37ec95017ad904). All 698 tests passed. All full light names worked. `SEEK HALL` alone needs another word with both Snow Hall and Mothers Hall present. The ambiguous command spent nothing. No earlier shortcut changed on main plus these 40.

Adding the other branch’s eight optional stories as well left **one failing test**. The retreat test marks Glass Dunes kept without solving its new mystery. It fails with just those stories on main too. I played each of the eight stories and checked the walk at Glass Dunes when the mystery was actually solved. [Control and reproduction](https://github.com/eleanorkonik/voidnodes-mud/issues/177#issuecomment-8182352170). Neither the 36 drafts nor the eight stories are part of this download.
