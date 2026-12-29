"""Walk Cab Fare through the parser in fresh and older worlds."""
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


WHEEL = "cab_fare_wheel"


class CabFareTrips(unittest.TestCase):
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
            for command in commands.split("/"):
                self.game.handle_command(*parser.parse(command))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def steal_an_hour(self):
        bring_into_view(self.game, "cab_fare")
        self.assertIn("cab fare", self.play("seek"))
        self.assertIn("last three steps", self.play("seek Cab Fare"))
        self.assertIn("little hook", self.play("look under bottom step"))
        self.assertIn("little hook", self.play("look at the bottom step"))
        self.assertIn("three slats", self.play("east"))
        self.assertIn("white glove", self.play("north"))
        self.assertIn("runs out of clock", self.play("look clock"))
        self.assertIn("dime with a hole", self.play("look cup"))
        self.assertIn("one hour", self.play("east"))
        self.assertIn("rear axle", self.play("south/south/west"))
        self.assertEqual(self.game.current_room().id, "cab_fare_rank")
        self.play("north/west")
        self.assertIn("another wheel", self.play("read board"))
        self.assertIn("pinch of salt", self.play("look through the hole"))
        self.assertIn("folded note", self.play("look under pillow"))
        self.assertIn("one long sheet", self.play("look toes"))
        self.assertIn("cold feet", self.play("look sheet"))
        self.assertIn("soles", self.play("read folded note"))
        self.assertIn("red paint", self.play("look soles"))
        self.assertIn("sooner", self.play("turn slat"))
        self.assertIn("warm glove", self.play("hold hands"))
        self.assertIn("before midnight", self.play("hint"))
        self.play("turn wheel to nearly early")
        self.assertIn("three slats", self.play("look"))
        self.assertIn("eleven thirty", self.play("turn the wheel to early"))
        self.assertIn("other half hour", self.play("quests"))
        self.reload()
        self.assertIn("share a pear", self.play("east"))
        self.assertIn("early still lit", self.play("read board"))
        self.assertIn("heap of salt", self.play("look through hole"))
        self.assertIn("pear is whole", self.play("early"))
        self.assertIn("stem for a handle", self.play("cut pear in three"))
        self.assertIn("whole hour", self.play("set departure to late"))
        self.assertIn("cloth map", self.play("south"))
        self.assertIn("finger", self.play("read map"))
        self.assertIn("small duck", self.play("look in hole"))
        self.assertIn("two heads", self.play("look duck"))
        self.assertIn("red flower", self.play("look in mirror"))
        self.assertIn("driver taps", self.play("look carnation"))
        self.assertIn("one dime at a time", self.play("look coins"))
        self.assertIn("single thread", self.play("look pockets"))
        self.assertIn("skirt", self.play("press clock button"))
        self.play("press pond clock button")
        self.assertIn("wound tight", self.play("west"))
        solved = self.play("hold pond still")
        self.assertIn("tires", solved)
        self.assertIn("remembers her wings", self.play("look shoes"))
        self.assertIn("red flower", self.play("look mirror"))
        self.assertIn("fare wheel", solved)
        self.assertEqual(self.game.current_room().id, "cab_fare_rank")
        self.assertIn("three pairs of shoes", self.play("look"))
        self.assertIn("complete", self.play("quests"))

    def bring_wheel_home(self):
        self.assertIn("footprints", self.play("west"))
        self.assertIn("without turning round", self.play("look pond"))
        self.assertIn("all going the other way", self.play("look under paint"))
        self.assertEqual(self.game.current_room().id, "cab_fare_pond")
        for command in ("map", "map Cab Fare", "map all"):
            self.assertIn("cab fare", self.play(command))
        self.assertIn("three pairs of shoes", self.play("east"))
        self.assertNotIn("footprints", self.play("west"))
        wheel = self.play("look Fare Wheel")
        self.assertIn("craft", wheel)
        self.assertIn("6 motes", wheel)
        self.play("take Fare Wheel")
        self.reload()
        self.assertIn(WHEEL, self.game.explorer.inventory)
        self.play("east/north/west/west/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Fare Wheel")
        self.reload()
        self.play("keep Fare Wheel/feed Fare Wheel")
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["artifacts_status"][WHEEL], status)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(WHEEL, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[WHEEL]["location"])

    def test_keep_in_fresh_world(self):
        self.start()
        self.steal_an_hour()
        self.bring_wheel_home()
        self.decide("keep", "kept", 0)
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
        bonus = zones.use_bonus(self.game.state, "craft")
        self.assertIn("fare wheel", bonus.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))

    def test_feed_in_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        original = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("cab_fare", original)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["cab_fare"], WHEEL)
        for zone, artifact in original.items():
            self.assertEqual(choices[zone], artifact)
        self.steal_an_hour()
        self.bring_wheel_home()
        self.decide("feed", "fed", 6)
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))
