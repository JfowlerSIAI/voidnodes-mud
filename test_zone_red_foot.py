"""Red Foot through the parser, with fresh and older temporary worlds."""
import io
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from engine import parser, save, zones
from main import Game
from test_first_rooms import bring_into_view


CHART = "red_foot_down_chart"
QUEST = "zone:red_foot"


class RedFootTrips(unittest.TestCase):
    def setUp(self):
        self.addCleanup(random.setstate, random.getstate())
        random.seed(3)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        slots = patch.object(save, "SAVE_DIR", Path(tmp.name))
        slots.start()
        self.addCleanup(slots.stop)

    def start(self):
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.new_game()
        self.play("skip/east/south")

    def play(self, commands):
        with redirect_stdout(io.StringIO()) as out:
            for cmd in commands.split("/"):
                self.game.handle_command(*parser.parse(cmd))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def retrieve(self, bed="choose round cups"):
        bring_into_view(self.game, "red_foot")
        self.assertIn("red foot", self.play("seek"))
        arrival = self.play("seek Red Foot")
        self.assertIn("back of your own head", self.play("look beads"))
        self.assertIn("roof of it is pink", self.play("look at fish"))
        self.assertIn("air and drinks", arrival)
        self.assertIn("upside down", arrival)
        self.assertIn("two more cups", self.play("east"))
        self.assertEqual(self.game.current_room().resources["fish_water"], "wild")
        self.play("fish stock")
        self.assertIn("knuckles", self.play("west/north"))
        self.assertIn("a turn on the bottom", self.play("quests"))
        self.assertIn("blue thread", self.play("look at fourth toe"))
        self.assertIn("brass bell", self.play("look thread"))
        self.assertIn("blue sock", self.play("look bell"))
        self.assertIn("eyelashes", self.play("look sock"))
        self.assertIn("door in a gale", self.play("hold out palm"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("six inches", self.play("hold out one finger"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertIn("quiet ride", self.play("quests"))
        self.assertIn("round cups", self.play("east"))
        self.assertIn("two beds of down", self.play("look"))
        self.assertIn("cold to the roots", self.play("look dents"))
        self.assertIn("drop of water", self.play("look at cups"))
        self.assertIn("folded wings", self.play("look beds"))
        self.assertIn("small bare stove", self.play("put bird in forks"))
        self.assertIn("small bare stove", self.play("bed on right"))
        self.assertIn("comma", self.play("look in drop of water"))
        self.assertIn("bubbles", self.play("look at fish"))
        self.assertIn("rests its weight", self.play("look bubbles"))
        self.assertIn("bare stove", self.play("forks"))
        self.reload()
        self.assertIn("quiet ride", self.play("quests"))
        self.assertIn("sleeve marks", self.play(bed))
        self.assertIn("elbows", self.play("look sleeve marks"))
        self.assertIn("tips of your fingers", self.play("look in sleeves"))
        self.assertIn("blue sleeves", self.play("north"))
        self.assertIn("bare air", self.play("north"))
        self.assertEqual(self.game.current_room().id, "red_foot_rim")
        self.assertIn("short strokes", self.play("east"))
        self.assertIn("little red fan", self.play("look lamp"))
        self.assertIn("free arm", self.play("west"))
        self.assertIn("heart travel", self.play("hint"))
        self.assertIn("wet sock", self.play("long strokes"))
        self.assertIn("with your heart", self.play("look foot"))
        self.play("say short strokes with both feet")
        self.assertIn("hold a bed level", self.play("quests"))
        self.assertIn("bare air", self.play("north"))
        solved = self.play("flap a little")
        self.assertIn("you are the ground", solved)
        self.assertIn("down chart", solved)
        self.assertIn("north at the lookout", solved)
        self.assertEqual(self.game.current_room().id, "red_foot_rim")
        self.assertIn("toward dawn", self.play("look"))
        self.assertIn("fourth toe rest", self.play("look foot"))
        self.assertIn("three toes", self.play("look red foot"))
        self.assertIn("piece of the sky", self.play("look foot"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("hot pennies", self.play("north"))
        self.assertEqual(self.game.current_room().id, "red_foot_light")
        for cmd in ("map", "map Red Foot", "map all"):
            self.assertIn("red foot", self.play(cmd))
        self.assertNotIn("hot pennies", self.play("south/north"))
        description = self.play("look Down Chart")
        self.assertIn("+1", description)
        self.assertIn("7 motes", description)
        self.play("take Down Chart")
        self.reload()
        self.assertIn(CHART, self.game.explorer.inventory)
        self.play("south/south/west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        result = self.play(choice + " Down Chart")
        self.assertIn("fresh dents" if status == "kept" else "arms down", result)
        self.reload()
        self.play("keep Down Chart/feed Down Chart")
        self.assertEqual(self.game.state["artifacts_status"][CHART], status)
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(CHART, self.game.explorer.inventory)

    def test_fresh_keep(self):
        self.start()
        self.retrieve("left bed")
        self.decide("keep", "kept", 0)
        first = zones.use_bonus(self.game.state, "fish")
        self.assertIsNotNone(first)
        self.assertIn("down chart", first.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("red_foot", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["red_foot"], CHART)
        for zone, original in old.items():
            self.assertEqual(choices[zone], original)
        self.retrieve("put bird in cups")
        self.decide("feed", "fed", 7)
        self.assertIsNone(self.game.artifacts_db[CHART]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))
