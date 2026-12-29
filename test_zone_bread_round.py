"""Bread Round through the parser, with a new world and an older save."""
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


SOLE = "bread_round_belt_sole"


class BreadRoundTrips(unittest.TestCase):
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

    def retrieve(self):
        bring_into_view(self.game, "bread_round")
        self.assertIn("bread round", self.play("seek"))
        self.assertIn("pie safe", self.play("seek Bread Round"))
        self.assertIn("her braid", self.play("look soles"))
        self.assertIn("red bow", self.play("look braid"))
        self.assertIn("moves his tail", self.play("look his head"))
        self.assertIn("drop of spit", self.play("turn head"))
        self.assertEqual(self.game.current_room().id, "bread_round_shop")
        self.assertIn("one loaf short", self.play("quests"))
        self.assertIn("seven coins", self.play("look in glass"))
        self.assertIn("brown earth", self.play("look coins"))
        self.assertIn("paw", self.play("watch dog"))
        self.assertIn("paw", self.play("hide under counter"))
        self.assertIn("wrong side of the pies", self.play("hint"))
        self.play("watch dog in bread")
        self.assertIn("meeting his eye", self.play("look"))
        self.assertIn("off work", self.play("watch dog in glass"))
        self.assertIn("freckles", self.play("look in pie safe"))
        self.assertIn("wet and round", self.play("look in safe"))
        self.assertIn("same hand", self.play("east"))
        self.assertIn("where his tail goes", self.play("look in cup"))
        self.assertIn("both cuffs", self.play("north"))
        self.assertIn("crumb", self.play("west"))
        self.assertIn("toes are spread", self.play("look steps"))
        self.assertIn("two at a time", self.play("look prints"))
        self.assertIn("black ear", self.play("north"))
        self.assertIn("drawn tight", self.play("west"))
        self.assertEqual(self.game.current_room().id, "bread_round_wash")
        self.assertIn("on my word", self.play("read folded note"))
        self.assertIn("blue dish", self.play("look crumb"))
        self.assertIn("feelers", self.play("look milk"))
        self.assertIn("smaller blue dish", self.play("look snail"))
        self.assertIn("paid me for a shirt", self.play("loop string over hook"))
        self.assertIn("very good shirt", self.play("send without dog"))
        self.reload()
        self.assertIn("pay window", self.play("quests"))
        self.assertIn("width of the string", self.play("look ear"))
        self.assertIn("seven coins", self.play("tie it to his ear"))
        self.assertIn("stay awhile", self.play("look cobbler"))
        self.assertIn("much older", self.play("look stool"))
        self.assertIn("foot pokes out", self.play("south/south"))
        self.assertIn("shape of it", self.play("ask boy about work"))
        self.assertIn("smaller heel", self.play("look paper"))
        self.assertIn("walk home on", self.play("trace my foot"))
        self.assertIn("more growing", self.play("look my foot"))
        self.assertIn("first day", self.play("look back"))
        self.assertIn("five toes for luck", self.play("trace around shoe"))
        self.assertIn("one good cut", self.play("north/north"))
        self.assertIn("thick strip", self.play("east"))
        self.assertIn("down backward", self.play("look belt"))
        self.assertIn("trade places", self.play("look ant"))
        self.assertIn("paper shoe", self.play("west"))
        self.assertIn("head and all", self.play("cut three soles"))
        self.assertIn("first hard rain", self.play("cut middle"))
        self.assertIn("drawn tight", self.play("west"))
        self.assertIn("strip of cork", self.play("cut along edge"))
        self.assertIn("two good stamps", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("two good stamps", self.play("look"))
        self.assertIn("first house on the round", self.play("look at the brass plate"))
        self.assertIn("three much older", self.play("look under the stool"))
        self.assertIn("over the edge", self.play("look cut"))
        bench = self.play("west")
        self.assertIn("nail for an oar", self.play("look water"))
        self.assertIn("black tongue", bench)
        self.assertIn("eleven toes", bench)
        self.assertIn("take home", bench)
        self.assertNotIn(SOLE, self.game.explorer.inventory)
        for cmd in ("map", "map Bread Round", "map all"):
            self.assertIn("bread round", self.play(cmd))
        self.assertNotIn("black tongue", self.play("east/west"))
        self.assertIn("8 motes", self.play("look Belt Sole"))
        self.play("take Belt Sole")
        self.reload()
        self.assertIn(SOLE, self.game.explorer.inventory)
        self.play("east/south/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def finish(self, choice):
        before = self.game.seed.total_motes_fed
        supplies = Counter(self.game.current_room().items)
        keeping = choice == "keep"
        if keeping:
            supplies.update(["hide", "torn_fabric", "bandages"])
        self.play(choice + " Belt Sole")
        self.reload()
        self.play("keep Belt Sole/feed Belt Sole")
        self.assertEqual(Counter(self.game.current_room().items), supplies)
        self.assertEqual(self.game.seed.total_motes_fed - before, 0 if keeping else 8)
        self.assertEqual(self.game.state["artifacts_status"][SOLE], "kept" if keeping else "fed")
        self.assertNotIn(SOLE, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[SOLE]["location"])
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_keep_in_fresh_world(self):
        self.start()
        self.reload()
        self.retrieve()
        self.finish("keep")

    def test_feed_in_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("bread_round", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["bread_round"], SOLE)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.finish("feed")
