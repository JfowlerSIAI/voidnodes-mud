"""Walk Root Fair from the last dipper to the prize booth and home."""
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


HOOK = "root_fair_sash_hook"
QUEST = "zone:root_fair"


class RootFairTrips(unittest.TestCase):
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

    def walk_to_well(self):
        bring_into_view(self.game, "root_fair")
        self.assertIn("root fair", self.play("seek"))
        self.assertNotIn("enough for two", self.play("quests"))
        self.play("seek root fair")
        self.assertEqual(self.game.current_room().id, "root_fair_stile")
        self.assertIn("sole to sole", self.play("look in hollows"))
        self.assertIn("sole to sole", self.play("look through toe"))
        self.assertIn("root fair", self.play("map"))
        self.assertIn("red bow", self.play("west/south"))
        self.assertIn("deep letters", self.play("read rules"))
        self.assertIn("gets a turn", self.play("look why"))
        self.assertEqual(self.game.current_room().id, "root_fair_ring")
        self.assertIn("four eyes", self.play("east/east"))
        self.assertIn("six times", self.play("look hands"))
        self.assertIn("smaller one", self.play("look in well"))
        self.assertIn("thumb", self.play("look button"))
        self.assertIn("boot", self.play("split water"))
        self.assertIn("growers duck", self.play("water top"))
        self.assertIn("into a boot", self.play("pour head"))
        self.assertIn("two jobs", self.play("hint"))
        self.play("pour water into beet pot")
        self.assertIn("four eyes", self.play("look"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("empty dipper", self.play("pour water into beet pipe"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.reload()
        self.assertIn("low bough", self.play("quests"))
        self.assertNotIn("four eyes", self.play("look"))

    def climb_to_ring(self, launch):
        self.assertIn("bottom of a bird", self.play("north"))
        self.assertIn("three white shells", self.play("west"))
        self.assertIn("blue shirt", self.play("north"))
        self.assertEqual(self.game.current_room().id, "root_fair_line")
        self.assertIn("head of a pin", self.play("look hat"))
        self.assertIn("cherry pit", self.play("south"))
        self.assertIn("apple holds", self.play("west"))
        self.assertIn("wet little head", self.play("look in nest"))
        self.assertIn("seat of your pants", self.play("climb tree"))
        self.assertIn("three people", self.play("squeeze apple"))
        self.assertIn("a wasp", self.play("look apple"))
        self.assertIn("washboard", self.play("look root/look ribs"))
        self.assertIn("bent flat", self.play("look at grass"))
        self.assertIn("both arms", self.play("look blade"))
        self.assertIn("blue thread", self.play("look crumb"))
        self.assertIn("folded note", self.play("look blue thread"))
        self.assertIn("other end tied", self.play("read folded note"))
        water = self.play("wring the sock into the dipper")
        self.assertIn("smooths your hair", water)
        self.assertIn("brushes off your knees", water)
        self.assertIn("half the line", self.play("look note"))
        self.assertIn("water to spare", self.play("quests"))
        self.assertIn("dry saucer", self.play("south"))
        self.assertIn("blue line", self.play("look at paper boat"))
        self.assertIn("blade of grass", self.play("blow on sail"))
        self.assertIn("red bow", self.play("south"))
        award = self.play(launch)
        self.assertIn("grass clean under", award)
        self.assertIn("sash hook", award)
        self.assertIn("earth it has brought", self.play("look crack"))
        self.assertIn("he waits a little", self.play("look judge"))
        self.assertIn("takes off his hat", self.play("look hat"))
        self.assertEqual(self.game.current_room().id, "root_fair_ring")
        self.assertIn("high and dry", self.play("look"))
        self.assertIn("complete", self.play("quests"))

    def bring_home(self, launch):
        self.walk_to_well()
        self.climb_to_ring(launch)
        self.assertIn("tail of silk", self.play("south"))
        self.assertEqual(self.game.current_room().id, "root_fair_booth")
        self.play("north/south")
        for cmd in ("map", "map root fair", "map all"):
            self.assertIn("root fair", self.play(cmd))
        hook = self.play("look Sash Hook")
        self.assertIn("upgrade", hook)
        self.assertIn("7 motes", hook)
        self.play("take Sash Hook")
        self.reload()
        self.assertIn(HOOK, self.game.explorer.inventory)
        self.play("north/east/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Sash Hook")
        self.reload()
        self.play("keep Sash Hook/feed Sash Hook")
        self.assertEqual(self.game.state["artifacts_status"][HOOK], status)
        self.assertNotIn(HOOK, self.game.explorer.inventory)
        self.assertEqual(self.game.seed.total_motes_fed, before + reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep(self):
        self.start()
        self.bring_home("float boat in dipper")
        self.decide("keep", "kept", 0)
        self.assertIn("sash hook", zones.use_bonus(self.game.state, "upgrade").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
        self.assertEqual(self.game.state["zones"]["root_fair"]["graft"]["cost"], 40)
        before = self.game.seed.motes
        self.assertIn("75 motes", self.play("switch steward/graft Root Fair"))
        self.assertEqual(self.game.seed.motes, before)

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("root_fair", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["root_fair"], HOOK)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.bring_home("pour water on sail")
        self.decide("feed", "fed", 7)
        self.assertIsNone(self.game.artifacts_db[HOOK]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
