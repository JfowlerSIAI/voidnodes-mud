"""Visit one light in a temporary world. Use main.py to keep a game."""
from contextlib import ExitStack, redirect_stdout
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

LIGHTS = (
    ("Snow Hall", "Left behind"),
    ("Atlas Tide", "Left behind"),
    ("Stair Sale", "Left behind"),
    ("Shade Loft", "Left behind"),
    ("Cheap Seats", "Left behind"),
    ("Bean Stakes", "House rules"),
    ("Cuff Lane", "House rules"),
    ("Open Singles", "House rules"),
    ("Shell Law", "House rules"),
    ("Bag Race", "House rules"),
    ("Pear Bench", "On oath"),
    ("Pie Reel", "On oath"),
    ("Bat Rent", "On oath"),
    ("Dawn Call", "On oath"),
    ("Bread Round", "On oath"),
    ("Short Beat", "Night work"),
    ("Cab Fare", "Night work"),
    ("Wet Sill", "Night work"),
    ("High Sound", "Night work"),
    ("Ninth Chair", "Night work"),
    ("Bee Vote", "Small lives"),
    ("Pepper Sea", "Small lives"),
    ("Silk School", "Small lives"),
    ("Cup Chain", "Small lives"),
    ("Acorn Ward", "Small lives"),
    ("Packet Road", "Far shores"),
    ("Taste Cape", "Far shores"),
    ("Good Measure", "Far shores"),
    ("Red Foot", "Far shores"),
    ("Salt Pleat", "Far shores"),
    ("Fine Chase", "In print"),
    ("Town Cut", "In print"),
    ("Sound Pit", "In print"),
    ("Bath Talk", "In print"),
    ("Penny Show", "In print"),
    ("Root Fair", "Next door"),
    ("Bowl Wood", "Next door"),
    ("Whisper Cliff", "Next door"),
    ("Dusk Creel", "Next door"),
    ("Last Word", "Next door"),
)


def choose(words):
    text = " ".join(" ".join(words).casefold().split())
    if text in ("list", "--list", "-l"):
        print("Pick a number or name. Try python3 reading/visit.py Bean Stakes.")
        for n, (name, trail) in enumerate(LIGHTS):
            if n % 5 == 0:
                print(f"\n{trail}")
            print(f"   {n+1:02}   {name}")
        return None
    if not text:
        return LIGHTS[0][0]
    for i, (name, _) in enumerate(LIGHTS, 1):
        if text in (name.casefold(), str(i), f"{i:02}"):
            return name
    raise SystemExit("No such light. Try python3 reading/visit.py list.")


def visit(name):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import main
    from engine import display, save

    display.ensure_utf8_console()
    key = name.lower().replace(" ", "_")
    with TemporaryDirectory(prefix="voidnodes-visit-") as path, patch.object(save, "SAVE_DIR", Path(path)):
        game = main.Game()
        # Advance only in this disposable world. The game deals the sky and handles every move.
        with ExitStack() as quiet:
            quiet.enter_context(redirect_stdout(io.StringIO()))
            opening = iter(("skip", "east", "south"))
            entered = confirm = False
            prior = None

            def at_the_door(prompt):
                nonlocal entered, confirm, prior
                if entered:
                    return input(prompt)
                command = next(opening, None)
                if command:
                    return command
                if game.current_room().id != "skerry_landing":
                    raise SystemExit("The pad has moved. Try python3 main.py for the full game.")
                sky = game.state["sky"]
                if key not in sky["near"]:
                    if confirm:
                        confirm = False
                        return "seek farther yes"
                    if key not in sky["deck"] or prior == sky["near"]:
                        raise SystemExit("That light is out of reach in this copy.")
                    prior = list(sky["near"])
                    confirm = True
                    return "seek farther"
                entered = True
                quiet.close()
                print("One visit  ·  " + name)
                print("This world goes away when you quit. Use python3 main.py to keep a world.")
                print("\n" + prompt + "SEEK " + name.upper())
                return "seek " + name

            with patch.object(main, "input", at_the_door, create=True):
                game.start()
    print("\nThe visit is over. The temporary saves are gone.")


if __name__ == "__main__":
    selected = choose(sys.argv[1:])
    if selected:
        visit(selected)
