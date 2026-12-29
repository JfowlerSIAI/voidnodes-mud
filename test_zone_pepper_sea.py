"""Walk the Pepper Sea through the parser and temporary save slots."""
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


GLASS = "pepper_sea_glass"


class PepperSeaTrips(unittest.TestCase):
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
        bring_into_view(self.game, "pepper_sea")
        self.assertIn("pepper sea", self.play("seek"))
        self.assertIn("breadboard", self.play("seek pepper sea"))
        self.assertIn("sun comes up", self.play("look crumbs"))
        self.assertIn("crust side go by", self.play("look"))
        self.assertIn("green wheel", self.play("north"))
        self.assertIn("a screw of pepper", self.play("quests"))
        self.assertIn("baked into", self.play("look at brush"))
        self.assertIn("sweeps the rim", self.play("look at hen"))
        self.assertIn("waving hair", self.play("look through glass"))
        self.assertIn("folded note", self.play("look at board"))
        self.assertIn("legs full", self.play("read back of note"))
        self.assertIn("your nose", self.play("lick finger"))
        self.assertIn("stroke", self.play("hint"))
        self.play("dip brush in water")
        self.assertIn("dry rim", self.play("look"))
        self.assertIn("green mouths", self.play("dip brush in oil"))
        self.assertIn("feet up", self.play("look hen"))
        self.assertNotIn("dry rim", self.play("look"))
        self.reload()
        self.assertIn("tide mark", self.play("quests"))
        self.assertIn("oily thumb", self.play("south/west"))
        self.assertIn("clouds", self.play("look through glass"))
        self.assertIn("shoes", self.play("look at post"))
        self.assertIn("dotted line", self.play("look in shoes"))
        self.assertIn("first time", self.play("look under fold"))
        self.assertIn("striped oval", self.play("look at thumb"))
        self.assertIn("pollen bags", self.play("draw wasp"))
        self.assertIn("adds stripes", self.play("wasp day"))
        self.assertIn("adds stripes", self.play("pepper day"))
        self.assertIn("under the wing", self.play("day of the bee"))
        self.assertIn("eight feet", self.play("south"))
        self.assertIn("husk port", self.play("west"))
        self.assertIn("one breath", self.play("west"))
        self.assertEqual(self.game.current_room().id, "pepper_sea_port")
        self.assertIn("dry wick", self.play("north"))
        self.assertIn("way it went out", self.play("look at crack"))
        self.assertIn("gold flame", self.play("look bead"))
        self.assertIn("knot in it", self.play("look wick"))
        self.assertIn("long pier", self.play("east"))
        self.assertNotIn("bare line", self.play("look"))
        self.assertIn("last bit of stone", self.play("look pear"))
        self.assertIn("boy's thumb", self.play("look kite"))
        self.assertIn("change places", self.play("look bee"))
        self.assertIn("open to the sky", self.play("west/south"))
        self.assertIn("hat", self.play("look at pilot"))
        self.assertIn("writing", self.play("look at hat"))
        self.assertIn("leave at sea", self.play("look inside hat"))
        self.assertIn("silver ball", self.play("bore hole in husk"))
        self.play("turn boat sideways")
        self.assertIn("one breath", self.play("west"))
        self.assertIn("glass speck", self.play("turn the husk upside down over my head"))
        self.assertIn("wet map", self.play("look"))
        self.assertIn("white fence", self.play("look map"))
        journal = self.play("quests")
        self.assertIn("a screw of pepper", journal)
        self.assertIn("complete", journal)
        self.assertIn("taste", self.play("west"))
        self.assertEqual(self.game.current_room().id, "pepper_sea_heart")
        self.assertIn("pond water", self.play("look"))
        self.assertIn("pepper sea", self.play("map"))
        self.assertIn("wet map", self.play("east"))
        self.assertIn("pale hook", self.play("west"))
        self.assertIn("still folded", self.play("look hook"))
        self.assertIn("white root", self.play("look string"))
        description = self.play("look glass speck")
        self.assertIn("+1", description)
        self.assertIn("6 motes", description)
        self.play("take glass speck")
        self.reload()
        self.assertIn(GLASS, self.game.explorer.inventory)
        self.play("east/north/east/east")
        self.assertIn("too many legs", self.play("look under crumb"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " glass speck")
        self.assertEqual(self.game.state["artifacts_status"][GLASS], status)
        self.reload()
        self.play("keep glass speck/feed glass speck")
        self.assertNotIn(GLASS, self.game.explorer.inventory)
        self.assertEqual(self.game.state["artifacts_status"][GLASS], status)
        self.assertEqual(self.game.seed.total_motes_fed, before + reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_keep(self):
        self.start()
        self.retrieve()
        self.decide("keep", "kept", 0)
        bonus = zones.use_bonus(self.game.state, "heal")
        self.assertIn("splinter", bonus.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))

    def test_feed_in_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("pepper_sea", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["pepper_sea"], GLASS)
        for zone, original in old.items():
            self.assertEqual(choices[zone], original)
        self.retrieve()
        self.decide("feed", "fed", 6)
        self.assertIsNone(self.game.artifacts_db[GLASS]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))
