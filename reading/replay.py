"""Replay a low-roll campaign at one keyboard. Spoilers. Python 3.10+.

Run from the game root with python3 reading/replay.py 1 (or 2, 3 or 4).
The only save directory used is a new temporary folder. No network calls.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import io
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from engine import fisheries, save
from main import Game


def trips():
    for row in (HERE / "trips.txt").read_text(encoding="utf-8").splitlines():
        route, choice = row.split(" | ")
        yield route, choice


def transcript(seats):
    """Each line is a sitting. End the game and reload between lines."""
    def player(i, role="explorer"):
        return f"pass {1 + i % seats}/switch {role}/" if seats > 1 else ""

    alone = seats == 1
    yield ("bond/Pippin/look/invoke trash/scavenge/scavenge/east/north/"
           "check skerry/switch explorer/south/south" + ("" if alone else f"/players {seats}"))
    yield "feed preserved food/check seed"
    back = "south/south/" if alone else ""
    for i, (route, choice) in enumerate(trips()):
        yield player(i) + route
        name = choice.split(" ", 1)[1]
        if seats > 1 and i % 2:
            yield f"give {name} to steward/" + player(i + 1, "steward") + choice + "/switch explorer"
        elif i == 0:
            home = back if alone else "east/south/"
            yield (player(1) + choice + "/switch steward/" + home +
                   "build water collection east of shelter/switch explorer")
        else:
            yield player(i + 1) + choice

        if name == "Pocket Mill":
            yield "switch steward/" + back + "craft basic tools/switch explorer"
        if alone and name == "Gate Bell":
            # In the solo run the first tool roll failed.
            yield "switch steward/south/south/invoke green thumb/craft basic tools/switch explorer"
        if name == "Moon Peg":
            yield "switch steward/" + back + "take frozen water/build fish pond north of water/switch explorer"
            yield "north/north/east/north/stock pond/south/west/south/south"

    for place, way, reverse in [
        ("Root Fair", "northwest", "southeast"),
        ("Bowl Wood", "southwest", "northeast"),
        ("Whisper Cliff", "southeast", "northwest"),
        ("Dusk Creel", "east", "west"),
        ("Last Word", "northeast", "southwest"),
    ]:
        graft = "graft " + place
        to, away = "", ""
        if place == "Dusk Creel":
            # Wrong bank. The freshwater site needs the stocked pond.
            yield "switch steward/graft Dusk Creel east 40/switch explorer"
            to, away = "north/north/east/north/", "/south/west/south/south"
        # Preview, offer one too few, pay once, try to pay twice, walk as both roles.
        yield "switch steward/" + back + to + graft + "/" + graft + " " + way + " 39"
        back = ""
        yield graft + " " + way + " 40"
        yield way
        yield reverse
        yield graft + " " + way + " 40" + away
        yield "switch explorer/" + to + way
        yield reverse
        if away:
            yield away[1:]
    yield "switch steward/check seed"
    yield "switch explorer/check seed"


def snapshot(game):
    state = game.state
    # Loading normalizes the cleared list and creates empty journals.
    return (game.seed.total_motes_fed, game.seed.motes, game.seed.growth_stage,
            game.steward.inventory, game.explorer.inventory, state["zones_cleared"],
            sorted(state.get("cleared_zones", [])), state["day"], state.get("quests", {}),
            state["explorer_location"], state["steward_location"], state["current_phase"],
            state.get("artifacts_status", {}), state.get("shared_turns"), state.get("grafted_zones", {}))


def play(seats, show):
    random.seed(19)
    game = Game()
    with redirect_stdout(io.StringIO()):
        game.new_game()
    assert game.seed.total_motes_fed == 30 and game.seed.motes == 15
    stock = [p.stem for p in (HERE.parent / "data/zones").glob("*.json")]
    rolled = [game.artifacts_db[game.state["zone_artifacts"][k]]["mote_value"] for k in stock]
    assert len(rolled) == 5 and sum(rolled) == 46
    first = None
    rewards = Counter()
    votes = Counter()
    away = 0
    got = 0
    by_find = dawn = spent = 0
    checked_walks = Counter()
    refused = Counter()
    print(f"{seats} seat(s). Starting at 30, initial five worth {sum(rolled)}.")
    for turn, raw in enumerate(transcript(seats), 1):
        before = game.seed.total_motes_fed
        balance = game.seed.motes
        count = game.state["zones_cleared"]
        done = set(game.state.get("cleared_zones", []))
        source = game.current_room()
        day = game.state["day"]
        moves = raw.split("/") + ["quit"]
        output = io.StringIO()
        with redirect_stdout(output), patch("builtins.input", side_effect=moves):
            game.run()
        text = output.getvalue()
        assert "Unknown command:" not in text, (turn, raw)
        if show:
            print(f"\n{turn:03}  {raw}\n{text}")
        memory = snapshot(game)
        game = Game()
        with redirect_stdout(io.StringIO()):
            game.load("pippin")
        assert snapshot(game) == memory, (turn, raw)
        if "build water collection" in raw:
            assert "skerry_water" in game.rooms
        if "build fish pond" in raw:
            assert "skerry_pond" in game.rooms
        if "stock pond" in raw:
            assert "Two fish slip into the pond" in text
        lifetime = game.seed.total_motes_fed
        growth = lifetime - before
        if "seek home" in raw:
            away += 1
            assert game.state["day"] == away + 1
            assert game.state["explorer_location"] == "skerry_landing"
            assert game.seed.motes == balance - 1 + growth
            assert game.state["zones_cleared"] == count
            dawn += growth
        elif game.state["zones_cleared"] > count:
            got += 1
            assert away == got == count + 1
            key, = set(game.state["cleared_zones"]) - done
            item = game.state["zone_artifacts"][key]
            status = game.state["artifacts_status"][item]
            verb = "keep" if status == "kept" else "feed"
            name = game.artifacts_db[item]["name"]
            assert (verb + " " + name) in raw.split("/")
            assert growth == (game.artifacts_db[item]["mote_value"] if verb == "feed" else 0)
            rewards[status] += 1
            if seats > 1:
                voter = next(int(line.split()[1]) for line in raw.split("/") if line.startswith("pass "))
                votes[voter] += 1
            by_find += growth
            if got % 10 == 0 or got == 53:
                print(f"Day {game.state['day']:2}  Trips {got:2}  Lifetime {lifetime}  Balance {game.seed.motes}")
        elif raw.startswith("feed preserved food"):
            assert growth == 1
        elif "graft " in raw:
            assert growth == 0
            if "40 motes spent" in text:
                assert balance - game.seed.motes == 40
                spent += 40
            else:
                assert balance == game.seed.motes
                reasons = ["stocked fish pond", "Joining costs 40 motes", "already inside"]
                reason, = [phrase for phrase in reasons if phrase in text]
                refused[reason] += 1
        elif spent and raw.split("/")[-1] in ("northwest", "southwest", "southeast", "northeast", "east", "west"):
            role = game.state["current_phase"]
            room = game.current_room()
            if room.zone != "skerry":
                join = game.state["grafted_zones"][room.zone]
                assert room.id == join["entry"]
                checked_walks[role, room.zone] += 1
            else:
                join = game.state["grafted_zones"][source.zone]
                assert room.id in ("skerry_landing", "skerry_pond")
                assert source.id == join["entry"]
            assert (game.seed.motes, game.state["day"]) == (balance, day)
        if before < 300 <= lifetime:
            assert game.state["zones_cleared"] > count
            assert first is None and "GROWS STRONGER" in text
            first = game.state["day"], before, lifetime
            print(f"Reached maturity on day {first[0]} with {name}, {before} to {lifetime}.")
        if raw.startswith("switch ") and raw.endswith("/check seed"):
            assert "(mature)" in text.lower()
    assert first == (38, 296, 303)
    assert got == away == len(set(game.state["cleared_zones"])) == 53
    assert rewards == {"fed": 22, "kept": 31}
    assert (by_find, dawn, spent) == (282, 18, 200)
    assert game.seed.total_motes_fed == 30 + 1 + by_find + dawn == 331
    assert game.seed.motes == 15 + 1 + by_find + dawn - away - spent == 63
    assert game.seed.growth_stage == 4 and len(game.state["grafted_zones"]) == 5
    assert refused == {"stocked fish pond": 1, "Joining costs 40 motes": 5, "already inside": 5}
    assert checked_walks == {(role, place): 1 for place in game.state["grafted_zones"]
                             for role in ("steward", "explorer")}
    assert fisheries.population(game.rooms["skerry_pond"].resources, game.state["day"]) >= 2
    if seats > 1:
        assert set(votes) == set(range(1, seats + 1))
        print("Choices by seat", dict(sorted(votes.items())))
    print(f"Passed after {turn} reloads. Kept 31, fed 22. Five joins. Balance 63.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Please run without -O so checks stay on.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("seats", type=int, nargs="?", default=1, choices=range(1, 5))
    cli.add_argument("--show", action="store_true", help="show the full transcript, including solutions")
    opts = cli.parse_args()
    with TemporaryDirectory() as folder, patch.object(save, "SAVE_DIR", Path(folder)):
        play(opts.seats, opts.show)
