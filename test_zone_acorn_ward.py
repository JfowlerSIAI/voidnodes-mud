import io
import random
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from engine import parser, save
from main import Game
from test_first_rooms import bring_into_view


ZONE = "acorn_ward"
SHEARS = "acorn_ward_root_shears"
QUEST = "zone:acorn_ward"


class AcornWardTrips(unittest.TestCase):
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
            for line in commands.split("/"):
                self.game.handle_command(*parser.parse(line))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def retrieve(self):
        bring_into_view(self.game, "acorn_ward")
        self.assertIn("acorn ward", self.play("seek"))
        self.assertNotIn("both ends of a tree", self.play("quests"))
        arrival = self.play("seek Acorn Ward")
        self.assertIn("spoonful of snow", arrival)
        self.assertIn("back of your neck", arrival)
        self.assertIn("comes over to meet", self.play("look wrist"))
        self.assertIn("bit of tongue", self.play("look paw"))
        self.assertIn("takes it away", self.play("look grass"))
        self.assertIn("very warm one", self.play("look claws"))
        self.assertIn("half done", self.play("north"))
        self.assertIn("root hair", self.play("east"))
        self.assertEqual(self.game.current_room().id, "acorn_ward_block")
        self.assertIn("small lump", self.play("look paw"))
        self.assertIn("whisker of grass", self.play("look"))
        self.assertIn("each breath", self.play("look grass"))
        self.assertIn("a much finer coat", self.play("look in wrist"))
        self.assertIn("finer coat", self.play("look in paw"))
        self.assertIn("folded note", self.play("look crumb"))
        self.assertIn("fetch a crumb", self.play("read folded note"))
        self.assertIn("seventh", self.play("look table"))
        self.assertIn("gives a kick", self.play("tickle paw"))
        self.assertIn("grass goes in", self.play("pull grass"))
        self.play("snip the honey")
        self.assertIn("half done", self.play("look"))
        self.assertIn("breakfast gone", self.play("snip the acorn"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertIn("lost breakfast", self.play("quests"))
        self.assertIn("horn spoon", self.play("north"))
        self.assertNotIn("plant_fiber", self.game.explorer.inventory)
        self.assertIn("plant fiber", self.play("east"))
        self.assertEqual(self.game.current_room().id, "acorn_ward_loaf")
        self.assertIn("fish bones", self.play("south/south/west"))
        self.assertIn("wood chip", self.play("look comb"))
        self.assertIn("got up too soon", self.play("look roots"))
        self.assertIn("in bed", self.play("look wood chip"))
        self.assertIn("four pairs of boots", self.play("look front door"))
        self.assertIn("mayflies", self.play("south"))
        self.play("take plant fiber/north/east/north/north")
        self.assertIn("plant_fiber", self.game.explorer.inventory)
        self.assertIn("fill the bowl", self.play("look handle"))
        self.assertIn("dimple", self.play("push spoon to salt"))
        self.assertIn("grain of salt", self.play("honey"))
        self.assertIn("as thin as paper", self.play("look honey"))
        self.reload()
        self.assertIn("lost breakfast", self.play("quests"))
        self.assertIn("hot sausage", self.play("push spoon to nut meat"))
        crossing = self.play("east")
        self.assertIn("thousand years", crossing)
        self.assertIn("ragged mouthful", crossing)
        self.assertIn("daylight", self.play("look wedge"))
        self.assertIn("plant_fiber", self.game.explorer.inventory)
        self.play("west/drop plant fiber")
        self.assertNotIn("plant_fiber", self.game.explorer.inventory)
        self.assertNotIn("thousand years", self.play("east"))
        self.assertEqual(self.game.current_room().id, "acorn_ward_ear")
        self.assertIn("small brown paw", self.play("west/take plant fiber/south"))
        self.assertIn("little toe", self.play("look paw"))
        self.assertIn("root hair", self.play("look little toe"))
        self.assertIn("way back", self.play("look bow"))
        self.assertIn("lining", self.play("look mitten"))
        self.assertIn("two threads", self.play("hint"))
        self.assertIn("butter line", self.play("steer shears to knot"))
        self.assertIn("root hair", self.play("east"))
        self.assertIn("root shears", self.play("steer shears to fork"))
        self.assertIn("cool edge", self.play("look"))
        self.assertIn("wet a tooth", self.play("look leaf"))
        self.assertIn("caught on a splinter", self.play("look paw"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        cellar = self.play("east")
        self.assertIn("great pair", cellar)
        self.assertIn("little pair", cellar)
        self.assertIn("take the root shears", cellar)
        for command in ("map", "map Acorn Ward", "map all"):
            self.assertIn("acorn ward", self.play(command))
        self.assertIn("7 motes", self.play("look Root Shears"))
        self.assertIn("7 motes", self.play("look root"))
        self.play("west/east/take Root Shears")
        self.reload()
        self.assertIn(SHEARS, self.game.explorer.inventory)
        self.assertIn("groove in the horn", self.play("look root"))
        self.assertIn("7 motes", self.play("look Root Shears"))
        self.assertIn("plant_fiber", self.game.explorer.inventory)
        self.play("west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, supplies, motes):
        self.retrieve()
        expected = Counter(self.game.current_room().items) + Counter(supplies)
        before = self.game.seed.total_motes_fed
        self.play(choice + " Root Shears")
        self.reload()
        self.play("keep Root Shears/feed Root Shears")
        self.assertEqual(Counter(self.game.current_room().items), expected)
        self.assertEqual(self.game.seed.total_motes_fed - before, motes)
        self.assertEqual(self.game.state["artifacts_status"][SHEARS], status)
        self.assertNotIn(SHEARS, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[SHEARS]["location"])
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_keep_fresh_world(self):
        self.start()
        self.decide("keep", "kept", ["torn_fabric", "torn_fabric", "plant_fiber"], 0)

    def test_feed_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn(ZONE, old)
        self.reload()
        self.assertEqual(self.game.state["zone_artifacts"][ZONE], SHEARS)
        for zone, original in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], original)
        self.decide("feed", "fed", [], 7)
