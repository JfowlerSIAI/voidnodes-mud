"""Bee Vote through the parser, with temporary save slots."""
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


COMB = "bee_vote_scout_comb"


class BeeVoteTrips(unittest.TestCase):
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
        bring_into_view(self.game, "bee_vote")
        self.assertIn("bee vote", self.play("seek"))
        self.assertIn("between your toes", self.play("seek Bee Vote"))
        self.assertIn("big toe", self.play("look brush"))
        self.assertIn("far side", self.play("look through it"))
        self.assertIn("folded note", self.play("north"))
        self.assertIn("pinhole", self.play("look map"))
        self.assertIn("grain of rice", self.play("look pinhole"))
        self.assertIn("in red", self.play("look cheek"))
        self.assertIn("baby", self.play("look rice"))
        self.assertIn("black thread", self.play("look baby"))
        self.assertIn("brass bar", self.play("east"))
        self.assertEqual(self.game.current_room().id, "bee_vote_chair")
        self.assertIn("tide line", self.play("north"))
        self.assertIn("black with old honey", self.play("look scout"))
        self.play("take torn fabric/south")
        self.assertIn("gone brown", self.play("east"))
        self.assertIn("torn_fabric", self.game.explorer.inventory)
        self.assertIn("hollow", self.play("east"))
        self.assertIn("fold of sail", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bee_vote_mast")
        self.play("west/west/drop torn fabric")
        self.assertNotIn("torn_fabric", self.game.explorer.inventory)
        self.assertNotIn("gone brown", self.play("east"))
        self.assertEqual(self.game.current_room().id, "bee_vote_wash")
        self.play("west")
        self.assertIn("loose end", self.play("hint"))
        self.assertIn("turn round to hear", self.play("tell bees she is away"))
        self.assertIn("last note", self.play("tell bees birth"))
        self.assertIn("two of you hold it up", self.play("tell bees keeper died"))
        self.assertIn("ash pan", self.play("unfold note"))
        self.assertIn("yellow ducks", self.play("look cloth"))
        self.assertIn("sock on its tail", self.play("look water"))
        self.assertIn("two squares west", self.play("quests"))
        self.assertIn("stuck at six", self.play("west"))
        self.assertIn("inside of the curl", self.play("look six"))
        self.assertIn("bed is wedged", self.play("look inside six"))
        self.assertIn("straight up for two beats", self.play("west"))
        self.assertIn("back", self.play("read paper"))
        self.assertIn("cuff", self.play("pull it"))
        self.assertIn("bone", self.play("look stove"))
        self.reload()
        self.assertIn("picks a house", self.play("quests"))
        self.play("east/east")
        self.assertIn("sea is coming back", self.play("read paper"))
        self.assertIn("little boat", self.play("look blue line"))
        self.assertIn("four children", self.play("look boat"))
        self.assertIn("grain of salt", self.play("tell bees keeper died"))
        self.assertIn("grain of salt", self.play("dance down two"))
        self.assertIn("wet to the waist", self.play("tell them the sea is coming back at six"))
        self.assertIn("each beat", self.play("look"))
        self.assertIn("round hole", self.play("look moon"))
        self.assertIn("grain of rice", self.play("look hole"))
        self.assertIn("you were born", self.play("look rice"))
        miss = self.play("dance up two beats")
        self.assertIn("one of her own", miss)
        self.assertIn("wet shirt", miss)
        self.play("dance down two beats west")
        self.assertIn("how many beats", self.play("quests"))
        self.assertIn("fold of sail", self.play("east/east/north"))
        self.play("west/west")
        self.assertIn("scout comb", self.play("dance down two beats"))
        self.assertIn("yellow ducks", self.play("look in hem"))
        self.assertIn("moon with wax", self.play("look"))
        journal = self.play("quests")
        self.assertIn("one vote for the stove", journal)
        self.assertIn("complete", journal)
        self.reload()
        self.assertIn("moon with wax", self.play("look"))
        self.assertIn("saucer", self.play("east/east/north"))
        self.assertEqual(self.game.current_room().id, "bee_vote_box")
        self.assertIn("more gold", self.play("look stove scout"))
        self.assertIn("8 motes", self.play("look scout"))
        self.assertIn("bee vote", self.play("map"))
        self.play("south/north")
        self.assertIn("8 motes", self.play("look Scout Comb"))
        self.play("take Scout Comb")
        self.reload()
        self.assertIn(COMB, self.game.explorer.inventory)
        self.assertIn("more gold", self.play("look scout"))
        self.assertIn("8 motes", self.play("look Scout Comb"))
        self.play("south/west/west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def resolve(self, choice, status, motes, supplies):
        before = self.game.seed.total_motes_fed
        pad = Counter(self.game.current_room().items)
        self.play(choice + " Scout Comb")
        self.assertEqual(self.game.state["artifacts_status"][COMB], status)
        self.reload()
        self.play("keep Scout Comb/feed Scout Comb")
        self.assertEqual(self.game.state["artifacts_status"][COMB], status)
        self.assertNotIn(COMB, self.game.explorer.inventory)
        self.assertEqual(self.game.seed.total_motes_fed, before + motes)
        self.assertEqual(Counter(self.game.current_room().items), pad + Counter(supplies))
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve()
        self.resolve("keep", "kept", 0, ["crystal_shards", "resin", "metal_scraps"])

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("bee_vote", old)
        self.reload()
        self.assertEqual(self.game.state["zone_artifacts"]["bee_vote"], COMB)
        for zone, choice in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], choice)
        self.retrieve()
        self.resolve("feed", "fed", 8, [])
