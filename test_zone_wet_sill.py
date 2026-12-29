"""Wet Sill through the parser, with temporary save slots only."""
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


MILL = "wet_sill_pocket_mill"


class WetSillTrips(unittest.TestCase):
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

    def retrieve(self):
        bring_into_view(self.game, "wet_sill")
        self.assertIn("wet sill", self.play("seek"))
        self.assertIn("one day a year", self.play("seek Wet Sill"))
        self.assertIn("which way in?", self.play("ask sister about question"))
        self.assertIn("wet green leaf", self.play("open window"))
        self.assertIn("one horn", self.play("look leaf"))
        self.assertIn("wrong way", self.play("sit by the fire"))
        self.assertIn("very broad people", self.play("look at the kettle"))
        self.assertIn("other one", self.play("look horn"))
        self.assertIn("white feather", self.play("look hat"))
        self.assertIn("laughs it grows", self.play("look under table"))
        self.assertIn("flour", self.play("look feather"))
        self.assertIn("bend in the road", self.play("quests"))
        self.assertIn("top rail", self.play("turn his chair around"))
        self.assertIn("the dry seat", self.play("north"))
        self.assertIn("six legs", self.play("look fingers"))
        self.assertIn("bowl up", self.play("west"))
        self.assertIn("rain in blue ink", self.play("look at the glove"))
        self.assertIn("shape of a hand", self.play("look in pocket"))
        self.assertIn("darned with blue", self.play("look in coat"))
        self.assertIn("the dry seat", self.play("east"))
        self.assertIn("bowls down", self.play("east"))
        self.assertIn("mouse", self.play("hint"))
        self.assertIn("grain of flour", self.play("turn wheel"))
        self.assertIn("half turn", self.play("look hoop"))
        self.assertIn("bowls swing up", self.play("turn spoons bowl up"))
        self.assertNotIn("bowls down", self.play("look"))
        self.assertIn("two banks", self.play("east"))
        self.assertIn("iron hooks", self.play("north"))
        self.assertEqual(self.game.current_room().id, "wet_sill_mill")
        self.assertIn("hinge marks", self.play("south"))
        self.assertIn("two banks", self.play("north"))
        self.assertIn("which way in?", self.play("look question"))
        self.assertIn("knocking", self.play("near bank"))
        self.assertIn("both spent", self.play("fit doors"))
        self.reload()
        self.assertIn("two spent matches", self.play("quests"))
        self.assertIn("folded note", self.play("look in matchbox"))
        self.assertIn("come round for you", self.play("read folded note"))
        self.assertIn("stay here then", self.play("look crumb"))
        self.assertIn("butter", self.play("send match"))
        self.play("put matches in pockets")
        self.assertIn("iron hooks", self.play("north"))
        self.assertIn("brass mouths", self.play("look latches"))
        solved = self.play("put matches in latches")
        self.assertIn("hers over his", solved)
        self.assertIn("pocket mill", solved)
        self.assertEqual(self.game.current_room().id, "wet_sill_mill")
        self.assertIn("two doors stand open", self.play("look"))
        self.assertIn("two leaves of paper", self.play("read note"))
        self.assertIn("stay here then", self.play("look crumb"))
        self.assertIn("complete", self.play("quests"))
        self.assertIn("second chair", self.play("north"))
        self.assertEqual(self.game.current_room().id, "wet_sill_floor")
        for command in ("map", "map Wet Sill", "map all"):
            self.assertIn("wet sill", self.play(command))
        self.assertNotIn("second chair", self.play("south/north"))
        self.assertIn("to visit next door", self.play("look dust"))
        description = self.play("look Pocket Mill")
        self.assertIn("basic tools", description)
        self.assertIn("8 motes", description)
        self.play("take Pocket Mill")
        self.reload()
        self.assertIn(MILL, self.game.explorer.inventory)
        self.play("south/west/west")
        self.assertIn("six legs", self.play("look at glass"))
        self.assertIn("shut one eye", self.play("look at mill"))
        self.play("south")
        self.assertIn("keeping his stocking up", self.play("look sister"))
        self.assertIn("thin enough", self.play("look kettle"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, rewards, motes):
        before = Counter(self.game.current_room().items)
        fed = self.game.seed.total_motes_fed
        self.play(choice + " Pocket Mill")
        self.reload()
        for command in (None, "keep Pocket Mill", "feed Pocket Mill"):
            if command:
                self.play(command)
            self.assertEqual(self.game.state["artifacts_status"][MILL], status)
            self.assertNotIn(MILL, self.game.explorer.inventory)
            self.assertEqual(Counter(self.game.current_room().items), before + rewards)
            self.assertEqual(self.game.seed.total_motes_fed, fed + motes)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve()
        self.decide("keep", "kept", Counter(metal_scraps=2, wire=1), 0)

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("wet_sill", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["wet_sill"], MILL)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.decide("feed", "fed", Counter(), 8)
        self.assertIsNone(self.game.artifacts_db[MILL]["location"])
