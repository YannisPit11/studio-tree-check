from pathlib import Path
import unittest
from treecheck import inspect


class TreeTests(unittest.TestCase):
    def test_example(self):
        data = Path(__file__).with_name("example.rbxmx").read_bytes()
        count, scripts, issues = inspect(data)
        self.assertEqual(count, 3)
        self.assertEqual(scripts, ["ModuleScript at '/Lobby/Doors'"])
        self.assertEqual(issues, ["Duplicate sibling name at '/Lobby/Doors'",
                                  "Missing target 'D' for '/Lobby/Doors'.'Value'"])
        fixed = data.replace(b">Doors<", b">Controller<", 1)
        for target in (b"B", b"null"):
            self.assertFalse(inspect(fixed.replace(b">D<", b">" + target + b"<"))[2])

    def test_repeated_id(self):
        item = b'<Item class="Folder" referent="A"/>'
        self.assertIn("Repeated referent 'A'", inspect(b"<roblox>" + item * 2 + b"</roblox>")[2])

    def test_invalid_input(self):
        for data in (b"<other/>", b"<!DOCTYPE roblox><roblox/>", b"\0"):
            with self.assertRaises(ValueError):
                inspect(data)
