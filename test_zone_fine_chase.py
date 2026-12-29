"""Fine Chase through the parser, with a fresh world and an older save."""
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


SPUR = "fine_chase_ink_spur"


class FineChaseTrips(unittest.TestCase):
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

    def reach_oak(self, beat):
        bring_into_view(self.game, "fine_chase")
        self.assertIn("fine chase", self.play("seek"))
        self.assertIn("scissor cut", self.play("seek fine chase"))
        self.assertIn("six bent knees", self.play("east"))
        self.assertIn("over one ear", self.play("look rider"))
        self.assertIn("stirrups", self.play("shout go"))
        self.assertIn("rides his own red cap", self.play(beat))
        self.assertIn("ride it before", self.play("look flea"))
        self.reload()
        self.assertIn("piece of hide", self.play("north"))
        self.assertEqual(self.game.current_room().id, "fine_chase_drum")
        coats = self.play("west/west")
        self.assertIn("inside out", coats)
        self.assertIn("sixth sleeps", coats)
        self.assertIn("with both hands", self.play("look sixth pup"))
        self.assertIn("five more knots", self.play("look knot"))
        self.assertIn("his own bottom", self.play("look thumb"))
        self.play("take hide/east/east")
        self.assertIn("old toad", self.play("north"))
        self.assertIn("hide", self.game.explorer.inventory)
        self.assertIn("gold eye", self.play("look sun"))
        self.assertIn("lower lid", self.play("look in the gold eye"))
        self.assertIn("milk tooth", self.play("look hair"))
        self.assertIn("wren", self.play("look tooth"))
        self.assertIn("hollow cup", self.play("look at the milk tooth"))
        self.assertIn("little door", self.play("shush boy"))
        self.assertIn("he bites you", self.play("warn doe"))
        self.assertIn("daylight", self.play("look doe"))
        self.assertIn("the boy's nose", self.play("erase dot"))
        self.assertIn("top of a shout", self.play("hint"))
        self.assertIn("still soft", self.play("look"))

    def retrieve(self, first_move, beat="beat drum"):
        self.reach_oak(beat)
        self.assertIn("hook of a question", self.play(first_move))
        self.assertIn("begun a fly", self.play("look horse"))
        self.assertIn("small black dot", self.play("quests"))
        self.reload()
        self.assertNotIn("old toad", self.play("south/north"))
        self.assertIn("stirrup", self.play("east"))
        self.assertIn("folded note", self.play("look under saddle"))
        self.assertIn("put its legs out", self.play("look nose"))
        self.assertIn("chin-up", self.play("look whisker"))
        self.assertIn("you can ride", self.play("read folded note"))
        self.assertIn("blackbird", self.play("ask boy"))
        self.assertIn("blackbird", self.play("put dot"))
        self.assertIn("sees you twice", self.play("roll dot into eye"))
        self.assertIn("small fly", self.play("look nose"))
        self.assertIn("you can ride", self.play("look note"))
        self.assertIn("split hoof", self.play("east"))
        self.assertIn("no getting a foot", self.play("east"))
        self.assertEqual(self.game.current_room().id, "fine_chase_end")
        self.assertIn("hind feet", self.play("look second set of hoofprints"))
        order = self.play("after rode")
        self.assertIn("after her!", order)
        self.assertIn("backward", order)
        self.assertIn("purple beads", self.play("south"))
        self.assertIn("purple ear", self.play("look in the hat"))
        self.assertIn("split hoof", self.play("north"))
        self.play("put dot after horse")
        self.assertIn("no getting a foot", self.play("east"))
        self.assertIn("room to walk", self.play("quests"))
        self.assertIn("ink spur", self.play("put dot after her"))
        self.assertIn("blackbirds", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("blackbirds", self.play("look"))
        self.assertIn("fresh hoofprint", self.play("east"))
        self.assertEqual(self.game.current_room().id, "fine_chase_white")
        for command in ("map", "map fine chase", "map all"):
            self.assertIn("fine chase", self.play(command))
        description = self.play("look ink spur")
        self.assertIn("bone needles", description)
        self.assertIn("7 motes", description)
        self.play("take ink spur")
        self.reload()
        self.assertIn(SPUR, self.game.explorer.inventory)
        self.play("west/west/west")
        self.assertIn("keep it level", self.play("look tooth"))
        self.assertIn("young wren", self.play("look milk tooth"))
        self.assertIn("begun a fly", self.play("look tail"))
        self.play("south/west/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.assertIn("hide", self.game.explorer.inventory)

    def decide(self, choice, status, motes, supplies):
        before = self.game.seed.total_motes_fed
        pad = Counter(self.game.current_room().items)
        self.play(choice + " ink spur")
        self.reload()
        self.play("keep ink spur/feed ink spur")
        self.assertEqual(self.game.state["artifacts_status"][SPUR], status)
        self.assertNotIn(SPUR, self.game.explorer.inventory)
        self.assertEqual(self.game.seed.total_motes_fed - before, motes)
        self.assertEqual(Counter(self.game.current_room().items), pad + supplies)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_keep_in_fresh_world(self):
        self.start()
        self.retrieve("beat drum")
        self.decide("keep", "kept", 0, Counter(bone_needles=1, hide=1))

    def test_feed_in_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("fine_chase", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["fine_chase"], SPUR)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve("bend the top into a hook", "stomp root")
        self.decide("feed", "fed", 7, Counter())
        self.assertIsNone(self.game.artifacts_db[SPUR]["location"])


if __name__ == "__main__":
    unittest.main()
