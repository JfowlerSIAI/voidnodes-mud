"""Sound Pit through the command parser and temporary save slots."""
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


BELL = "sound_pit_gate_bell"
QUEST = "zone:sound_pit"


class SoundPitTrips(unittest.TestCase):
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

    def retrieve(self, answer="no"):
        bring_into_view(self.game, "sound_pit")
        self.assertIn("sound pit", self.play("seek"))
        self.assertIn("two fingers", self.play("seek Sound Pit"))
        self.assertIn("right hands", self.play("look hands"))
        self.assertEqual(self.game.current_room().id, "sound_pit_stool")
        self.assertIn("last line of the shift", self.play("quests"))
        early = self.play("whistle")
        self.assertIn("poor little whistle", early)
        self.assertIn("one pea", early)
        self.assertIn("standing on their heads", self.play("look clapper"))
        self.assertIn("smaller pea", self.play("look down"))
        self.assertIn("pay sheet", self.play("look under the stool"))
        self.assertIn("reads to the reader", self.play("read pay sheet"))
        self.assertIn("silver spoon", self.play("look bells"))
        self.assertIn("own silver", self.play("hint"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))

        self.assertIn("lift the latch", self.play("north/west"))
        self.assertIn("finger of cold iron", self.play("look in the hole"))
        self.assertIn("get the plum", self.play("look gate"))
        self.assertIn("feet are cold", self.play("east/east"))
        self.assertIn("shake it", self.play("look gate"))
        self.assertIn("coat sleeves", self.play("west/north/north"))
        self.assertEqual(self.game.current_room().id, "sound_pit_lip")
        self.assertIn("two short puffs", self.play("west"))
        self.play("south/east/south")
        self.assertIn("second spoon", self.play("strike the cracked bell"))
        self.assertIn("from the road", self.play("quests"))
        self.assertIn("same gate", self.play("north"))
        self.assertIn("quilt", self.play("squeak click"))
        self.reload()
        self.assertEqual(self.game.current_room().id, "sound_pit_floor")
        self.assertIn("from the road", self.play("quests"))
        pair = self.play("strike latch")
        self.assertIn("cold as nails", pair)
        self.assertIn("lift the hammer clear", pair)
        self.assertIn("are you asleep", self.play("east"))
        self.assertIn("loudest whisper", self.play("look voice"))
        self.assertIn("small iron nail", self.play("look hole"))
        self.assertIn("how did you", self.play("yes"))
        self.reload()
        self.assertIn("keeping time", self.play("look bed"))
        reply = self.play(answer)
        self.assertIn("one heel against the other", reply)
        self.assertIn("your nose", reply)
        self.assertIn("mine too", self.play("look in ear"))
        self.assertIn("he holds his too", self.play("look boy"))
        self.assertIn("he holds his too", self.play("look breath"))
        self.play("west")

        self.assertIn("black paper", self.play("north"))
        self.assertIn("six hundred coats", self.play("look book"))
        self.assertIn("brass studs", self.play("look black paper"))
        self.assertIn("three words", self.play("look pinholes"))
        self.assertIn("to be asleep", self.play("read folded note"))
        self.assertIn("on tiptoe", self.play("look woman"))
        self.assertIn("rub both hands", self.play("look down"))
        self.assertIn("slipper", self.play("whistle once"))
        self.play("whistle twice tomorrow")
        self.assertIn("how many notes", self.play("quests"))
        self.assertIn("coat sleeves", self.play("north"))
        ending = self.play("whistle twice")
        for fragment in ("black cuff", "over a thumb", "penny", "gate bell"):
            self.assertIn(fragment, ending)
        self.assertIn("perfect little ear", self.play("look"))
        self.assertIn("bare heels", self.play("look woman"))
        self.assertIn("complete", self.play("quests"))
        self.assertIn("red wool", self.play("north"))
        self.assertEqual(self.game.current_room().id, "sound_pit_sill")
        self.assertIn("the other one", self.play("look between spoons"))
        self.assertIn("other one", self.play("look spoons"))
        self.assertIn("white tooth", self.play("look spoon"))
        for command in ("map", "map Sound Pit", "map all"):
            self.assertIn("sound pit", self.play(command))

        self.reload()
        self.assertIn("perfect little ear", self.play("south"))
        self.assertNotIn("red wool", self.play("north"))
        description = self.play("look Gate Bell")
        self.assertIn("metal scraps", description)
        self.assertIn("8 motes", description)
        self.play("take Gate Bell")
        self.reload()
        self.assertIn(BELL, self.game.explorer.inventory)
        self.play("south/south/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice):
        items = Counter(self.game.current_room().items)
        motes = self.game.seed.total_motes_fed
        if choice == "keep":
            items.update(["metal_scraps", "wire", "rope"])
            status = "kept"
        else:
            motes += 8
            status = "fed"
        self.play(choice + " Gate Bell")
        self.reload()
        for retry in (None, choice, "feed" if choice == "keep" else "keep"):
            if retry:
                self.play(retry + " Gate Bell")
            self.assertEqual(self.game.state["artifacts_status"][BELL], status)
            self.assertNotIn(BELL, self.game.explorer.inventory)
            self.assertEqual(Counter(self.game.current_room().items), items)
            self.assertEqual(self.game.seed.total_motes_fed, motes)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep(self):
        self.start()
        self.retrieve("hook little finger")
        self.decide("keep")

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("sound_pit", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["sound_pit"], BELL)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.decide("feed")
