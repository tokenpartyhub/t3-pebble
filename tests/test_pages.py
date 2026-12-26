from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import tarfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'docs'
KIT = ROOT / 'hardware'


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == 'id':
                self.ids.add(value)
            if name in {'href', 'src'}:
                self.targets.append(urlsplit(value))


class TestPages(unittest.TestCase):
    def test_local_links(self):
        page = Links()
        page.feed((SITE / 'index.html').read_text())
        for url in page.targets:
            if url.netloc:
                continue
            if url.fragment:
                self.assertIn(url.fragment, page.ids)
            if url.path:
                self.assertFalse(url.path.startswith('/'), url.path)
                self.assertTrue((SITE / url.path).is_file(), url.path)
        for doc in ['README.md', 'HARDWARE.md', 'COMPANION.md']:
            for ref in re.findall(r'\]\(([^)]+)\)', (ROOT / doc).read_text()):
                url = urlsplit(ref)
                if not url.netloc and url.path:
                    self.assertTrue((ROOT / url.path.replace('%20',' ')).is_file(), ref)

    def test_site_assets(self):
        for asset in ['ui.wasm', 'notify.wav', 'OFL.txt']:
            self.assertTrue((SITE / asset).is_file())
        for path in SITE.rglob('*'):
            self.assertNotIn(path.suffix, {'.pdf', '.zip', '.gz', '.step', '.stl'})
        for name in ['fit.pdf', 'SHA256SUMS', 'downloads']:
            self.assertTrue((KIT / name).exists())

    def test_downloads(self):
        for line in (KIT / 'SHA256SUMS').read_text().splitlines():
            digest, name = line.split()
            self.assertEqual(sha256((KIT / name).read_bytes()).hexdigest(), digest)
        with zipfile.ZipFile(KIT / 'downloads/t3-pebble-cases.zip') as cases:
            self.assertIsNone(cases.testzip())
            self.assertEqual(cases.read('CERN-OHL-P-2.0.txt'), (ROOT / 'case/LICENSE').read_bytes())
            self.assertEqual(cases.read('NOTICE'), (ROOT / 'case/NOTICE').read_bytes())
            self.assertEqual(cases.read('fit.pdf'), (KIT / 'fit.pdf').read_bytes())
            self.assertEqual(cases.read('HARDWARE.md'), (ROOT / 'HARDWARE.md').read_bytes())
            for variant, height in [('straight', 140), ('return', 116), ('loop', 106)]:
                dimensions = json.loads(cases.read(variant + '/dimensions.json'))
                self.assertEqual(dimensions['shell'], [78, height, 27])
                self.assertIn(variant + '/pebble.step', cases.namelist())
            self.assertIn('straight/wired-test/front-usb.stl', cases.namelist())
        with tarfile.open(KIT / 'downloads/t3-pebble-rootfs.tar.gz') as tar:
            self.assertTrue(all(t.isfile() and not t.uname and not t.gname for t in tar))
            self.assertEqual(tar.extractfile('usr/share/t3-pebble/notify.wav').read(),
                             (SITE / 'notify.wav').read_bytes())
            self.assertEqual(tar.extractfile('etc/t3-pebble.conf').read(),
                             (ROOT / 'system/t3-pebble.conf').read_bytes())
            self.assertEqual(tar.extractfile('usr/share/t3-pebble/LICENSE').read(),
                             (ROOT / 'LICENSE').read_bytes())
            self.assertEqual(tar.extractfile('usr/bin/t3-pebble').read(4), b'\x7fELF')
