"""Build portable, allowlisted downloads without local paths or user metadata."""
from gzip import GzipFile
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from sys import argv
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
SITE = ROOT / 'docs'
KIT = ROOT / 'hardware'
ARM = OUT / 't3-pebble-rootfs.tar.gz'

def overlay():
    files = {
        'etc/t3-pebble.conf': 'system/t3-pebble.conf',
        'etc/init.d/t3-pebble': 'system/t3-pebble.init',
        'usr/bin/t3-pebble': 'output/bin/t3-pebble',
        'usr/bin/t3-pebble-run': 'system/t3-pebble-run',
        'usr/share/t3-pebble/notify.wav': 'output/bin/notify.wav',
        'usr/share/t3-pebble/OFL.txt': 'system/OFL.txt',
        'usr/share/t3-pebble/LICENSE': 'LICENSE',
    }
    with ARM.open('wb') as buf, GzipFile(filename='', fileobj=buf, mode='wb', mtime=0) as gz:
        with tarfile.open(mode='w', fileobj=gz) as tar:
            for name, src in files.items():
                path = ROOT / src
                item = tarfile.TarInfo(name)
                item.mode = 0o755 if name.startswith(('usr/bin/', 'etc/init.d/')) else 0o644
                item.size = path.stat().st_size
                with path.open('rb') as stream:
                    tar.addfile(item, stream)

def pages():
    downloads = KIT / 'downloads'
    downloads.mkdir(exist_ok=True)
    copyfile(ROOT / 'build/ui.wasm', SITE / 'ui.wasm')
    copyfile(ROOT / 'system/OFL.txt', SITE / 'OFL.txt')
    copyfile(OUT / 'bin/notify.wav', SITE / 'notify.wav')
    for name in ('fit.pdf', 'fit.en.pdf'):
        copyfile(OUT / 'pdf' / name, KIT / name)
    copyfile(ARM, downloads / ARM.name)
    case_zip = downloads / 't3-pebble-cases.zip'
    with zipfile.ZipFile(case_zip, 'w') as z:
        def add(name, path):
            item = zipfile.ZipInfo(name)
            item.external_attr = 0o100644 << 16
            z.writestr(item, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        for name in ('HARDWARE.md', 'HARDWARE.en.md'):
            add(name, ROOT / name)
        add('LICENSE', ROOT / 'LICENSE')
        add('CERN-OHL-P-2.0.txt', ROOT / 'case/LICENSE')
        add('NOTICE', ROOT / 'case/NOTICE')
        for name in ('fit.pdf', 'fit.en.pdf'):
            add(name, KIT / name)
        for variant in ['straight', 'return', 'loop']:
            folder = OUT if variant == 'return' else OUT / variant
            files = ['pebble.step','clearances.step','dimensions.json',
                     'print/01-shell.stl','print/02-cover.stl','print/03-cradle.stl','print/04-inlay.stl']
            if variant == 'straight':
                files += ['wired-test/front-usb.stl','wired-test/rear-closed.stl']
            for name in files:
                add(variant + '/' + name, folder / name)
    files = [KIT / 'fit.pdf', KIT / 'fit.en.pdf', downloads / ARM.name, case_zip,
             KIT / 'first-print/Pebble-USB-P0.zip']
    (KIT / 'SHA256SUMS').write_text(''.join(
        f'{sha256(f.read_bytes()).hexdigest()}  {f.relative_to(KIT)}\n' for f in files))

if __name__ == '__main__':
    {'overlay': overlay, 'pages': pages}[argv[1]]()
