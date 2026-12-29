"""Play Cheap Seats through the parser using temporary save slots."""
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


PIN = "cheap_seats_thunder_pin"


class CheapSeatsTrips(unittest.TestCase):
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
        self.play("skip", "east", "south")

    def play(self, *commands):
        with redirect_stdout(io.StringIO()) as out:
            for command in commands:
                self.game.handle_command(*parser.parse(command))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def retrieve(self):
        self.assertEqual(self.game.state["zone_artifacts"]["cheap_seats"], PIN)
        bring_into_view(self.game, "cheap_seats")
        self.assertIn("cheap seats", self.play("seek"))
        self.assertNotIn("two pins for the dark", self.play("quests"))
        self.play("seek cheap seats")
        self.assertEqual(self.game.current_room().id, "cheap_seats_step")
        self.assertIn("brass pipe", self.play("look at the iron dog"))
        self.assertIn("both knees", self.play("look under dog"))
        self.assertIn("good for two", self.play("look collar"))
        self.assertIn("tiny round hat", self.play("look tag"))
        self.assertIn("hard edge", self.play("pet dog"))
        self.assertIn("iron dog", self.play("quests"))
        self.assertIn("plink. plink.", self.play("scrape boots"))
        self.assertIn("quite dark", self.play("quests"))

        self.assertIn("brass rail", self.play("north"))
        self.assertIn("do that anywhere", self.play("look price"))
        self.assertIn("list of sounds", self.play("read card"))
        self.assertIn("pair of pants", self.play("read list"))
        self.assertIn("laps over", self.play("west"))
        self.assertIn("round dent", self.play("east", "east"))
        self.assertIn("turned down a corner", self.play("look at the book"))
        self.assertIn("hurt the gloves", self.play("look sun"))
        self.assertIn("mark a place", self.play("look in black cuff"))
        self.assertIn("slip of paper", self.play("west", "north"))
        self.assertIn("white edge is fast", self.play("pull white hem"))
        self.assertEqual(self.game.current_room().id, "cheap_seats_stool")
        for command in ("map", "map cheap seats", "map all"):
            self.assertIn("cheap seats", self.play(command))
        self.assertIn("another coat", self.play("north"))
        self.assertEqual(self.game.current_room().id, "cheap_seats_stool")
        self.assertIn("good for two on the way out", self.play("read receipt"))
        self.assertIn("half a penny", self.play("look cut"))
        self.assertIn("teeth", self.play("peek through gap"))
        self.assertIn("count the teeth", self.play("peek under blind"))
        self.assertIn("thin bright line", self.play("look"))
        self.assertIn("whole iron dog", self.play("look under blind"))
        self.assertIn("whole iron dog", self.play("look through holes"))
        self.assertIn("fine lead", self.play("look teeth"))
        self.assertIn("teeth", self.play("pin hems"))
        self.assertIn("drying rack", self.play("hint"))
        self.assertIn("thin bright line", self.play("look"))
        self.assertIn("dot of sun", self.play("pull blue hem over white hem"))

        self.reload()
        self.assertIn("by touch", self.play("quests"))
        self.assertIn("hard little knots", self.play("look cut"))
        self.assertIn("springs back", self.play("look ring finger"))
        self.assertIn("little dents", self.play("read slip"))
        self.assertIn("one more", self.play("tap once"))
        self.play("squeeze hand three times")
        self.assertIn("twice again", self.play("look"))
        self.assertIn("wait all night", self.play("squeeze hand twice"))
        self.assertIn("empty cuffs", self.play("look knuckles"))
        self.assertIn("little finger", self.play("let go of both hands"))
        self.assertIn("another coat", self.play("north"))
        self.assertIn("whose hands", self.play("quests"))
        self.assertIn("hand in hand", self.play("join hands"))
        self.assertIn("buried every end", self.play("look hems"))
        self.assertIn("good for two", self.play("read small print"))
        self.assertIn("hard little knots", self.play("look under seat"))
        self.assertIn("different time", self.play("look"))
        self.assertIn("complete", self.play("quests"))

        self.assertIn("two sleeves", self.play("north"))
        self.assertEqual(self.game.current_room().id, "cheap_seats_back")
        self.assertIn("different time", self.play("south"))
        self.reload()
        self.assertNotIn("two sleeves", self.play("north"))
        self.assertIn("star was sewn on", self.play("look hole"))
        self.assertEqual(self.game.current_room().id, "cheap_seats_back")
        description = self.play("look Thunder Pin")
        self.assertIn("wire and rope", description)
        self.assertIn("7 motes", description)
        self.play("take Thunder Pin")
        self.reload()
        self.assertIn(PIN, self.game.explorer.inventory)
        self.play("south", "south", "south")
        self.assertIn("draw a fan", self.play("look dog"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward, motes):
        before = self.game.seed.total_motes_fed
        expected = Counter(self.game.current_room().items) + Counter(reward)
        result = self.play(choice + " Thunder Pin")
        self.assertIn("clear ping" if choice == "keep" else "shake himself dry", result)
        self.reload()
        for attempt in (None, "keep Thunder Pin", "feed Thunder Pin"):
            if attempt:
                self.play(attempt)
            self.assertEqual(self.game.state["artifacts_status"][PIN], status)
            self.assertNotIn(PIN, self.game.explorer.inventory)
            self.assertEqual(Counter(self.game.current_room().items), expected)
            self.assertEqual(self.game.seed.total_motes_fed, before + motes)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_keep_in_fresh_world(self):
        self.start()
        self.retrieve()
        self.decide("keep", "kept", ["wire", "rope"], 0)

    def test_feed_in_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("cheap_seats", old)
        self.reload()
        for zone, artifact in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], artifact)
        self.retrieve()
        self.decide("feed", "fed", [], 7)
        self.assertIsNone(self.game.artifacts_db[PIN]["location"])


if __name__ == "__main__":
    unittest.main()
