import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

try:
    from bridge import panel
except ModuleNotFoundError as exc:
    if exc.name != 'PIL':
        raise
    panel = None


@unittest.skipUnless(panel, 'Install Pillow to test the display')
class Languages(unittest.TestCase):
    def test_overrides(self):
        for lang, english in [('zh-TW', False), ('en', True), ('de-DE', True)]:
            with patch.dict(os.environ, PEBBLE_LANG=lang):
                self.assertEqual(panel.prefer_english(), english)

    @patch('bridge.language.sys.platform', 'darwin')
    @patch('bridge.language.subprocess.check_output', return_value='(\n    "zh-Hans-CN",\n    "en-US"\n)')
    def test_mac_preference(self, _):
        with patch.dict(os.environ, PEBBLE_LANG=''):
            self.assertFalse(panel.prefer_english())

    @patch.dict(os.environ, PEBBLE_LANG='en')
    def test_switch_preserves_project_text(self):
        from bridge.companion import Card
        screen = panel.Panel(SimpleNamespace(path='/tmp/example', write=False))
        screen.cards = [Card('thread', 'run', '已完成', '工作中')]
        with patch.object(screen, 'text') as rendered, patch.object(panel, 'wrap', side_effect=lambda t,*a:[t]):
            screen.draw()
            labels = [call.args[2] for call in rendered.call_args_list]
            self.assertIn('Working', labels)
            self.assertIn('已完成', labels)
            self.assertIn('Read only', labels)
            screen.tap(400, 35)
            rendered.reset_mock()
            screen.draw()
            labels = [call.args[2] for call in rendered.call_args_list]
            self.assertIn('工作中', labels)
            self.assertIn('已完成', labels)
            self.assertIn('只读模式', labels)
