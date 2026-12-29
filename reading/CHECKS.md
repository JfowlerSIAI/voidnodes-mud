# Reading room · checks and growth

[Map of the trips](../READING.md) · [Game at 7ddbb58](https://github.com/JfowlerSIAI/voidnodes-mud/tree/7ddbb5815ae92c96102bc4901b8a8486388c6ecc) · [Download](https://github.com/JfowlerSIAI/voidnodes-mud/archive/7ddbb5815ae92c96102bc4901b8a8486388c6ecc.zip) · [Base at d1cbc7f](https://github.com/eleanorkonik/voidnodes-mud/tree/d1cbc7f97edca9032e68d3a7a0822372882e09c2)

All 40 trips together passed **698 tests**. Each pair alone on the base passed **620**. These are Linux runs with Python 3.12 and temporary saves. The three zone PRs passed discovery on Python 3.10 and 3.12 in Actions. The separate change to `TAKE` in [#211](https://github.com/eleanorkonik/voidnodes-mud/pull/211) passed 619 tests alone and 699 with these 40. This collection runs on the unchanged engine.

## What changed

The game at 7ddbb58 adds 40 two-file commits to the base. The same 289 rooms now hold 900 fixed features and 152 mystery steps. Thirty-eight trips have revisions from [the first copy](https://github.com/JfowlerSIAI/voidnodes-mud/tree/804de1113db8511d48d99d0b11d8d656127771bf). The zone and find IDs, rewards and costs are stable. Take one version of a trip. Each pair stands alone.

<details><summary>Which version is in each review? Small spoilers</summary>

- [Snow Hall](https://github.com/eleanorkonik/voidnodes-mud/pull/205) at bc5745d. In this printing the slot has more to say and you can follow the felt, the road and the crow.
- [Silk School](https://github.com/eleanorkonik/voidnodes-mud/pull/209) at f4099de matches these two files. A pupil is late. Look for him in the silk.
- [Dusk Creel](https://github.com/eleanorkonik/voidnodes-mud/pull/210) at e24aa22. This printing also hears a question about the worm and more ways to slip a hand in.
- Packet Road has two more actions since the first copy. An opening at Number Nine and a job that is yours to finish at the wheel.

</details>

## One quick check

Run `python3 -m unittest test_zone_snow_hall` in the game folder. For all trips run `python3 -m unittest discover`. Some of the game's tests need a free local port.

To try a handoff, start `python3 main.py` in a fresh copy. Use [PLAY.md](../PLAY.md) through the first trip. Save and quit. Open the same world. On the pad, try `PLAYERS 2` and `SEEK SNOW HALL`. Give the keyboard away with `PASS` when the first thing changes. What would your friend try with just `LOOK` and `QUESTS`?

## A whole campaign · [#165](https://github.com/eleanorkonik/voidnodes-mud/issues/165)

Use the [**second printing with its reading room**](https://github.com/JfowlerSIAI/voidnodes-mud/archive/refs/heads/ink/second-printing.zip) for these optional checks. [The replay](replay.py) takes ordinary commands through the game loop, quits and reloads after each sitting. It uses random seed 19, a temporary save folder and no grants. The [move sheet](trips.txt) and `--show` contain answers.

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
- A second long route used choices from agent visits during editing, with new moves for Packet Road. It kept 34 of the 40, fed six plus 13 earlier finds, recruited and housed Varis, and joined all five habitats. One early return took an extra day. Some guesses got generic replies. Day 56 ended at 310 solo and 322 with two or four seats.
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

With these 40 on main the household can keep **any 18** and still reach at least 300 on finds alone. At 19 keeps the low end drops to 292. Which finds you keep matters. To reproduce, use the existing [budget tool at b1d3909](https://github.com/eleanorkonik/voidnodes-mud/blob/b1d39093851862569bead915d89546d080435e88/tools/seed_budget.py) from the game root with `--data data --keep 0 6 18 19 20 31`.

<details><summary>Trip ledger · rewards and links to tests through each commit</summary>

Supplies arrive once at the landing pad. A daily bonus helps one valid roll across the household, including a failed roll. Further finds wait their turn. All five on the last trail can also be joined for 40 spendable motes apiece after the normal gates in [ZONES.md](../ZONES.md).

Light · one commit | Rooms | Steps | Find | KEEP | FEED
:---|---:|---:|---|---|---:
[Snow Hall](https://github.com/JfowlerSIAI/voidnodes-mud/commit/bb70e0f7a264936b124cdac5796e046328189442) | 7 | 3 | Thaw Nail | frozen water, 2 × crystal shards | 8
[Atlas Tide](https://github.com/JfowlerSIAI/voidnodes-mud/commit/5b2bb95912e0a2faea086a0f72e5dfc1d82384a4) | 7 | 4 | Cape Clip | +1 upgrade daily | 7
[Stair Sale](https://github.com/JfowlerSIAI/voidnodes-mud/commit/e87c3f7dd401bb7defde34e824a55c9e329e5a20) | 7 | 4 | Sunday Yard | 2 × torn fabric, rope | 6
[Shade Loft](https://github.com/JfowlerSIAI/voidnodes-mud/commit/f748291657098192763f8ee8aac8a9e98a02053a) | 7 | 4 | Shade Punch | +1 craft daily | 8
[Cheap Seats](https://github.com/JfowlerSIAI/voidnodes-mud/commit/97d915fd40ce0decd3d8025dc7242f71966274de) | 6 | 4 | Thunder Pin | wire, rope | 7
[Bean Stakes](https://github.com/JfowlerSIAI/voidnodes-mud/commit/6f228947f7d94745a24b325edb278b2caa46896c) | 7 | 3 | Mill Deed | 2 × plant fiber, metal scraps | 8
[Cuff Lane](https://github.com/JfowlerSIAI/voidnodes-mud/commit/72f0d30962ffa464c7830f86229ff34d7795a001) | 6 | 3 | Gilt Cuff | +1 heal daily | 6
[Open Singles](https://github.com/JfowlerSIAI/voidnodes-mud/commit/eef435f1d4bd23bc96c71e1974b07d8cc04305fa) | 7 | 4 | Duck Strainer | +1 fish daily | 7
[Shell Law](https://github.com/JfowlerSIAI/voidnodes-mud/commit/16794d306b68ab53c077e45edfdfd621e50cea28) | 8 | 5 | Must Shell | +1 upgrade daily | 7
[Bag Race](https://github.com/JfowlerSIAI/voidnodes-mud/commit/cde7604f724da9c953838cda330d8df1bd76cc85) | 7 | 3 | Lap Strap | hide, torn fabric | 6
[Pear Bench](https://github.com/JfowlerSIAI/voidnodes-mud/commit/e611eed85a3933433be6b2495d686a3cc4110e7e) | 7 | 4 | Pear Mold | torn fabric, resin | 7
[Pie Reel](https://github.com/JfowlerSIAI/voidnodes-mud/commit/e41a4b441d07222fa1a67031850b03cb0e6d5dc0) | 7 | 4 | Hen Lens | +1 craft daily | 8
[Bat Rent](https://github.com/JfowlerSIAI/voidnodes-mud/commit/efdd0287082e5e5874b37d405a8c73583d593eaa) | 7 | 4 | Rent Pan | +1 upgrade daily | 7
[Dawn Call](https://github.com/JfowlerSIAI/voidnodes-mud/commit/1de7219fbd3f0a89df9084a31409675fe71bb0c8) | 7 | 3 | Pay Pin | +1 heal daily | 7
[Bread Round](https://github.com/JfowlerSIAI/voidnodes-mud/commit/9f336b8356a1a004cb36910bfcef8a72b14abe33) | 7 | 4 | Belt Sole | hide, torn fabric, bandages | 8
[Short Beat](https://github.com/JfowlerSIAI/voidnodes-mud/commit/c38f4e0599e0248af2fe9c9b3e87070ec556ad96) | 8 | 4 | Splinter Key | +1 upgrade daily | 7
[Cab Fare](https://github.com/JfowlerSIAI/voidnodes-mud/commit/b1410107bc8e5405491951d4e0e197e97d08bc0e) | 7 | 3 | Fare Wheel | +1 craft daily | 6
[Wet Sill](https://github.com/JfowlerSIAI/voidnodes-mud/commit/ac93bf40014db8c1ccb002760605192d43fcc905) | 7 | 4 | Pocket Mill | 2 × metal scraps, wire | 8
[High Sound](https://github.com/JfowlerSIAI/voidnodes-mud/commit/5608a08c8f210a8c66948a128b8f8b02309c3d76) | 8 | 4 | Depth Bob | +1 fish daily | 7
[Ninth Chair](https://github.com/JfowlerSIAI/voidnodes-mud/commit/465dbbbe3488adc6023e3a46dd3f129105a1ab9f) | 6 | 4 | Sauce Boat | 2 × preserved food | 6
[Bee Vote](https://github.com/JfowlerSIAI/voidnodes-mud/commit/0226aa3a566ea23936037c353eaab90d40adcca8) | 8 | 4 | Scout Comb | crystal shards, resin, metal scraps | 8
[Pepper Sea](https://github.com/JfowlerSIAI/voidnodes-mud/commit/eac7f20ba96a2d561208fb884a880d958d9dd2c1) | 7 | 3 | Glass Speck | +1 heal daily | 6
[Silk School](https://github.com/JfowlerSIAI/voidnodes-mud/commit/9f14cd6b46b3efc7011be901a704a949c659a300) | 8 | 5 | Gold Cocoon | +1 craft daily | 7
[Cup Chain](https://github.com/JfowlerSIAI/voidnodes-mud/commit/80e21263f676d2b07cfb9d72a6c30e67f15167b0) | 7 | 4 | Blue Handle | +1 fish daily | 7
[Acorn Ward](https://github.com/JfowlerSIAI/voidnodes-mud/commit/5a1cf6e6c8194f7549eebf3ed54e9f39f6a0320f) | 7 | 3 | Root Shears | 2 × torn fabric, plant fiber | 7
[Packet Road](https://github.com/JfowlerSIAI/voidnodes-mud/commit/0ceb29bc533d9ba02c529cb87d921c771fb907f9) | 8 | 5 | Pocket Log | +1 fish daily | 7
[Taste Cape](https://github.com/JfowlerSIAI/voidnodes-mud/commit/fdb0f60173adb45d3aa7a51c500bd3f4c3210212) | 8 | 3 | Salt Chime | +1 heal daily | 8
[Good Measure](https://github.com/JfowlerSIAI/voidnodes-mud/commit/e9233c5167e6006596199cdb0fb087c6eb9b9278) | 7 | 4 | Bread Fan | preserved food, wire | 6
[Red Foot](https://github.com/JfowlerSIAI/voidnodes-mud/commit/2d22fd46833f607c41a63a69014e6a3129517801) | 7 | 3 | Down Chart | +1 fish daily | 7
[Salt Pleat](https://github.com/JfowlerSIAI/voidnodes-mud/commit/f88158d56469fc21e335c962e9ae9ef01260485a) | 7 | 4 | Hill Thimble | +1 craft daily | 8
[Fine Chase](https://github.com/JfowlerSIAI/voidnodes-mud/commit/f283fadc2867ec967a35a3802f443a66b9b0fb21) | 8 | 4 | Ink Spur | bone needles, hide | 7
[Town Cut](https://github.com/JfowlerSIAI/voidnodes-mud/commit/0a4e4442a563918b65a2ef71d8ffe18b2e5f675f) | 7 | 4 | Proof Block | +1 upgrade daily | 7
[Sound Pit](https://github.com/JfowlerSIAI/voidnodes-mud/commit/036ab0d9a1931f7ba5ddb24a0e27a721c1e1c7c9) | 8 | 4 | Gate Bell | metal scraps, wire, rope | 8
[Bath Talk](https://github.com/JfowlerSIAI/voidnodes-mud/commit/56b784d47fd800e35aed3c0df8b0c18bf4a4aa71) | 8 | 3 | Moon Peg | frozen water, luminous moss | 7
[Penny Show](https://github.com/JfowlerSIAI/voidnodes-mud/commit/229e7334c0ed538b8b7c65d03d760221e933f1d1) | 7 | 5 | Palm Stage | +1 craft daily | 8
[Root Fair](https://github.com/JfowlerSIAI/voidnodes-mud/commit/6f45d3f2ca16581a4af3a46c3c68a26c5bb56548) | 8 | 3 | Sash Hook | +1 upgrade daily | 7
[Bowl Wood](https://github.com/JfowlerSIAI/voidnodes-mud/commit/216dfab833cf0e41ee019c41d6f137add4e87e3b) | 7 | 4 | Salt Seam | resin, coral fragments | 6
[Whisper Cliff](https://github.com/JfowlerSIAI/voidnodes-mud/commit/1504b376fe5085e593bf4eafe5d86e6e08b29822) | 7 | 4 | Word Coat | +1 heal daily | 8
[Dusk Creel](https://github.com/JfowlerSIAI/voidnodes-mud/commit/8bfe623baf44b5cc73cff55e395446a1698f07cd) | 8 | 5 | Hill Loop | +1 fish daily | 7
[Last Word](https://github.com/JfowlerSIAI/voidnodes-mud/commit/7ddbb5815ae92c96102bc4901b8a8486388c6ecc) | 7 | 3 | Supper Tin | preserved food, luminous moss | 7

</details>

## Scope and gaps

**Automated.** I ran each pair alone with `python3 main.py` from BOND through both choices in different worlds. I restarted with the find in hand, restarted after deciding and tried to claim both. I applied each commit both with `git cherry-pick` and as a single mail patch on a clean base, compared the two results and ran its tests. I checked every listed puzzle phrase through the parser, misses and hints, backtracking, maps, pre-existing saves, locked paths, beacons and return visits. I also ran both choices for every trip at shared and live tables of two, three and four. Separate controlled tests supplied injuries, stock and dice to exercise all 23 daily bonuses, including refused rolls, failure, a change of seat and the next day.

**Agent play.** Unbriefed readers tried each trip during editing. They asked about the undersides of things, tried to cheat at games and sometimes walked straight past a find they had uncovered. I took missed commands back to the writers. In one round, explorers kept 34 of 40 finds. In another, each partner got the last word in an independent copy just three motes from maturity. The partners kept five of 40. The players and conditions both changed.

**The handoff.** In the first printing, four seats in one world passed each trip from one agent reader to another partway through. They kept 24, fed 16 and took one extra trip. An automated replay in this build loaded that original save and reproduced all 42 checkpoints exactly. From a pre-collection save, the same moves with a stop to deliver the letter also worked. In another pass during editing, 40 independent visitors tried the trips one at a time from a day 18 save. They kept 31, fed nine and used one hint between them. I replayed their final walks on these files with the extra delivery. Some players had already seen names or journal lines.

**First visits.** Ten other agent readers tried the three PRs with just the game. In Silk School four went to class without starting it. After a change to the roll call all four got through on their return. Seven more agents who had a first look at that version reached the find. The ten readers divided up the other 37 trips. Each trip had one new visitor from a fresh home. Those separate visits ended in 34 keeps and three feeds. Their final walks still work here. These are observations from different setups, not a vote on balance.

**Human play.** No human feedback yet on comprehension, pacing or whether both roles have enough to do. A long trip list makes the pad and journal tall. A typed action at the wrong moment can still get a stock reply. Existing commands keep their meanings. For example, starting a sentence with `RUN` can send you home. For fixed details use `LOOK` or `IH`. For [#208](https://github.com/eleanorkonik/voidnodes-mud/issues/208) I tried [#211](https://github.com/eleanorkonik/voidnodes-mud/pull/211) separately. Three forms of `TAKE` on each of 903 fixed features led to a working `LOOK`. The change is outside this branch.

**Other work.** I tried a separate copy with just the 36 new zone files from [the collection draft](https://github.com/eleanorkonik/voidnodes-mud/tree/b1d39093851862569bead915d89546d080435e88). All 698 tests passed. All full light names worked. `SEEK HALL` alone needs another word with both Snow Hall and Mothers Hall present. The ambiguous command spent nothing. No earlier shortcut changed on main plus these 40.

Adding the other branch’s eight optional stories as well left **one failing test**. The retreat test marks Glass Dunes kept without solving its new mystery. It fails with just those stories on main too. I played each of the eight stories and checked the walk at Glass Dunes when the mystery was actually solved. [Control and reproduction](https://github.com/eleanorkonik/voidnodes-mud/issues/177#issuecomment-8182352170). Neither the 36 drafts nor the eight stories are part of this download.

As a further check on that mix, I ran a fresh world at each table size from one to four. Each visited all 93 lights, finished all 91 zone mysteries and joined the five habitats on day 94. I kept the 53 dearest finds and fed the cheapest 40 for 274. They had rolled the same low 46 at the start. In all four worlds the seed first reached maturity on day 81. After the joins the solo game had 338 lifetime and 30 left. The other three had 335 lifetime and 27 left. The replay above needs only this collection and covers the shorter 53-trip route.
