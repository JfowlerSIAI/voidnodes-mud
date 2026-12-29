"""Bowl Wood through typed commands and temporary save slots."""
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


SEAM = "bowl_wood_salt_seam"
QUEST = "zone:bowl_wood"


class BowlWoodTrips(unittest.TestCase):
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
        self.assertEqual(self.game.state["zone_artifacts"]["bowl_wood"], SEAM)
        graft = self.game.state["zones"]["bowl_wood"]["graft"]
        self.assertEqual(graft, {"cost": 40, "habitat": "tidal mangroves"})
        bring_into_view(self.game, "bowl_wood")
        self.assertIn("bowl wood", self.play("seek"))
        self.assertNotIn("a peach a jug", self.play("quests"))
        self.play("seek bowl wood")
        self.assertIn("it knocked", self.play("look knot hole"))
        self.assertIn("elbow", self.play("look at the boats"))
        self.assertIn("stopped eating", self.play("listen"))
        self.assertIn("one small one", self.play("look ladder"))
        self.assertIn("muddy handprints", self.play("look chair"))
        landed = self.play("put both feet on the rung")
        self.assertIn("it knocked", landed)
        self.assertIn("i can hear you listening", landed)
        self.assertIn("warm hollows", self.play("look rung"))
        self.assertIn("ears", self.play("look neighbor"))
        self.assertIn("muddy handprints", self.play("look chair"))
        self.assertEqual(self.game.current_room().id, "bowl_wood_cut")
        self.assertEqual(self.game.current_room().resources["fish_water"], "wild")
        self.assertIn("touch fingers", self.play("east"))
        self.assertIn("a long drip", self.play("look mother"))
        self.assertIn("a boat creaks", self.play("look crab"))
        self.assertIn("counts to three", self.play("look root"))
        self.assertIn("smaller spoon", self.play("east"))
        self.assertIn("upside down", self.play("look under table"))
        self.assertIn("red twig", self.play("south"))
        self.assertIn("rolled tight", self.play("west"))
        self.assertEqual(self.game.current_room().id, "bowl_wood_door")
        self.assertIn("white saucer", self.play("north/west/north"))
        self.assertIn("a peach a jug", self.play("quests"))
        self.assertIn("lift an inch", self.play("east"))
        self.assertIn("claws", self.play("look neighbor"))
        self.assertIn("black pot", self.play("west"))
        self.assertIn("little holes", self.play("look in boat"))
        self.assertIn("hour left", self.play("look at peach"))
        self.assertIn("dry foot", self.play("look frog"))
        self.assertIn("flat foot", self.play("look at lamp"))
        self.assertIn("folded note", self.play("look in saucer"))
        self.assertIn("pink tongue", self.play("look in clam shell"))
        self.assertIn("white elbow", self.play("look in small house"))
        self.assertIn("first stone", self.play("read folded note"))
        self.assertIn("enough to climb", self.play("look orchard"))
        self.assertIn("flat deck", self.play("put lamp in pot"))
        self.play("float lamp under saucer")
        self.assertEqual(self.game.state["quests"][QUEST]["step"], 1)
        self.assertIn("dry seat", self.play("hint"))
        self.assertIn("deep split", self.play("float lamp on saucer"))
        self.assertEqual(self.game.state["quests"][QUEST]["step"], 2)
        self.assertIn("blue bowl", self.play("quests"))
        self.reload()
        self.assertIn("white speck", self.play("south/east/south"))
        self.assertIn("small foot", self.play("look reed"))
        self.assertIn("cold brine", self.play("look seam"))
        self.assertIn("old teeth", self.play("feel pits"))
        self.assertIn("clear drop", self.play("feel seam"))
        self.assertIn("narrow edge", self.play("look"))
        self.assertIn("afternoon", self.play("look frog"))
        self.assertIn("peach falls", self.play("cover split and reed"))
        self.assertIn("rolled tight", self.play("west"))
        self.assertIn("salt seam", self.play("turn finger edge on"))
        self.assertEqual(self.game.current_room().id, "bowl_wood_door")
        self.assertIn("print of a fingernail", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.assertIn("soft clap", self.play("west"))
        self.assertIn("sit down to hold", self.play("look"))
        self.play("east")
        self.reload()
        self.assertIn("little white dish", self.play("look"))
        self.assertIn("leans with it", self.play("look lamp"))
        self.assertNotIn("soft clap", self.play("west"))
        for cmd in ("map", "map bowl wood", "map all"):
            self.assertIn("bowl wood", self.play(cmd))
        self.assertIn("6 motes", self.play("look Salt Seam"))
        self.play("take Salt Seam")
        self.reload()
        self.assertIn(SEAM, self.game.explorer.inventory)
        self.play("east/north/west/west")
        self.assertIn("muddy handprints", self.play("look chair"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice):
        self.retrieve()
        before = self.game.seed.total_motes_fed
        supplies = Counter(self.game.current_room().items)
        self.play(choice + " Salt Seam")
        self.reload()
        self.play("keep Salt Seam/feed Salt Seam")
        kept = choice == "keep"
        if kept:
            supplies.update(["resin", "coral_fragments"])
        self.assertEqual(Counter(self.game.current_room().items), supplies)
        self.assertEqual(self.game.seed.total_motes_fed - before, 0 if kept else 6)
        self.assertEqual(self.game.state["artifacts_status"][SEAM], "kept" if kept else "fed")
        self.assertNotIn(SEAM, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[SEAM]["location"])
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep_and_early_graft(self):
        self.start()
        self.decide("keep")
        self.play("switch steward")
        before = self.game.seed.motes
        self.assertIn("75 motes", self.play("graft Bowl Wood"))
        self.assertEqual(self.game.seed.motes, before)

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("bowl_wood", old)
        self.reload()
        self.decide("feed")
        for zone, artifact in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], artifact)
