"""Bean Stakes through typed commands and temporary save slots."""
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


DEED = "bean_stakes_mill_deed"


class BeanStakesTests(unittest.TestCase):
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
        self.play("skip", "east", "south")

    def play(self, *commands):
        with redirect_stdout(io.StringIO()) as out:
            for command in commands:
                self.game.handle_command(*parser.parse(command))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def retrieve(self, opening):
        bring_into_view(self.game, "bean_stakes")
        self.assertIn("bean stakes", self.play("seek"))
        self.assertNotIn("the last hand", self.play("quests"))
        self.assertIn("bare nail", self.play("seek Bean Stakes"))
        self.assertIn("much smaller pair", self.play("look nail"))
        self.assertEqual(self.game.current_room().id, "bean_stakes_road")
        self.assertIn("four cards", self.play("north"))
        self.assertIn("half moon", self.play("look at boots"))
        self.assertIn("loop gets smaller", self.play("look in sleeve"))
        self.assertIn("winner sits", self.play("look under stool"))
        self.assertIn("white moth", self.play("stake mill"))
        self.assertIn("pond slips up", self.play("choose it"))
        self.assertIn("left wing", self.play("look at moth"))
        self.assertIn("down the sleeve", self.play("look at wing"))
        self.play("pin pond twice")
        self.assertIn("which card first", self.play("look"))
        self.assertIn("which card should", self.play("quests"))
        self.assertIn("friend on either side", self.play("hint"))
        self.assertIn("thread snaps", self.play(opening))
        self.assertIn("beside your pond", self.play("quests"))
        self.assertIn("dry pond", self.play("east"))
        self.assertIn("half a check", self.play("look beans"))
        self.assertIn("half a check", self.play("look slate"))
        self.assertIn("your pond faces", self.play("west"))
        self.reload()
        self.assertIn("two short bits", self.play("look at cuff"))
        self.assertIn("boot lace", self.play("look under table"))
        self.assertIn("little copy", self.play("read Mill Deed"))
        self.assertIn("a tie", self.play("bet on road"))
        self.assertIn("your pond faces", self.play("look"))
        self.assertIn("cup jumps", self.play("stake rain"))
        self.assertIn("scrap of red lining", self.play("look pocket"))
        self.assertIn("stop the wheel", self.play("quests"))
        self.assertIn("six short cuts", self.play("west"))
        self.assertIn("spoons", self.play("north"))
        self.assertIn("two gates", self.play("east"))
        self.assertIn("sweeps the steps", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bean_stakes_cut")
        self.assertIn("white root", self.play("look at brass key"))
        self.assertIn("halfway", self.play("look teeth"))
        self.assertIn("circle of rust", self.play("look at empty cup"))
        self.assertIn("braided", self.play("look wool"))
        self.assertIn("wheel goes on", self.play("pull wool out"))
        self.assertIn("thin, cross cry", self.play("move stone to mint"))
        self.assertIn("half a ring", self.play("move it to the mill end"))
        self.assertIn("half moon of dust", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("wet prints", self.play("look"))
        self.assertIn("in the air", self.play("look prints"))
        self.assertIn("step to spare", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bean_stakes_mill")
        for command in ("map", "map bean stakes", "map all"):
            self.assertIn("bean stakes", self.play(command))
        description = self.play("look Mill Deed")
        self.assertIn("plant fiber", description)
        self.assertIn("8 motes", description)
        self.play("south", "south")
        self.assertIn("bare nail", self.play("south"))
        self.assertIn("free of charge", self.play("read plate"))
        self.assertIn("clean and white", self.play("look snail"))
        self.play("north", "north")
        self.assertNotIn("step to spare", self.play("north"))
        self.play("take Mill Deed")
        self.reload()
        self.assertIn(DEED, self.game.explorer.inventory)
        self.play("south", "south", "south", "seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def settle(self, choice, status, motes, supplies):
        before = self.game.seed.total_motes_fed
        pad = Counter(self.game.current_room().items)
        self.play(choice + " Mill Deed")
        self.reload()
        self.play("keep Mill Deed", "feed Mill Deed")
        self.assertEqual(self.game.state["artifacts_status"][DEED], status)
        self.assertEqual(self.game.seed.total_motes_fed, before + motes)
        self.assertEqual(Counter(self.game.current_room().items), pad + supplies)
        self.assertNotIn(DEED, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[DEED]["location"])
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_catch_the_cheat_and_keep(self):
        self.start()
        self.retrieve("catch his hand")
        self.settle("keep", "kept", 0, Counter(plant_fiber=2, metal_scraps=1))

    def test_old_world_pin_pond_and_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("bean_stakes", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["bean_stakes"], DEED)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve("pin the pond")
        self.settle("feed", "fed", 8, Counter())
