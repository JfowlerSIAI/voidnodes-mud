"""Taste Cape through typed commands and temporary save slots."""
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


class TasteCapeTrips(unittest.TestCase):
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

    def visit_tooth(self):
        self.play("east/east")
        self.assertIn("frozen water", self.play("south"))
        self.assertIn("gut cord", self.play("north"))
        self.assertEqual(self.game.current_room().id, "taste_cape_throat")
        self.assertIn("pink prints", self.play("west/west/south/west"))
        self.play("take frozen water/east/north/east/east")
        crossing = self.play("south")
        self.assertIn("nine feet of ivory", crossing)
        self.assertIn("for drill only", crossing)
        self.assertEqual(self.game.current_room().id, "taste_cape_loft")
        self.assertIn("frozen_water", self.game.explorer.inventory)
        self.play("north/drop frozen water")
        self.assertNotIn("frozen_water", self.game.explorer.inventory)
        self.assertNotIn("nine feet of ivory", self.play("south"))
        self.assertEqual(self.game.current_room().id, "taste_cape_loft")
        self.play("north/take frozen water/west/west")

    def retrieve(self):
        bring_into_view(self.game, "taste_cape")
        self.assertIn("taste cape", self.play("seek"))
        pier = self.play("seek taste cape")
        self.assertIn("same bowl", self.play("look sea"))
        self.assertIn("halfway to meet", self.play("look wave"))
        self.assertIn("taste the wind", self.play("look boat"))
        self.assertIn("short pier", pier)
        self.assertIn("rope called a painter", pier)
        paint = self.play("look painter")
        self.assertIn("between your toes", paint)
        self.assertIn("paint a little more", paint)
        self.assertIn("sand for the night", self.play("look foot"))
        self.play("north")
        self.assertIn("asking how much farther", self.play("look heels"))
        self.assertIn("stone roller", self.play("north"))
        self.assertIn("taste cape", self.play("map"))
        self.assertIn("a grain to his taste", self.play("quests"))
        self.visit_tooth()
        self.assertIn("one oat", self.play("look over rail"))
        self.assertIn("one tine", self.play("look at fork"))
        self.assertIn("folded note", self.play("look puddle"))
        self.assertIn("blue boat", self.play("look at map"))
        self.assertIn("both chairs are red", self.play("look in blue boat"))
        self.assertIn("sit down twice", self.play("look chairs"))
        self.assertIn("one oat", self.play("look under the rail"))
        self.assertIn("dry towel", self.play("taste salt"))
        self.assertIn("dry towel", self.play("add water"))
        self.assertIn("small dry towel", self.play("push salt through holes"))
        self.assertIn("dust on the roller", self.play("hint"))
        self.play("roll sugar")
        self.assertIn("stone roller", self.play("look"))
        self.assertIn("hundred high notes", self.play("grind salt"))
        self.assertIn("one oat", self.play("look over rail"))
        self.reload()
        self.assertIn("which foot", self.play("quests"))
        self.assertNotIn("stone roller", self.play("look"))
        self.assertIn("low hum", self.play("east"))
        self.assertIn("second lick", self.play("lift left foot"))
        self.assertIn("against your shin", self.play("look cook"))
        self.assertIn("right toes sing high", self.play("look feet"))
        self.assertIn("six hairs", self.play("lift right foot"))
        self.assertIn("blue wool scarf", self.play("east"))
        self.assertIn("two cooks share", self.play("look at both ends"))
        self.assertIn("polite little cough", self.play("suck wool"))
        self.assertIn("polite little cough", self.play("tighten scarf"))
        self.assertIn("gut cord", self.play("north"))
        self.assertIn("between his thumbs", self.play("look in his hands"))
        self.assertIn("rings once in reply", self.play("untie blue scarf"))
        self.assertIn("little boat", self.play("look"))
        self.assertIn("stern of a little boat", self.play("look boat"))
        self.assertIn("heel print", self.play("look in his hands"))
        self.assertIn("palm of each", self.play("look girl"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("hot seed of rye", self.play("north"))
        self.assertEqual(self.game.current_room().id, "taste_cape_stool")
        self.assertIn("taste cape", self.play("map"))
        self.play("south/north")
        self.assertIn("8 motes", self.play("look salt chime"))
        self.play("take salt chime")
        self.reload()
        self.assertIn("taste_cape_chime", self.game.explorer.inventory)
        self.play("south/west/west/south")
        self.assertIn("bakehouse window", self.play("look tongue"))
        self.assertIn("reading aloud", self.play("look heels"))
        self.assertIn("in the left heel", self.play("look heel"))
        self.assertIn("all the way round", self.play("look wheel"))
        self.play("south")
        self.assertIn("tune on with your heels", self.play("look chair"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.assertIn("frozen_water", self.game.explorer.inventory)

    def decide(self, choice, status, motes):
        before = self.game.seed.total_motes_fed
        self.play(choice + " salt chime")
        self.reload()
        self.play("keep salt chime/feed salt chime")
        self.assertEqual(self.game.seed.total_motes_fed, before + motes)
        self.assertEqual(self.game.state["artifacts_status"]["taste_cape_chime"], status)
        self.assertNotIn("taste_cape_chime", self.game.explorer.inventory)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve()
        self.decide("keep", "kept", 0)
        self.assertIn("salt chime", zones.use_bonus(self.game.state, "heal").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("taste_cape", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["taste_cape"], "taste_cape_chime")
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.decide("feed", "fed", 8)
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))
        self.assertIsNone(self.game.artifacts_db["taste_cape_chime"]["location"])
