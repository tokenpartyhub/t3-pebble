"""One short non-musical notification ping for tinyplay/aplay/afplay."""
from math import sin, pi, exp
import wave, struct
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'output/bin/notify.wav'
out.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(out),'wb') as f:
    f.setparams((1,2,16000,0,'NONE',''))
    for i in range(8000):
        t=i/16000
        s=4800*min(1,i/128)*exp(-11*t)*sin(2*pi*(870*t-40*t*t))
        f.writeframesraw(struct.pack('<h',round(s)))
