"""Walk Bat Rent through the parser and save both endings in temporary slots."""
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


class BatRentTrips(unittest.TestCase):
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

    def visit_shop(self):
        bring_into_view(self.game, "bat_rent")
        self.assertIn("bat rent", self.play("seek"))
        self.assertIn("small heel", self.play("seek Bat Rent"))
        self.assertIn("off the brass", self.play("read plate"))
        self.assertIn("five small toes", self.play("look in the heel hole"))
        self.play("north")
        self.assertNotIn("wire", self.game.explorer.inventory)
        self.assertIn("bare stem", self.play("west"))
        self.assertEqual(self.game.current_room().id, "bat_rent_court")
        self.play("south/west/south")
        self.assertEqual(self.game.current_room().id, "bat_rent_porch")
        self.assertIn("wire", self.game.current_room().items)
        self.play("take wire/north/east/north")
        opened = self.play("west")
        self.assertIn("clay knob", opened)
        self.assertIn("pot of air", opened)
        self.assertIn("wire", self.game.explorer.inventory)
        self.play("east/drop wire")
        self.reload()
        self.assertNotIn("wire", self.game.explorer.inventory)
        again = self.play("west")
        self.assertNotIn("clay knob", again)
        self.assertIn("chalk", again)
        self.assertEqual(self.game.current_room().id, "bat_rent_bake")
        self.play("east")

    def hear_case(self):
        self.assertIn("bat rent", self.play("map"))
        self.assertIn("weigh the dark", self.play("quests"))
        self.assertIn("pot shop", self.play("look at coat hook"))
        self.assertIn("how much for the dark", self.play("listen at hook"))
        self.assertIn("hook hums", self.play("weigh ink"))
        self.assertIn("how much for the dark", self.play("pay rent"))
        self.assertIn("five little toes", self.play("look at bill"))
        self.assertIn("folded note", self.play("look at beam"))
        self.assertIn("wake up", self.play("read folded note"))
        self.assertIn("second print", self.play("look at back of note"))
        self.assertIn("five toes", self.play("look at second print"))
        self.assertIn("share a catch", self.play("hint"))
        self.assertIn("bow tie", self.play("weigh the dark"))
        self.reload()
        self.assertIn("fresh dropping", self.play("quests"))
        self.assertIn("rubber stamp", self.play("look"))
        self.assertIn("knee", self.play("look at crumb"))
        self.assertIn("tip of your nose", self.play("look in ink"))
        self.assertIn("six little spots", self.play("look lamp"))
        self.assertIn("front teeth", self.play("look under stamp"))
        self.assertIn("gnashes her teeth", self.play("bite crumb"))
        self.assertIn("ink circle", self.play("stamp the bill"))
        self.assertIn("fresh dropping", self.play("quests"))
        self.assertIn("little pink tongue", self.play("stamp the crumb"))
        self.assertIn("stops at each one to count", self.play("look stamp"))
        self.assertIn("a lid on a pot", self.play("look hook"))
        self.play("east")
        self.assertIn("no pay", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bat_rent_books")
        self.assertIn("white thumb", self.play("look in drawer"))
        self.assertIn("thirty-two thousand", self.play("read slip"))
        self.assertIn("her own pen", self.play("look at green strokes"))
        self.assertIn("hopeful moment", self.play("thumb on scales"))
        self.assertIn("hopeful moment", self.play("pay three ounces"))
        self.assertIn("one ounce of dirt", self.play("put empty pot on right pan"))
        self.assertIn("loose thread", self.play("look at thumb"))
        self.assertIn("stocking", self.play("look at thread"))
        self.assertIn("last half step", self.play("look at stocking"))
        self.assertIn("thumb goes white", self.play("clerk owes town"))
        self.assertIn("no pay", self.play("north"))
        self.assertIn("one inch", self.play("turn the bill over"))
        self.assertIn("two slips on one pin", self.play("look"))
        self.assertIn("complete", self.play("quests"))

    def retrieve(self):
        self.visit_shop()
        self.hear_case()
        self.reload()
        self.assertIn("grief", self.play("look"))
        self.assertIn("turn freely", self.play("look pin"))
        self.assertIn("drop of rain", self.play("look scales"))
        self.assertIn("rent pan lies loose", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bat_rent_pay")
        self.assertNotIn("bat_rent_pan", self.game.explorer.inventory)
        self.assertIn("7 motes", self.play("look Rent Pan"))
        self.play("take Rent Pan")
        self.reload()
        self.assertIn("bat_rent_pan", self.game.explorer.inventory)
        self.play("south/west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def settle(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Rent Pan")
        self.reload()
        self.play("keep Rent Pan/feed Rent Pan")
        self.assertNotIn("bat_rent_pan", self.game.explorer.inventory)
        self.assertEqual(self.game.state["artifacts_status"]["bat_rent_pan"], status)
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep(self):
        self.start()
        self.retrieve()
        self.settle("keep", "kept", 0)
        self.assertIn("rent pan", zones.use_bonus(self.game.state, "upgrade").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("bat_rent", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["bat_rent"], "bat_rent_pan")
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.settle("feed", "fed", 7)
        self.assertIsNone(self.game.artifacts_db["bat_rent_pan"]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
