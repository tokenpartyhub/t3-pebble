"""Pebble UI language. Keep this independent of the T3 transport and of Pillow."""
import locale
import os
import subprocess
import sys


def prefer_english():
    preference = os.getenv('PEBBLE_LANG')
    if not preference and sys.platform == 'darwin':
        try:
            raw = subprocess.check_output(['/usr/bin/defaults', 'read', '-g', 'AppleLanguages'],
                                          text=True, timeout=2, stderr=subprocess.DEVNULL)
            preference = raw.strip().lstrip('(').strip().split(',')[0].strip('" )\n')
        except (OSError, subprocess.SubprocessError):
            pass
    return not (preference or locale.getlocale()[0] or 'en').lower().startswith('zh')
