"""Walk Shade Loft through the parser with temporary save slots."""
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


PUNCH = "shade_loft_punch"
QUEST = "zone:shade_loft"


class ShadeLoftTests(unittest.TestCase):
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

    def walk(self):
        bring_into_view(self.game, "shade_loft")
        self.assertIn("shade loft", self.play("seek"))
        self.assertEqual(self.game.state["zone_artifacts"]["shade_loft"], PUNCH)
        self.assertIn("little wet marks", self.play("seek Shade Loft"))
        self.assertIn("a row of yellow squares", self.play("look through nine"))
        self.assertIn("blue cap", self.play("look pencil"))
        self.assertIn("round as a pea", self.play("look through i"))
        self.assertIn("the i in night", self.play("look in his cap"))
        self.assertIn("one more", self.play("read back of ticket"))
        self.assertIn("two blue glass", self.play("look cuff"))
        self.assertIn("white", self.play("look my cuff"))
        self.assertIn("throwing rice", self.play("look through the six"))
        self.assertIn("lake's worth", self.play("look in glass"))
        self.assertIn("a grain of rice", self.play("look screw"))
        self.assertIn("under a cork", self.play("look rice"))
        self.assertIn("pear tree", self.play("look cork"))
        self.assertIn("rings six times", self.play("look wet hand"))
        self.assertIn("faster than your own", self.play("look at my hand"))
        self.assertEqual(self.game.current_room().id, "shade_loft_sill")
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.assertEqual(self.game.state.get("zones_cleared", 0), 0)
        self.assertIn("five toes", self.play("seek Shade Loft/north"))
        self.assertIn("glove", self.play("look at wing"))
        self.assertIn("tick under your thumb", self.play("look in pockets"))
        self.assertIn("four heels", self.play("look at feet"))
        self.assertIn("nail", self.play("hint"))
        self.assertIn("rust stain", self.play("west"))
        self.assertIn("may 5", self.play("north"))
        self.assertIn("sits up straight", self.play("look shirt"))
        self.assertIn("for yards", self.play("look wire"))
        self.assertIn("iron dog", self.play("look in pocket"))
        self.assertIn("brass rod", self.play("east/north"))
        self.assertIn("your elbows", self.play("look in slot"))
        self.assertEqual(self.game.current_room().id, "shade_loft_counter")
        self.assertIn("cord loops", self.play("south"))
        self.assertIn("touches the clock", self.play("pull low cord"))
        self.assertIn("touches the clock", self.play("stand in heels"))
        self.play("pull high cord twice")
        self.assertIn("cord loops", self.play("look"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("loose thread", self.play("pull high cord"))
        self.assertIn("solid claim ticket", self.play("quests"))
        self.reload()
        self.assertNotIn("cord loops", self.play("look"))
        self.assertIn("caught fast", self.play("north"))
        self.assertIn("an inch toward you", self.play("look"))
        self.assertIn("low slot", self.play("take ticket"))
        self.assertIn("little stone", self.play("look ticket"))
        self.assertIn("book", self.play("look in slot"))
        self.assertIn("watch studies him", self.play("read book"))
        self.assertIn("hands point straight up", self.play("look at watch"))
        self.assertIn("knocks", self.play("pull ticket"))
        self.assertIn("dog leads her out", self.play("east"))
        self.assertIn("up to the wrist", self.play("west/squeeze handles"))
        self.assertIn("pick his nose", self.play("read book"))
        self.assertIn("moved one hand", self.play("look watch"))
        self.assertIn("brass rod", self.play("north"))
        self.assertIn("punched ticket", self.play("south"))
        self.assertIn("shy dog", self.play("look at finger"))
        self.assertIn("empty heel prints", self.play("lead child home"))
        self.play("stand on ticket rack")
        self.assertIn("who should stand", self.play("quests"))
        self.assertIn("small one in front", self.play("stand in heels"))
        self.assertIn("seat on a train", self.play("look light"))
        self.assertIn("long sill", self.play("quests"))
        self.assertIn("three quick taps", self.play("south"))
        self.assertIn("shines red", self.play("look ear"))
        self.assertIn("two hands cupped", self.play("wave back"))
        self.reload()
        self.assertIn("three quick taps", self.play("look"))
        self.assertIn("the train starts", self.play("tap three times"))
        self.assertIn("hole in the ticket", self.play("look"))
        journal = self.play("quests")
        self.assertIn("long way to your hand", journal)
        self.assertIn("complete", journal)
        self.assertIn("hole in the ticket", journal)
        self.reload()
        self.assertIn("once a minute", self.play("north/look ticket"))
        self.assertIn("rod rolls", self.play("north/north"))
        self.assertEqual(self.game.current_room().id, "shade_loft_bin")
        self.assertIn("three quick taps", self.play("look at the last page"))
        self.assertIn("are you still there", self.play("read question"))
        self.assertIn("turn the page", self.play("look at my hand"))
        self.assertIn("from your side", self.play("look at taps"))
        for command in ("map", "map Shade Loft", "map all"):
            self.assertIn("shade loft", self.play(command))
        self.assertIn("one finger", self.play("south/north"))
        description = self.play("look Shade Punch")
        self.assertIn("+1 to one craft roll", description)
        self.assertIn("8 motes", description)
        self.play("take Shade Punch")
        self.reload()
        self.assertIn(PUNCH, self.game.explorer.inventory)
        self.play("south/south/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def resolve(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Shade Punch")
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.reload()
        self.play("keep Shade Punch/feed Shade Punch")
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["artifacts_status"][PUNCH], status)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(PUNCH, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[PUNCH]["location"])

    def test_keep_in_fresh_world(self):
        self.start()
        self.walk()
        self.resolve("keep", "kept", 0)
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
        self.assertIn("shade punch", zones.use_bonus(self.game.state, "craft").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))

    def test_feed_in_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        original = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("shade_loft", original)
        self.reload()
        for zone, artifact in original.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], artifact)
        self.walk()
        self.resolve("feed", "fed", 8)
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))
