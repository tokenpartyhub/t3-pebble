"""A4 full-size fit check. Run after pebble.py. Use a SC TrueType font."""
from pathlib import Path
import json,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
root=Path(__file__).resolve().parents[1]/'output'
g=json.loads((root/'straight/dimensions.json').read_text())
p=g['panel']
pdfmetrics.registerFont(TTFont('noto',os.environ['PEBBLE_FONT']))
out=root/'pdf';out.mkdir(exist_ok=True)
def generate(english=False):
    def tr(zh,en):
        return en if english else zh
    filename='fit.en.pdf' if english else 'fit.pdf'
    c=Canvas(str(out/filename),pagesize=(210*mm,297*mm),invariant=True)
    c.setTitle(tr('T3 Pebble  |  触屏、双排线与电池试装纸样', 'T3 Pebble  |  Display, flex and battery fit templates'))
    green='#14413D';orange='#BD491E';linecolor='#406A65'
    def txt(x,y,s,pt=9,color=green,align='left'):
        c.setFillColor(color);c.setFont('noto',pt)
        (c.drawCentredString if align=='center' else c.drawString)(x*mm,y*mm,s)
    def line(x,y,X,Y,col=linecolor,sz=.65):
        c.setStrokeColor(col);c.setLineWidth(sz);c.line(x*mm,y*mm,X*mm,Y*mm)
    def box(x,y,w,h,r=0,col=green,fill=None):
        c.setLineWidth(.65);c.setStrokeColor(col)
        if fill:c.setFillColor(fill)
        c.roundRect((x-w/2)*mm,(y-h/2)*mm,w*mm,h*mm,r*mm,stroke=1,fill=int(bool(fill)))
    def point(x,y,r,col):
        c.setStrokeColor(col);c.circle(x*mm,y*mm,r*mm,stroke=1,fill=0)
    def foot():
        line(16,41,194,41)
        txt(16,32,tr('50 mm 校准标尺', '50 mm scale'),9)
        line(16,22,66,22,green,1)
        for i in range(11):line(16+5*i,22,16+5*i,22+(5 if i%2==0 else 2.5),green)
        txt(111,22,tr('尺寸单位  mm   /   试装用，非定型加工图', 'All dimensions in mm    /    For fit checks only'),8,orange)
        c.showPage()
    for v,name,page in [('', tr('转接版  116 mm', 'Adapter  116 mm'),'01'),('loop',tr('回弯验证版  106 mm', 'Loop check  106 mm'),'02')]:
        q=json.loads((root/v/'dimensions.json').read_text())
        W,H,D=q['shell'];X=151;x=58;y=173;p=q['panel']
        txt(16,278,'T3 Pebble    /    '+name,17)
        txt(158,279,'P E B B L E    •    '+page,10,orange)
        txt(16,266,tr('A4 纵向，按实际大小打印，关闭适合页面。先量标尺，再将屏幕和主板分别放在两图上。', 'A4 portrait at actual size. Disable scaling. Measure the ruler, then check the screen and board separately.'),9.2)
        line(16,259,194,259)
        txt(19,248,tr('前层   /   屏幕与排线', 'Front   /   Display and flex cables'),11);txt(112,248,tr('后层   /   主板与电源', 'Rear   /   Board and power'),11)
        for cx in (x,X):
            box(cx,y,W,H,18)
            for sign in (1,-1):
                for xx,yy in [(28.5,H/2-10),(23.5,7.5-H/2)]:point(cx+xx*sign,y+yy,3.3,linecolor)
        box(x,y+p['y'],p['w'],p['h'],.4)
        box(x,y+q['center'][1],*q['window'],1,orange)
        box(x,y+q['center'][1],p['aw'],p['ah'],0,linecolor)
        txt(x,y+12,'D310T9362V1',10,green,'center')
        txt(x,y+3,'43.44 × 75.30',9,green,'center')
        txt(x,y-6,tr('橙线为壳体开窗', 'Orange = opening'),8,orange,'center')
        edge=y+p['y']-p['h']/2
        if not v:
            box(x-1.5,y-48,37,9,.7,linecolor,'#E1F0ED')
            txt(x+22,y-43,tr('转接区', 'Adapter'),7)
        for i,(w,l,col) in enumerate([(12.5,19.68,orange),(3.5,22.18,linecolor)]):
            fx=x+q['fpc_x'][i]
            c.setDash(2,2);box(fx,edge-l/2,w,l,0,col);c.setDash()
            h=3 if i else 5
            box(fx,edge-l+h/2,w,h,0,col,'#EDD4AC')
        txt(x-22,edge-6,'24P',8,orange,'center');txt(x+17,edge-6,'6P',8,green,'center')
        # View through the front. PCB and the two rear modules are at different depths.
        box(X,y+q['tray_y'],38,47,1.4)
        box(X,y+q['tray_y'],34,40,1,orange,'#FDEEDF')
        txt(X,y+q['tray_y']+4,'803440',12,orange,'center')
        txt(X,y+q['tray_y']-4,'34 × 40 × 8',9,green,'center')
        px,py=q['power_xy'];sx,sy=q['speaker_xy']
        box(X+px,y+py,35,21,1,linecolor,'#E2F1ED')
        txt(X+px,y+py+3,tr('电源板预留', 'Power space'),8,green,'center')
        point(X+sx,y+sy,10,linecolor);txt(X+sx+4.5,y+sy+1,tr('声', 'SP'),8,green,'center')
        bx,by=q['pcb_center'];bw,bh=q['pcb']
        c.setDash(3,2);box(X+bx,y+by,bw,bh,.3,orange);c.setDash()
        txt(X-1,y-44,tr('橙色虚线为主板投影', 'Dashed line = PCB'),8,orange,'center')
        for i,loc in enumerate(q['port_x']):line(X+loc-2,y+by-bh/2,X+loc+2,y+by-bh/2,orange,2)
        txt(16,101,tr('先用纸样验证，勿用真排线试折', 'Use a paper strip only. Never bend a real cable to this drawing.') if v else tr('原排线平铺，另加转接板', 'Keep both cables flat and use a separate adapter.'),12)
        details=[tr('24P 末端约 5 mm 有补强。6P 末端约 3 mm，靠中段还标有元件区。虚线为展开长度。', 'The 24P and 6P tips have about 5 and 3 mm of stiffener. The 6P also carries parts. Dashes show flat lengths.'),
                 tr('假定回弯半径 2.5 mm、尾尖比玻璃下沿低 1.1 mm，6P 弯曲段将落在距根部 7.7 至 15.6 mm 处。', 'At an assumed 2.5 mm radius and a tip 1.1 mm below the glass, the 6P bend spans 7.7–15.6 mm from its root.'),
                 tr('此弯曲段与图示元件区重合。半径只用于分析，不能按此折线装机。请用纸条模拟。', 'This overlaps the estimated component area. The radius is for analysis only. Simulate it with a paper strip.'),
                 tr('这版用于比较手感和空间。没有屏厂弯折图或实际可用弯曲区的确认，不装原屏。', 'Use this shell for grip tests. Verify the permitted flex zones with the display supplier before fitting a screen.')] if v else [
                 tr('前层 24P 和 6P 尾长分别为 19.68 和 22.18 mm，虚线为尾端投影。转接区预留 37 × 9 × 9.3 mm。', '24P and 6P tails measure 19.68 and 22.18 mm. Dashes show the tips. Adapter space is 37 × 9 × 9.3 mm.'),
                 tr('主板翻到屏幕后，两个插座朝下，USB 朝右。转接板要核对接点方向和引脚，另行验证 MIPI 信号。', 'Behind the screen, sockets face down and USB faces right. Check contacts, pinout and MIPI signals.'),
                 tr('电池仓 38 × 47 × 11.5 mm。保护板、封边与软引线须一起量。电源板预留 35 × 21 × 8 mm。', 'Tray 38 × 47 × 11.5 mm. Include protection, seals and leads. Power board space is 35 × 21 × 8 mm.'),
                 tr('后层均以从正面透视的方向标注。电池与电源板在主板后面。未验证插头、元件、线材及热间隙。', 'Front view. Battery and power sit behind the PCB. Plugs, parts, wiring and thermal clearance need testing.')]
        for j,t in enumerate(details):txt(16,90-j*10,t,8.8)
        txt(16,48,tr('所有尺寸均为毫米。右图仅供分层核验，不能当接线图。', 'Dimensions in mm. The right view shows layers only. Do not use it for wiring.'),8,orange)
        foot()
    p=g['panel']
    txt(16,278,tr('T3 Pebble    /    直排试装版  140 mm', 'T3 Pebble    /    Straight fit  140 mm'),18)
    txt(158,279,'P E B B L E    •    03',10,orange)
    txt(16,267,tr('A4 纵向，选择实际大小或 100% 打印。关闭适合页面，先量下方标尺。', 'Print portrait on A4 at 100%. Disable scaling. Check the ruler below first.'),10)
    line(16,261,194,261)
    txt(16,251,tr('01   屏幕与主板', '01   Display and board'),11);txt(108,251,tr('02   电池与电源板', '02   Battery and power'),11)
    txt(16,244,tr('正面看，先断电。屏幕在上，USB 朝右。', 'Power off. Screen up, USB to the right.'),8)
    txt(108,244,tr('与左图同向，透视后盖内部。', 'Front view through the rear cover.'),8)
    W,H,D=g['shell'];x=55;y=165;X=149
    for cx in (x,X):
        box(cx,y,W,H,18)
        for sign in (1,-1):
            for a,b in [(28.5,60),(23.5,-62.5)]: point(cx+a*sign,y+b,3.35,linecolor)
    box(x,y+p['y'],p['w'],p['h'],.35)
    box(x,y+g['center'][1],*g['window'],1,orange)
    box(x,y+g['center'][1],p['aw'],p['ah'],0,linecolor)
    txt(x,191,'D310T9362V1',11,green,'center')
    txt(x,182,tr('外形  43.44 × 75.30', 'Glass  43.44 × 75.30'),8,green,'center')
    txt(x,175,tr('显示  40.32 × 67.20', 'Active  40.32 × 67.20'),8,green,'center')
    txt(x,168,tr('橙线为壳体开窗', 'Orange = opening'),8,orange,'center')
    bx,by=g['pcb_center'];bw,bh=g['pcb'];edge=y+by+bh/2
    box(x+bx,y+by,bw,bh,.45,green,'#E9F2EE')
    top=y+p['y']-p['h']/2
    for i,(w,l,color) in enumerate([(12.5,19.68,orange),(3.5,22.18,linecolor)]):
        fx=x+g['fpc_x'][i]
        c.setDash(2,2);box(fx,top-l/2,w,l,0,color);c.setDash()
        line(fx,top,fx,edge-4,color,.6)
        box(x+g['port_x'][i],edge-2.4,14 if not i else 6,3.8,.2,color)
    txt(x-21,137,'24P',8,orange,'center');txt(x+15,137,'6P',8,green,'center')
    txt(x+bx,116,'52.43 × 23.19',8,green,'center')
    box(x+bx+bw/2+7,y+by,14,13,1,linecolor)
    txt(x+bx+bw/2+7,y+by-1,'USB',8,green,'center')
    tray=g['tray'];ty=y+g['tray_y']
    box(X,ty,*tray[:2],1.4,green)
    box(X,ty,34,40,1,orange,'#FFF4E7')
    txt(X,ty+3,'803440',12,orange,'center');txt(X,ty-4,'34 × 40 × 8',8,green,'center')
    txt(X,ty-13,tr('电池仓  38 × 47 × 11.5', 'Tray  38 × 47 × 11.5'),8,green,'center')
    point(X,y-12,10,green);txt(X,y-13,tr('喇叭', 'Speaker'),8,green,'center')
    box(X-9,y-42,38,22,1,green,'#E9F2EE')
    txt(X-9,y-41,tr('电源板预留', 'Power space'),8,green,'center');txt(X-9,y-46,'38 × 22 × 8',8,green,'center')
    txt(16,86,tr('03   装配前逐项核对', '03   Before assembly'),11)
    for j,t in enumerate([tr('24P 显示尾长 19.68，6P 触摸尾长 22.18。虚线只标尾端投影，实物有补强片与元件区。', 'Display tail 19.68 mm, touch tail 22.18 mm. Dashes show tips only. Allow for stiffeners and components.'),
        tr('板边到屏下沿先按 16 mm 试摆。两插座分居正反面，不压折、不拉扯，锁扣应能自然闭合。', 'Start with a 16 mm gap. The sockets are on opposite faces. Latches must close without force or tension.'),
        tr('电池外形须包含保护板、封边与出线。确认绝缘、无挤压，电芯不接触螺钉、锐边和热源。', 'Measure protection, seals and leads. Insulate the pack. Avoid pressure, screws, sharp edges and heat.'),
        tr('此页只核对几何，不能确认引脚顺序、电池极性和充放电能力。电源板框为预留空间。', 'Geometry only. Check pinout, polarity and cell ratings separately. The power board outline reserves space.')]):
        box(18,76-8*j,3,3,.4,linecolor)
        txt(23,75-8*j,t,8.7)
    line(16,41,194,41)
    txt(16,32,tr('50 mm 校准标尺', '50 mm scale'),9)
    line(16,22,66,22,green,1)
    for i in range(11):line(16+5*i,22,16+5*i,22+(5 if i%2==0 else 2.5),green)
    txt(111,22,tr('尺寸单位  mm   /   试装用，非定型加工图', 'All dimensions in mm    /    For fit checks only'),8,orange)
    c.showPage();c.save()

if __name__=='__main__':
    generate()
    generate(english=True)
