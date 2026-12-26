"""Make the standalone offline simulator from the same C core and design assets."""
from pathlib import Path
import base64
root = Path(__file__).resolve().parents[1]
template = (root/'tools/preview.html').read_text()
for key, path, mime in [
    ('WASMB64','build/ui.wasm',''), ('TONEDATA','output/bin/notify.wav',''),
    ('LOOPPNG','hardware/images/loop-handheld.jpg','image/jpeg'),
    ('PAIRPNG','hardware/images/handheld.jpg','image/jpeg'),
    ('DOCKPNG','hardware/images/dock.jpg','image/jpeg'),
    ('ENFLEX','hardware/images/fpc.en.svg','image/svg+xml'),
    ('FPCSVG','hardware/images/fpc.svg','image/svg+xml')]:
    enc = base64.b64encode((root/path).read_bytes()).decode()
    template = template.replace(key, (f'data:{mime};base64,' if mime else '') + enc)
(root/'output/demo.html').write_text(template)
