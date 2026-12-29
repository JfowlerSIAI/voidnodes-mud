"""Walk Salt Pleat through the parser and temporary save slots."""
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


THIMBLE = "salt_pleat_hill_thimble"


class SaltPleatTrips(unittest.TestCase):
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
        bring_into_view(self.game, "salt_pleat")
        self.assertIn("salt pleat", self.play("seek"))
        self.assertNotIn("three inches for tea", self.play("quests"))
        coast = self.play("seek Salt Pleat")
        self.assertIn("where the seven used to be", self.play("look at the brass rule"))
        self.assertIn("little knock comes back", self.play("look bell"))
        self.assertIn("six and seven", coast)
        self.assertIn("catch a fingernail", coast)
        self.assertEqual(self.game.current_room().id, "salt_pleat_selvage")
        self.assertIn("drop of soup", self.play("look at the cord"))
        self.assertIn("wash in", self.play("pull the red cord"))
        self.reload()
        self.assertIn("ring for service", self.play("look"))
        bell = self.play("ring bell")
        self.assertIn("spare finger", bell)
        self.assertIn("either hand", bell)
        self.assertIn("drop of soup", self.play("look cord"))
        self.assertIn("kettle", self.play("east"))
        self.assertIn("feel a pulse", self.play("look finger"))
        self.assertIn("brass knob", self.play("look at brass rule"))
        self.assertIn("evening edition", self.play("look at brass knob"))
        self.assertIn("time for tea", self.play("read paper"))
        self.assertIn("stops for breath", self.play("look kettle"))

        self.assertIn("backward letters", self.play("south"))
        self.assertIn("down with a tick", self.play("look at kettle"))
        self.assertIn("knot that keeps you here", self.play("look map"))
        self.assertIn("thumb", self.play("east"))
        self.assertIn("one house", self.play("north"))
        self.assertIn("shadow of a bird", self.play("east/east"))
        self.assertEqual(self.game.current_room().id, "salt_pleat_hill")
        self.play("pin grass/west/west")
        self.assertIn("which thread", self.play("quests"))
        self.assertIn("soup", self.play("cut red"))
        self.assertIn("child grows", self.play("hint"))
        self.play("cut blue paper")
        self.assertIn("kettle", self.play("look"))
        self.assertIn("wet town", self.play("cut blue thread"))
        self.assertIn("one of the doors", self.play("look brass rule"))
        self.assertIn("which door", self.play("quests"))
        self.reload()

        street = self.play("east")
        self.assertIn("home for tea", street)
        self.assertIn("standing on it", street)
        self.assertIn("right way round", self.play("look at map"))
        self.assertIn("on view under the shop", self.play("look map"))
        self.assertIn("paper", self.play("look bell"))
        self.assertIn("crumbs", self.play("read paper"))
        self.assertIn("under the mat", self.play("look crumbs"))
        self.assertIn("toast", self.play("look under mat"))
        self.assertIn("moon", self.play("look toast"))
        self.assertIn("fish hangs", self.play("pin pear door"))
        self.assertIn("out of her hat", self.play("pin both doors"))
        self.assertIn("thousand bolts", self.play("pin bell door"))

        self.assertIn("mark the hinge", self.play("east"))
        self.assertIn("two yards short", self.play("look at tiles"))
        self.assertIn("worm", self.play("pin at shells"))
        self.assertIn("a worm", self.play("pin grass and tile"))
        self.assertIn("shadow of a bird", self.play("east"))
        self.assertIn("two and two", self.play("look creases"))
        self.assertIn("hill thimble", self.play("pin at grass"))
        self.assertEqual(self.game.current_room().id, "salt_pleat_hill")
        self.assertIn("one wet coat", self.play("look"))
        journal = self.play("quests")
        self.assertIn("three inches for tea", journal)
        self.assertIn("complete", journal)
        self.reload()
        self.assertIn("thousand doors", self.play("west/east"))
        self.assertIn("pink toe", self.play("east"))
        self.assertIn("you count hers", self.play("look pigeon"))
        self.assertEqual(self.game.current_room().id, "salt_pleat_spire")
        for command in ("map", "map Salt Pleat", "map all"):
            self.assertIn("salt pleat", self.play(command))
        self.play("take Hill Thimble")
        self.reload()
        self.assertIn(THIMBLE, self.game.explorer.inventory)
        self.play("west/west/west/west/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        description = self.play("look Hill Thimble")
        self.assertIn("+1 to one craft roll", description)
        self.assertIn("8 motes", description)

    def decide(self, choice, status, motes, effect):
        before = self.game.seed.total_motes_fed
        self.assertIn(effect, self.play(choice + " Hill Thimble"))
        self.reload()
        self.play("keep Hill Thimble/feed Hill Thimble")
        self.assertEqual(self.game.seed.total_motes_fed, before + motes)
        self.assertEqual(self.game.state["artifacts_status"][THIMBLE], status)
        self.assertNotIn(THIMBLE, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[THIMBLE]["location"])
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve()
        self.decide("keep", "kept", 0, "little pocket")
        self.assertIn("hill thimble", zones.use_bonus(self.game.state, "craft").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("salt_pleat", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["salt_pleat"], THIMBLE)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.decide("feed", "fed", 8, "eight lights")
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))
