"""Play High Sound through the parser with temporary save slots."""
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


class HighSoundTrips(unittest.TestCase):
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

    def sound(self):
        bring_into_view(self.game, "high_sound")
        self.assertIn("high sound", self.play("seek"))
        self.assertNotIn("soundings", self.play("quests"))
        self.assertIn("chained up", self.play("seek High Sound"))
        self.assertIn("heads up", self.play("look penny"))
        self.assertIn("washing the underside", self.play("look under steps"))
        self.assertIn("a bristle", self.play("look my heel"))
        self.assertIn("one finger", self.play("look salt line"))
        self.assertIn("high sound", self.play("map"))
        self.assertIn("tok tok", self.play("north"))
        self.assertIn("two left feet", self.play("look wet prints"))
        self.assertIn("gone to sea", self.play("look under seat"))
        self.assertIn("rope", self.play("east"))
        self.assertEqual(self.game.current_room().id, "high_sound_boat")
        self.assertIn("green sea", self.play("south/west"))
        self.assertEqual(self.game.current_room().resources["fish_water"], "wild")
        self.assertTrue(self.play("fish stock").strip())
        self.play("take rope/east/north")
        self.assertIn("rope", self.game.explorer.inventory)
        self.assertIn("hole to mend", self.play("tok"))
        self.assertIn("own little tune", self.play("hint"))
        self.play("tok tok tok tok")
        self.assertIn("both ends", self.play("look"))
        reply = self.play("tok tok")
        self.assertIn("brass weight", reply)
        self.assertIn("step east with a rope", reply)
        self.assertIn("chimneys", self.play("quests"))
        self.assertIn("class of coats", self.play("east"))
        self.assertIn("rope", self.game.explorer.inventory)
        self.assertIn("one tap for each foot", self.play("look"))
        self.play("west/drop rope")
        self.assertNotIn("rope", self.game.explorer.inventory)
        self.assertNotIn("class of coats", self.play("east"))
        self.assertEqual(self.game.current_room().id, "high_sound_school")
        self.assertIn("hole for the ink", self.play("look in desk"))
        self.assertIn("good set of teeth", self.play("look under the desk lids"))
        self.assertIn("hole for the ink", self.play("look inside desks"))
        self.assertIn("sticky fat", self.play("north"))
        self.assertIn("blue wool", self.play("look line"))
        self.assertIn("shade their eyes", self.play("look up"))
        self.assertIn("folded note", self.play("look blue wool"))
        self.assertIn("yard of sunday", self.play("read folded note"))
        self.assertIn("sole", self.play("look shoe"))
        self.assertIn("little shoe", self.play("look sole"))
        self.assertIn("blue cuffs", self.play("east"))
        self.assertIn("chimneys", self.play("west"))
        self.assertIn("asleep astride", self.play("cast cane"))
        self.assertIn("three little fingers", self.play("sound"))
        self.reload()
        self.assertIn("feet of water", self.play("quests"))
        self.assertIn("black hull", self.play("north/west"))
        self.assertEqual(self.game.current_room().id, "high_sound_pane")
        self.assertIn("three brass studs", self.play("look fine sand"))
        self.assertIn("cod", self.play("tap twice"))
        self.assertIn("its other eye", self.play("look cod"))
        self.assertIn("feet of water", self.play("quests"))
        self.assertIn("bare pine", self.play("tok tok tok"))
        self.assertIn("one long stroke", self.play("look"))
        self.assertIn("black hull", self.play("west"))
        self.assertIn("matching groove", self.play("look scratch"))
        self.assertIn("depth bob", self.play("hold still"))
        self.assertIn("to each other listen", self.play("look cane"))
        self.assertIn("listen to each other", self.play("look skrrrr"))
        self.assertIn("wet prints", self.play("look"))
        self.assertIn("soundings", self.play("quests"))
        self.assertIn("complete", self.play("quests"))
        self.assertIn("heel marks", self.play("west"))
        self.assertEqual(self.game.current_room().id, "high_sound_sill")
        self.assertIn("two wet handprints", self.play("look door"))
        self.assertIn("spare for his nose", self.play("look handprints"))
        self.assertIn("high sound", self.play("map High Sound"))
        self.play("east/west")
        self.assertIn("7 motes", self.play("look Depth Bob"))
        self.play("take Depth Bob")
        self.reload()
        self.assertIn("high_sound_bob", self.game.explorer.inventory)
        self.play("east/south/south/west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Depth Bob")
        self.reload()
        self.play("keep Depth Bob/feed Depth Bob")
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["artifacts_status"]["high_sound_bob"], status)
        self.assertNotIn("high_sound_bob", self.game.explorer.inventory)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep(self):
        self.start()
        self.sound()
        self.decide("keep", "kept", 0)
        self.assertIn("broken shell", zones.use_bonus(self.game.state, "fish").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("high_sound", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["high_sound"], "high_sound_bob")
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.sound()
        self.decide("feed", "fed", 7)
        self.assertIsNone(self.game.artifacts_db["high_sound_bob"]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))
