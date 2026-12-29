"""Shell Law through typed commands and temporary save slots."""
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


SHELL = "shell_law_must_shell"
QUEST = "zone:shell_law"


class ShellLawTrips(unittest.TestCase):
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
            for line in commands.split("/"):
                self.game.handle_command(*parser.parse(line))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def hatch(self):
        bring_into_view(self.game, "shell_law")
        self.assertIn("shell law", self.play("seek"))
        self.assertEqual(self.game.state["zone_artifacts"]["shell_law"], SHELL)
        self.assertNotIn("law of the hen", self.play("quests"))
        self.assertIn("thumbprint", self.play("seek shell law"))
        self.assertIn("two tries", self.play("look hats"))
        self.assertIn("counting at thirteen", self.play("look dip"))
        self.assertIn("right under yours", self.play("look last wooden hat"))
        self.assertIn("kitchen light", self.play("look in hat"))
        self.assertIn("kitchen light", self.play("look lining"))
        self.assertIn("two eggs", self.play("north"))
        self.assertIn("second player", self.play("quests"))
        self.assertIn("steel glasses", self.play("look hen"))
        self.assertIn("for a window", self.play("look in box"))
        self.assertIn("ate the wick", self.play("look at the glasses"))
        self.assertIn("size of a beak", self.play("look spoon"))
        self.assertIn("falls off", self.play("look little man"))
        self.assertIn("fold their hands", self.play("why"))
        self.assertIn("just the same way", self.play("look under his wig"))
        self.assertIn("prints point out", self.play("look hats"))
        self.assertIn("feed trough", self.play("hint"))
        self.assertIn("ate the rules", self.play("west"))
        self.assertIn("two eggs", self.play("east"))
        self.assertIn("still whole", self.play("crack end"))
        self.assertIn("still whole", self.play("buckle my shoe"))
        self.assertIn("one peeks", self.play("tap must and end"))
        self.play("crack must and end")
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("two eggs", self.play("look"))
        self.assertIn("sneeze", self.play("tap must with spoon"))
        self.assertIn("wrong feet", self.play("look boots"))
        self.assertIn("whole court jumps", self.play("clap"))
        self.reload()
        self.assertIn("both eyes", self.play("look feather"))
        self.assertIn("two children", self.play("sneeze"))
        self.assertIn("steel glasses", self.play("look hen"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertIn("ring the bell", self.play("quests"))

    def cross_board(self, move):
        self.assertIn("onto the cup", self.play("north"))
        self.assertIn("size nine", self.play("ring bell"))
        self.assertIn("even a chick", self.play("look under board"))
        self.assertIn("black nail", self.play("look bun"))
        self.assertIn("three-toed star", self.play("east"))
        self.assertIn("real tongue", self.play("west"))
        self.assertIn("ting.", self.play(move))
        self.assertIn("takes off its wig", self.play("look cup"))
        self.assertIn("in a strawberry", self.play("look squares"))
        self.assertIn("six thin legs", self.play("look bun"))
        self.assertIn("white square", self.play("north"))
        self.assertIn("crowd of hats", self.play("north"))
        self.assertEqual(self.game.current_room().id, "shell_law_last")
        self.assertIn("sparrow", self.play("west"))
        self.assertIn("heel or toes", self.play("east"))
        miss = self.play("heel first")
        self.assertIn("very top of the sky", miss)
        self.assertIn("catch it in both hands", miss)
        self.assertIn("onto the white", self.play("look white square"))
        self.assertIn("one step still to go", self.play("toes then heel"))
        self.reload()
        self.assertIn("hold the pin", self.play("quests"))
        self.assertIn("pink rake", self.play("look must"))
        self.assertIn("crowd of hats", self.play("north"))
        self.assertIn("out of breath", self.play("stay still"))
        self.assertIn("child laughs", self.play("step on heel"))
        self.assertIn("little stars", self.play("look"))
        self.assertIn("beside you", self.play("look must"))
        self.assertIn("complete", self.play("quests"))
        self.assertIn("small hand", self.play("north"))
        self.assertEqual(self.game.current_room().id, "shell_law_floor")
        for command in ("map", "map shell law", "map all"):
            self.assertIn("shell law", self.play(command))

    def retrieve(self):
        self.play("south")
        self.assertIn("twelve votes", self.play("look"))
        self.assertIn("all six feet", self.play("look pin"))
        self.assertNotIn("first man walks off", self.play("north"))
        self.assertIn("must shell", self.play("ih"))
        description = self.play("look Must Shell")
        self.assertIn("+1", description)
        self.assertIn("upgrade", description)
        self.assertIn("7 motes", description)
        self.play("take Must Shell")
        self.reload()
        self.assertIn(SHELL, self.game.explorer.inventory)
        self.assertIn("7 motes", self.play("south/south/south/look Must Shell"))
        self.play("south")
        self.assertIn("kitchen light", self.play("look in last hat"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, motes, effect):
        before = self.game.seed.total_motes_fed
        self.assertIn(effect, self.play(choice + " Must Shell"))
        self.reload()
        self.play("keep Must Shell/feed Must Shell")
        self.assertEqual(self.game.seed.total_motes_fed, before + motes)
        self.assertEqual(self.game.state["artifacts_status"][SHELL], status)
        self.assertNotIn(SHELL, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[SHELL]["location"])
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_cup_and_keep(self):
        self.start()
        self.reload()
        self.hatch()
        self.cross_board("step back to cup")
        self.retrieve()
        self.decide("keep", "kept", 0, "five small dents")
        bonus = zones.use_bonus(self.game.state, "upgrade")
        self.assertIn("must shell", bonus.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))

    def test_old_world_bun_and_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("shell_law", old)
        self.reload()
        for zone, artifact in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], artifact)
        self.hatch()
        self.cross_board("step bun")
        self.retrieve()
        self.decide("feed", "fed", 7, "seven white chips")
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
