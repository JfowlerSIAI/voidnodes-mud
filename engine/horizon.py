"""The skerry moves only by choice. Save zone IDs, never a pack index."""
import random

from engine import display


def shuffle(keys):
    random.shuffle(keys)


def prepare(state):
    """Freeze one draw per world. Later packs join the tail of the deck."""
    sky = state.setdefault("sky", {"near": [], "passed": [], "deck": []})
    dealt = set(sky["near"] + sky["passed"] + sky["deck"])
    fresh = [k for k in state["zones"] if k not in dealt]
    if fresh:
        shuffle(fresh)
        sky["deck"].extend(fresh)
    if not sky["near"] and not sky["passed"]:
        sky["near"], sky["deck"] = sky["deck"][:4], sky["deck"][4:]


def known(game, key):
    entry = game.rooms.get(game.state["zones"][key]["entry_room"])
    return (key in game.state.get("beacons", {}) or key in game.state.get("cleared_zones", [])
            or bool(entry and entry.discovered))


def nearby(state):
    return state["sky"]["near"]


def ahead(game):
    state = game.state
    for key in state["sky"]["deck"]:
        zone = state["zones"].get(key)
        if (zone and key not in state.get("grafted_zones", {})
                and zone["entry_room"] in game.rooms and not known(game, key)):
            yield key


def advance(game, args, warning):
    from itertools import islice

    state = game.state
    if game.current_room().id != "skerry_landing" or state["current_phase"] != "explorer":
        display.info("Only the explorer at the pad can move the skerry.")
        return
    group = list(islice(ahead(game), 4))
    if not group:
        display.narrate("No new lights shine beyond this sky.")
        return
    here = [k for k in nearby(state) if k in state["zones"]]
    lost = [k for k in here if not known(game, k) and k not in state.get("grafted_zones", {})]
    plan = (here, lost, group)
    if args != ["yes"] or warning != plan:
        if lost:
            display.prose("You will lose these places for good:")
            for key in lost:
                display.prose("• " + state["zones"][key]["name"])
        display.prose("The whole skerry will move. You can still visit places you know.")
        display.prose("Type SEEK FARTHER YES to move. Do anything else to stay.")
        game._sky_warning = plan
        return
    old = state["sky"]
    rest = old["deck"][old["deck"].index(group[-1]) + 1:]
    state["sky"] = {"near": group, "passed": old["passed"] + here, "deck": rest}
    # A live host saves its candidate after the command.
    if not getattr(game, "_sky_seat", None) and not game.try_save(silent=True):
        state["sky"] = old
        display.info("The skerry stayed put.")
        return
    display.narrate("The skerry slides through the dark. New lights come into view.")
    game.cmd_look([])
