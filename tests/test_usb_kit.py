"""Integrity checks for the offline P0 archive, without CAD or slicer dependencies."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from unittest import TestCase
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "hardware/first-print"
PREFIX = "Pebble-USB-P0/"
PAIR = ["front-usb.stl", "rear-closed.stl"]


class UsbPrototype(TestCase):
    def setUp(self):
        self.archive = ZipFile(KIT / "Pebble-USB-P0.zip")
        self.addCleanup(self.archive.close)

    def read(self, name):
        return self.archive.read(PREFIX + name)

    def test_package(self):
        self.assertIsNone(self.archive.testzip())
        files = {PREFIX + "SHA256SUMS"}
        for row in self.read("SHA256SUMS").decode().splitlines():
            digest, name = row.split("  ")
            self.assertEqual(sha256(self.read(name)).hexdigest(), digest)
            files.add(PREFIX + name)
        self.assertCountEqual(self.archive.namelist(), files)
        self.assertEqual(self.read("README.md"), (KIT / "README.md").read_bytes())
        for name, source in [("LICENSE", "LICENSE"), ("NOTICE", "case/NOTICE"),
                             ("CERN-OHL-P-2.0.txt", "case/LICENSE")]:
            self.assertEqual(self.read(name), (ROOT / source).read_bytes())
        self.assertEqual(self.read("probe.sh"), (ROOT / "system/probe.sh").read_bytes())
        self.assertEqual(self.read("README.en.md"), (KIT / "README.en.md").read_bytes())
        for suffix in ("", ".en"):
            self.assertTrue(self.read("USB-P0-fit" + suffix + ".pdf").startswith(b"%PDF"))
        self.assertEqual(json.loads(self.read("geometry.json"))["profile"], "straight/wired-test")
        parts = [p for p in files if p.endswith((".stl", ".step"))]
        self.assertCountEqual(parts, [PREFIX + "STL/" + p for p in PAIR] +
                              [PREFIX + "STEP/" + p for p in
                               ("front-usb.step", "rear-closed.step", "assembled.step")])

    def test_print_project(self):
        result = json.loads(self.read("slice.json"))
        self.assertTrue(result["sliced"])
        self.assertEqual(sorted(result["objects_mm"]), PAIR)
        with ZipFile(BytesIO(self.read("Pebble-A1-PETG.3mf"))) as plate:
            self.assertIsNone(plate.testzip())
            self.assertFalse(any(".gcode" in p for p in plate.namelist()))
            config = ElementTree.fromstring(plate.read("Metadata/model_settings.config"))
            labels = config.findall("./object/metadata[@key='name']")
            self.assertEqual(sorted(t.attrib["value"] for t in labels), PAIR)
            self.assertEqual(len(config.findall("./object/part")), 2)
            settings = json.loads(plate.read("Metadata/project_settings.config"))
            for key, value in result["settings"].items():
                actual = settings[key]
                self.assertEqual(actual, [value] if isinstance(actual, list) else value)
