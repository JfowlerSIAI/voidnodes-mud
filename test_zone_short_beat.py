"""Walk Short Beat through the parser using temporary save slots."""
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


KEY = "short_beat_splinter_key"
QUEST = "zone:short_beat"


class ShortBeatTrips(unittest.TestCase):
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

    def walk(self, last_answer, rest):
        bring_into_view(self.game, "short_beat")
        self.assertIn("short beat", self.play("seek"))
        self.assertIn("brass bell", self.play("seek Short Beat"))
        self.assertIn("counts fast", self.play("look bell"))
        self.assertIn("up to his ears", self.play("look in boots"))
        self.assertIn("keeping his place", self.play("look book"))
        self.assertIn("one hand lower", self.play("north"))
        self.assertIn("short beat", self.play("map"))
        self.assertIn("first nick", self.play("quests"))
        self.assertIn("arm coming", self.play("look coat"))
        self.assertIn("milk tooth", self.play("look at the brass bell"))
        self.assertIn("coming in beside", self.play("look milk tooth"))
        self.assertIn("grease spot", self.play("read folded note"))
        self.assertIn("bent backs", self.play("nick at ground"))
        self.assertIn("plenty of time", self.play("nick post below belt"))
        self.assertIn("bit of brass", self.play("hint"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("blows on it", self.play("nick at the brass belt"))
        self.assertIn("three slots", self.play("north"))
        self.assertIn("wire", self.play("west"))
        self.assertEqual(self.game.current_room().id, "short_beat_barber")
        self.assertIn("sparrow", self.play("south/west"))
        self.assertIn("room to spare", self.play("look bird"))
        self.play("take wire/east/north")
        yard = self.play("west")
        self.assertIn("great yawn", yard)
        self.assertIn("four small boys", yard)
        self.assertIn("wire", self.game.explorer.inventory)
        self.play("east")
        self.reload()
        self.assertIn("three slots", self.play("quests"))
        self.assertNotIn("great yawn", self.play("west"))
        self.assertEqual(self.game.current_room().id, "short_beat_yard")
        self.assertIn("soup for breakfast", self.play("east/look box"))
        self.assertIn("between shops", self.play("nick belt"))
        self.assertIn("as tall as you", self.play("nick the middle slot with the key"))
        self.assertIn("soup for breakfast", self.play("look box"))
        self.assertIn("groove", self.play("east/look heel"))
        self.assertIn("last cut", self.play(rest))
        self.assertIn("which thumb", self.play("south"))
        self.assertIn("bar lies across", self.play("east"))
        self.assertEqual(self.game.current_room().id, "short_beat_keys")
        self.assertIn("for supper too", self.play("look box"))
        self.assertIn("wet with sap", self.play("look third thumb"))
        self.assertIn("another hour", self.play("second thumb"))
        self.play("touch third toe")
        self.assertIn("which thumb", self.play("quests"))
        self.assertIn("bar lies across", self.play("east"))
        self.assertIn("blue sleeve", self.play("look under the table"))
        self.assertIn("next coat", self.play("look at cuff"))
        self.assertIn("two hands fall away", self.play(last_answer))
        self.assertIn("spoons going up", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("east stair is clear", self.play("look"))
        self.assertIn("and for supper too", self.play("look box"))
        self.assertIn("blue sleeve", self.play("look under table"))
        supper = self.play("east")
        self.assertIn("stars in the soup", self.play("look old man"))
        self.assertIn("all seven again", self.play("look through missing brick"))
        self.assertIn("curled up", self.play("look book"))
        self.assertIn("the sun", self.play("look under corner"))
        self.assertIn("very old hand", self.play("look under the flap"))
        self.assertIn("blows on the boy's soup", supper)
        self.assertIn("splinter key", supper)
        self.assertEqual(self.game.current_room().id, "short_beat_supper")
        self.assertNotIn(KEY, self.game.explorer.inventory)
        self.play("west/west/east/east")
        description = self.play("look Splinter Key")
        self.assertIn("upgrade", description)
        self.assertIn("7 motes", description)
        self.play("take Splinter Key")
        self.reload()
        self.assertIn(KEY, self.game.explorer.inventory)
        self.play("west/west")
        self.assertIn("road of crumbs", self.play("look map"))
        self.assertIn("short beat", self.play("map"))
        self.play("south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Splinter Key")
        self.reload()
        self.assertEqual(self.game.state["artifacts_status"][KEY], status)
        self.play("keep Splinter Key/feed Splinter Key")
        self.assertEqual(self.game.state["artifacts_status"][KEY], status)
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(KEY, self.game.explorer.inventory)

    def test_fresh_world_keep(self):
        self.start()
        self.walk("my thumb", "put boot under key")
        self.decide("keep", "kept", 0)
        bonus = zones.use_bonus(self.game.state, "upgrade")
        self.assertIn("splinter key", bonus.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("short_beat", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["short_beat"], KEY)
        for zone, original in old.items():
            self.assertEqual(choices[zone], original)
        self.walk("hand key to man with chip", "nick with heel")
        self.decide("feed", "fed", 7)
        self.assertIsNone(self.game.artifacts_db[KEY]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
