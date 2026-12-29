"""Packet Road through the parser, with fresh and upgraded temporary worlds."""
import io
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from engine import parser, save, zones
from main import Game


ZONE = "packet_road"
LOG = "packet_road_pocket_log"
QUEST = "zone:packet_road"
TITLE = "a good speed to stand still"


class PacketRoadTrips(unittest.TestCase):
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
        return out.getvalue().lower()

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def retrieve(self):
        self.assertEqual(self.game.state["zone_artifacts"][ZONE], LOG)
        self.assertIn("packet road", self.play("look"))
        self.assertNotIn(TITLE, self.play("quests"))
        self.assertIn("porch roof", self.play("seek Packet Road"))
        self.assertIn("three knocks", self.play("look"))
        self.assertIn("write a letter", self.play("look knocks"))
        self.assertIn("write a letter", self.play("look slot"))
        self.assertIn("wet finger", self.play("read letter"))
        self.assertIn("tell my brother", self.play("look thumb"))
        self.assertIn("where he set his hoop", self.play("look brother"))
        self.assertIn("her ear", self.play("look nine"))
        self.assertIn("off the nail", self.play("look ear"))
        self.assertEqual(self.game.current_room().id, "packet_road_porch")
        self.assertIn("propeller", self.play("east"))
        self.assertIn(TITLE, self.play("quests"))
        self.assertIn("14 mill lane", self.play("look in the seam"))
        self.assertIn("good sock", self.play("read folded note"))
        self.assertIn("tiny door", self.play("look in sock"))
        self.assertIn("apple peel", self.play("look at tiny door"))
        self.assertIn("washing a blue plate", self.play("look at the apple peel"))
        self.assertIn("kitchen table", self.play("look hinge"))
        self.assertIn("seed", self.play("look spoon"))
        self.assertIn("mill lane", self.play("spin propeller"))
        self.assertIn("spoon slides", self.play("open door"))
        self.assertIn("something gives", self.play("pull paper twist"))
        self.assertIn("handle", self.play("hint"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("shirt", self.play("north"))
        self.assertIn("iron anchor", self.play("south"))
        self.assertIn("tie his shoe", self.play("weigh anchor"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertNotIn("iron anchor", self.play("look"))
        self.assertIn("two ropes", self.play("east"))
        self.reload()
        self.assertIn("pull of the tide", self.play("quests"))
        self.assertIn("number nine twice", self.play("read log"))
        self.assertIn("half a hoop", self.play("pull long rope"))
        self.assertIn("can't quite read", self.play("show boy letter"))
        self.assertIn("bent bit of wire", self.play("look brother"))
        self.assertIn("bean field flies", self.play("bunch sails"))
        self.assertIn("wet thumb", self.play("south"))
        self.assertIn("tack", self.play("east"))
        self.assertIn("sixth post", self.play("north"))
        for command in ("map", "map Packet Road", "map all"):
            self.assertIn("packet road", self.play(command))
        self.assertIn("sit still", self.play("north"))
        self.assertIn("six dots", self.play("look at hoop"))
        self.assertIn("five gaps", self.play("look at dots"))
        self.assertIn("white paint", self.play("set six sails"))
        self.assertIn("pointing at your hand", self.play("show boy letter"))
        self.assertIn("taps his thumb", self.play("look brother"))
        self.play("set five anchors")
        self.assertIn("sit still", self.play("north"))
        self.assertEqual(self.game.current_room().id, "packet_road_wheel")
        self.assertIn("how many sails", self.play("quests"))
        solved = self.play("set five sails")
        for fragment in ("blackbird", "split the pie", "pocket log"):
            self.assertIn(fragment, solved)
        self.assertIn("five gates between six posts", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("one good hinge", self.play("north"))
        self.assertIn("shells", self.play("look"))
        self.assertEqual(self.game.current_room().resources["fish_water"], "wild")
        self.play("fish")
        self.assertEqual(self.game.current_room().id, "packet_road_gate")
        self.assertIn("just as long", self.play("look hand"))
        description = self.play("look Pocket Log")
        self.assertIn("+1", description)
        self.assertIn("7 motes", description)
        self.play("take Pocket Log")
        self.reload()
        self.assertIn(LOG, self.game.explorer.inventory)
        self.play("south/west/west/west/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice):
        before = self.game.seed.total_motes_fed
        keeping = choice == "keep"
        result = self.play(choice + " Pocket Log")
        self.assertIn("fishing line" if keeping else "seven motes", result)
        self.reload()
        self.play("keep Pocket Log/feed Pocket Log")
        self.assertEqual(self.game.seed.total_motes_fed - before, 0 if keeping else 7)
        self.assertEqual(self.game.state["artifacts_status"][LOG], "kept" if keeping else "fed")
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(LOG, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[LOG]["location"])
        bonus = zones.use_bonus(self.game.state, "fish")
        if keeping:
            self.assertIn("pocket log", bonus.lower())
            self.reload()
            self.assertIsNone(zones.use_bonus(self.game.state, "fish"))
        else:
            self.assertIsNone(bonus)
        self.play("seek Packet Road")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve()
        self.decide("keep")

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn(ZONE, old)
        self.reload()
        self.retrieve()
        self.decide("feed")
        for zone, artifact in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], artifact)
