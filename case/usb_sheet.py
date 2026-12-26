"""Generate the full-size USB dry-fit card for the checked Bambu Studio plate."""
from io import BytesIO
import os
from pathlib import Path
from zipfile import ZipFile

from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

import pebble as c


def sheet(project: Path, target: Path, weight: float, seconds: int, english=False):
    def tr(zh, en):
        return en if english else zh

    pdfmetrics.registerFont(TTFont("SC", os.environ["PEBBLE_FONT"]))
    page = Canvas(str(target), pagesize=(210*mm, 297*mm), invariant=True)
    page.setTitle(tr("T3 Pebble  |  直排 USB 首样  ·  1∶1 试装卡", 'T3 Pebble  |  USB P0  ·  Full-scale fit check'))
    ink, muted, orange, pale = "#292621", "#685F55", "#B2451A", "#E7DED2"

    def text(x, y, s, size=9, color=ink, align="left", font="SC"):
        page.setFont(font, size)
        page.setFillColor(color)
        fn = {"center": page.drawCentredString, "left": page.drawString,
              "right": page.drawRightString}[align]
        fn(x*mm, y*mm, s)

    def line(x, y, xx, yy, color=muted, width=.6):
        page.setLineWidth(width)
        page.setStrokeColor(color)
        page.line(x*mm, y*mm, xx*mm, yy*mm)

    def box(x, y, w, h, r=0, stroke=ink, fill=None, width=.65):
        page.setLineWidth(width)
        page.setStrokeColor(stroke)
        if fill:
            page.setFillColor(fill)
        page.roundRect((x-w/2)*mm, (y-h/2)*mm, w*mm, h*mm, r*mm,
                       stroke=1, fill=int(bool(fill)))

    text(16, 280, "T3  PEBBLE     /     USB   P0", 10, orange, font="Helvetica-Bold")
    text(194, 280, tr("直排有线版     /     A4    100%     /     mm", 'Straight USB     /     A4    100%     /     mm'), 9, muted, "right")
    text(16, 266, tr("先试摆，再打印外壳", 'Check the fit before printing'), 23)
    text(16, 256, tr("正面朝上，保持原接法。断电后把屏和板放到图上，排线自然落下即可。", 'Power off. Lay the connected screen and board face up on the outlines. Let both cables rest naturally.'), 10)
    line(16, 250, 194, 250, ink, .9)

    x, y, p = 59, 164, c.p
    text(x, 239, tr("正面透视    /    78 × 140 × 27", 'Front view    /    78 × 140 × 27'), 9, muted, "center")
    box(x, y, c.W, c.H, c.R, muted)
    for a, b in c.bosses:
        box(x+a, y+b, 6.6, 6.6, 3.3, muted)
        box(x+a, y+b, 2.06, 2.06, 1.03, muted, pale)
    box(x, y+p.y, p.w, p.h, .3, ink, width=1.05)
    box(x+c.wx, y+c.wy, c.ww, c.wh, 1, orange, width=.85)
    page.setDash(2, 2)
    box(x+c.wx, y+c.wy, p.aw, p.ah, 0, muted, width=.4)
    page.setDash()
    text(x, 193, tr("玻璃外缘", 'Glass'), 12, ink, "center")
    text(x, 184, "43.44 × 75.30", 9.5, ink, "center")
    text(x, 171, tr("橙线为开窗", 'Opening'), 8, orange, "center")
    text(x, 165, "41.22 × 68.10", 8, orange, "center")

    bx, by = x+c.bx, y+c.by
    edge = y+p.y-p.h/2
    top = by+c.PCB[1]/2
    box(bx, by, *c.PCB, .45, ink, "#F7F3EC", 1.0)
    for fx, w in zip(c.fpc_x, (12.5, 3.5)):
        page.setDash(2, 2)
        box(x+fx, (edge+top)/2, w, edge-top, 0, orange)
        page.setDash()
    text(x+c.fpc_x[0], top+6, "24P", 7.6, orange, "center")
    text(x+c.fpc_x[1]+4, top+6, "6P", 7.6, orange)
    for loc, w in zip(c.port_dx, (14, 6)):
        line(bx+loc-w/2, top, bx+loc+w/2, top, orange, 2)
    line(30, top, 30, edge)
    for yy in (top, edge):
        line(28.5, yy, 31.5, yy)
    text(28.5, top+7, "16", 8, muted, "right")
    text(bx, by+1, tr("裸板", 'Bare PCB'), 10, ink, "center")
    text(bx, by-5, "52.43 × 23.19", 8.5, ink, "center")
    right = bx+c.PCB[0]/2
    run = x+c.W/2-right
    box(right+run/2, by, run, 13, 0, orange, "#FFF3E9")
    text(right+run/2, by-1, "USB", 9, orange, "center", "Helvetica-Bold")
    line(x+c.W/2, by-8.5, x+c.W/2, by+8.5, orange, 2)
    line(x+c.W/2, by, 104, by, orange, 1)
    for dy in (-1.2, 1.2):
        line(102, by+dy, 104, by, orange, 1)

    def step(n, y0, title, lines):
        text(113, y0, n, 10, orange, font="Helvetica-Bold")
        text(122, y0, title, 12)
        for i, phrase in enumerate(lines):
            text(113, y0-8-6.2*i, phrase, 9.3, muted)
    step("01", 235, tr("先量这把尺", 'Measure the ruler'), [
        tr("选实际大小，关闭「适合页面」。", 'Print at actual size. Turn off scaling.'),
        tr("两端相距 50 mm 才能比对。", 'Check for exactly 50 mm between the ends.')])
    line(113, 209, 163, 209, ink, 1)
    for i in range(11):
        line(113+i*5, 209, 113+i*5, 209+(4 if i%2==0 else 2), ink)
    text(168, 209, "50 mm", 10, ink, font="Helvetica-Bold")
    step("02", 193, tr("屏竖着，板横着", 'Screen above board'), [
        tr("黑线对齐玻璃，虚线框住有效显示区。", 'Align the glass. Dashes mark the active area.'),
        tr("板上两座分居正反面，图中为投影。", 'The sockets are on opposite faces of the PCB.'),
        tr("屏下沿距板上沿暂按 16 mm。", 'Start with 16 mm from glass to board.'),
        tr("若对不齐，记下实距，不要拉折排线。", 'Record differences. Never strain the cables.')])
    step("03", 151, tr("比一下插头包头", 'Check the USB plug'), [
        tr(f"板右边到壳外约 {run:.1f} mm。", f'PCB edge to outer wall is about {run:.1f} mm.'),
        tr("橙色通道按宽 13、厚 7.5 mm 试算。", 'The channel assumes a 13 × 7.5 mm plug body.'),
        tr("右侧切口名义尺寸为 17 × 10.5 mm。", 'Side opening measures 17 × 10.5 mm.'),
        tr("包头和线尾都要通过，另量插座高度。", 'Check strain relief and socket height too.')])
    box(121.5, 108, 17, 10.5, 0, orange)
    box(121.5, 108-.7, 13, 7.5, .8, ink)
    text(135, 109, tr("切口与包头截面  1∶1", 'Opening and plug    /    1:1'), 8.8)
    text(135, 103, tr("只对尺寸，不代表实际装配高度。", 'Size only. Verify mounting height separately.'), 7.8, muted)
    line(16, 84, 194, 84, ink, .8)
    with ZipFile(project) as z:
        picture = ImageReader(BytesIO(z.read("Metadata/plate_1.png")))
        page.drawImage(picture, 17*mm, 2*mm, 88*mm, 88*mm, mask="auto")
    text(59, 13, tr("切片摆放示意    /    非等比例", 'Slicer layout    /    Not to scale'), 8.3, muted, "center")
    text(113, 72, tr("只打两件，内腔朝上", 'Print two parts, cavities up'), 13)
    text(113, 62, tr("左边为有线前壳，右边为后盖。", 'Front shell on the left, rear cover on the right.'), 9)
    text(113, 55, tr("A1    /    0.4 mm 喷嘴    /    PETG", 'A1    /    0.4 mm nozzle    /    PETG'), 9)
    mins = round(seconds/60)
    text(113, 43, tr(f"约 {weight:.1f} g     ·     {mins//60} 小时 {mins%60} 分", f'Est. {weight:.1f} g     ·     {mins//60} h {mins%60} min'), 13, orange)
    text(113, 32, tr("先看首层和圆角支撑，再决定是否开打。", 'Review first layer and curved supports first.'), 9, muted)
    text(113, 25, tr("板边固定和插头承力还要按实物确定。", 'Board mounts and strain relief still need fitting.'), 9, muted)
    text(113, 13, tr("仅供冷态试装    /    未实打、未上板", 'Unpowered fit only    /    No print or board test yet'), 8.5, orange)
    page.showPage()
    page.save()
