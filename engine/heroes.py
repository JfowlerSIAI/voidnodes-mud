"""Shared adventurers. Names are labels, never role or save-slot keys."""
from engine import display

HAIR = ("braids", "curls", "crop", "bald", "waves")
EYES = ("brown", "blue", "grey", "green", "gold")
ROLES = ("steward", "explorer")


def describe(game, role):
    name = getattr(game, role).name
    look = game.state.get("looks", {}).get(role)
    if look:
        hair, eyes = look
        cut = {"crop": "short hair", "bald": "a shaved head"}.get(hair, hair)
        display.narrate(f"{name} has {cut} and {eyes} eyes.")


def customize(game, args):
    if not args:
        for role in ROLES:
            display.prose(f"{role.title()} · {getattr(game, role).name}")
            describe(game, role)
        display.prose("Pick a name for each role. Hair and eyes are up to you.")
        display.prose("HERO STEWARD Fern braids grey  or  HERO EXPLORER Kit")
        display.prose("Hair: " + ", ".join(HAIR))
        display.prose("Eyes: " + ", ".join(EYES))
        return
    if len(args) not in (2, 4) or args[0] not in ROLES:
        display.info("Use HERO for names and looks.")
        return
    role, name = args[:2]
    other = "explorer" if role == "steward" else "steward"
    taken = {"seed", "tuft", "self", "me", "myself", "to", "focus", "a", "an", "the",
             "at", *ROLES, game.seed_name.lower(), getattr(game, other).name.lower()}
    for key, npc in game.npcs_db.items():
        if key != "sevarik":
            taken.update((key, npc["name"].lower()))
    if not name.isalpha() or not 1 <= len(name) <= 16 or name in taken:
        display.info("Pick a free name. Use 1 to 16 letters.")
        return
    if len(args) == 4:
        if args[2] not in HAIR or args[3] not in EYES:
            display.info("Use HERO to see hair and eye choices.")
            return
        game.state.setdefault("looks", {})[role] = args[2:]
    hero = getattr(game, role)
    old = hero.name
    hero.name = game.state[role + "_name"] = name.capitalize()
    game.state[role]["name"] = hero.name
    if role == "explorer" and "sevarik" in game.npcs_db:
        game.npcs_db["sevarik"]["name"] = hero.name
    if game.agents_db.get(old.lower(), {}).get("role") == role:
        agent = game.agents_db.pop(old.lower())
        agent["name"] = hero.name
        speech = agent.get("dialogue", {})
        if "greeting" in speech:
            speech["greeting"] = speech["greeting"].replace(old, hero.name, 1)
        game.agents_db[hero.name.lower()] = agent
    display.prose(f"{hero.name} is the {role}.")
    describe(game, role)
