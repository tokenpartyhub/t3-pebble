"""T3 Pebble · 可调外壳。millimetres; X right, Y up, Z from the face towards the back."""
from pathlib import Path
from dataclasses import dataclass, asdict
import json, math, sys
import cadquery as cq
import trimesh

# Importers build the straight USB prototype. Keep the original CLI defaults.
PROFILE = 'straight'
if __name__ == '__main__':
    PROFILE = sys.argv[1] if len(sys.argv) > 1 else 'return'
assert PROFILE in ('straight','loop','return')
OUT = Path(__file__).resolve().parents[1] / 'output'
if PROFILE!='return': OUT=OUT/PROFILE
small=PROFILE!='straight'
loop=PROFILE=='loop'
@dataclass
class Panel:
    w: float = 43.44
    h: float = 75.30
    t: float = 2.8
    aw: float = 40.32
    ah: float = 67.2
    top: float = 2.05  # active display edge, NOT the black mask opening
    left: float = 1.56
    gap: float = 0.35
    window_extra: float = 0.45  # each side
    y: float = 19.0

p = Panel(y=3.0 if loop else 9.2 if small else 19.0)
W,H,D = max(78,p.w+34),max(106,p.h+30) if loop else max(116,p.h+40) if small else max(140,p.h+64),27
R, wall, face, lid = 18,2.4,1.6,2.4
seam=12.5
# Battery tray is in the removable half. Protected pack incl. tabs must fit.
tray_w,tray_h,tray_d=38,47,11.5
tray_y=16 if loop else 17.5 if small else 26.5
port_y=-26.5 if small else -42.0
px=-12 if small else -9
sx,sy=(18.5,-24) if small else (0,-12)
PCB = (52.426,23.19)
# Face view. USB is on the right. In the two compact versions, the board
# turns over about X and the two connector mouths point towards the bottom.
gap_y=16.0  # adjustable target, NOT an insertion-depth specification
fpc_x=(-p.w/2+4.63+12.50/2, p.w/2-12.23-3.50/2)
port_dx=tuple((1087-i)*.0254 for i in (1193,464))
bx=sum(a-b for a,b in zip(fpc_x,port_dx))/2
by=(-38.15+PCB[1]/2 if loop else -15.2) if small else p.y-p.h/2-gap_y-PCB[1]/2
board_z=8.2 if small else 5.9
assert max(abs(bx+b-a) for a,b in zip(fpc_x,port_dx))<.2
assert abs(bx)+PCB[0]/2 < W/2-wall-.6 and by-PCB[1]/2 > -H/2+9.4
wx = p.left+(p.aw-p.w)/2
wy = p.y+(p.h-p.ah)/2-p.top
ww, wh = p.aw+2*p.window_extra, p.ah+2*p.window_extra
bosses=[(x*sign,y) for sign in (-1,1) for x,y in [(28.5,H/2-10),(23.5,-H/2+7.5)]]
badge_y = -H/2+(10.5 if small else 15)
tilt=15
s,c=math.sin(math.radians(tilt)),math.cos(math.radians(tilt))
# In the cradle's YZ cross section, d points back from the face, u goes up the panel.
pivot, floor, fit = -20,4.0,0.45
def yz(d,u):
    return (pivot+c*d+s*u, floor+s*(D-d)+c*u)
def slab(w,h,z0,z1,r=0,x=0,y=0):
    a=cq.Workplane("XY").box(w,h,z1-z0,centered=(True,True,False))
    if r: a=a.edges("|Z").fillet(r)
    return a.translate((x,y,z0))
def post(x,y,z0,z1,r):
    return cq.Workplane("XY").center(x,y).circle(r).extrude(z1-z0).translate((0,0,z0))

def front(bench=False):
    a=slab(W,H,0,seam,R).faces("<Z").edges().fillet(7.5)
    a=a.cut(slab(W-2*wall,H-2*wall,face,D+1,R-wall).faces("<Z").edges().fillet(5.1))
    a=a.cut(slab(ww,wh,-1,face+1,1.0,wx,wy))
    # Shallow inset for a separate orange inlay. Do not confuse this with a button.
    a=a.cut(slab(16.5,3.7,-1,.8,1.8,0,badge_y))
    # interrupted guides leave the whole lower edge free for both FPCs
    for side in (-1,1):
        for off in (-.32,.32):
            a=a.union(slab(1.8,11,face-.2,face+p.t+.15,.55,side*(p.w/2+p.gap+.9),p.y+off*p.h))
    a=a.union(slab(17,1.8,face-.2,face+p.t+.15,.6,0,p.y+p.h/2+p.gap+.9))
    for x,y in bosses:
        a=a.union(post(x,y,face-.3,seam,3.3)).cut(post(x,y,seam-8,D,1.03))
    # Cable plug can enter the wall. Open to the rear for fitting/removal.
    if bench: a=a.cut(slab(14,17,2,D+1,0,W/2,by))
    # Seven shallow flutes, blind so the cable corridor stays sealed and flat.
    for i in (range(-3,4) if not small else []):
        a=a.cut(slab(2.3,10,-.2,.65,1.1,4.6*i,-34))
    return a

def rear(bench=False):
    a=slab(W,H,seam,D,R).faces(">Z").edges().fillet(10)
    a=a.cut(slab(W-2*wall,H-2*wall,seam-1,D-lid,R-wall).faces(">Z").edges().fillet(7.6))
    for x,y in bosses:
        # Recess all four screw heads below the curve. M2.5 x 16 tapping screw.
        a=a.union(post(x,y,seam,D-lid+1.0,3.65))
        a=a.cut(post(x,y,seam-1,D+1,1.46)).cut(post(x,y,D-3.4,D+1,2.86))
    # Soft pack contacts a smooth, unperforated floor. No screws in its footprint.
    rim=slab(tray_w+3.2,tray_h+3.2,D-lid-tray_d,D-lid+.2,3,0,tray_y)
    rim=rim.cut(slab(tray_w,tray_h,D-lid-tray_d-1,D-lid+1,1.4,0,tray_y))
    rim=rim.cut(slab(13,6,11,D,1,-10,tray_y-tray_h/2))
    rim=rim.cut(slab(15,7,11,D,1,0,tray_y+tray_h/2))
    a=a.union(rim)
    # Speaker faces backwards. A gap in the mounting ring lets the wires out.
    ring=post(sx,sy,D-lid-2.5,D-lid+.2,12.0).cut(post(sx,sy,D-lid-3,D,10.6))
    a=a.union(ring.cut(slab(7,9,D-lid-4,D,0,sx-10,sy-6)))
    for i in range(-2,3):
        for j in range(-2,3):
            if i*i+j*j<=5:a=a.cut(post(sx+i*3.45,sy+j*3.45,D-lid-1,D+1,1.05))
    # Vent the electronics only. No sharp slots beneath the cell.
    for i in range(-3,4):
        a=a.cut(slab(2.3,9,D-lid-1,D+1,1.1,px+i*4.6,port_y))
    if not bench:
        # Generic charge-port opening in the left wall. Supplier-dependent.
        port=cq.Workplane('YZ',origin=(-W/2-3,port_y,17.6)).rect(13,7).extrude(15).edges('|X').fillet(2.8)
        a=a.cut(port)
    return a

def cradle():
    # Shoes at either side, open in the middle for removal and ventilation.
    a=slab(W+4,80,0,floor,13).faces(">Z").edges().fillet(1.6)
    shoe=[(-26,3.4),yz(-fit-4.5,10.5),yz(-fit,10.5),yz(-fit,0),yz(D+fit,0),
          yz(D+fit,31),yz(D+fit+4.4,31),(29,3.4)]
    for side in (-1,1):
        x=side*17
        a=a.union(cq.Workplane('YZ',origin=(x-7,0,0)).polyline(shoe).close().extrude(14).edges("|X").fillet(.65))
    return a

def to_desk(obj):
    # CAD front view is mirrored in Z. Reflect so X remains on the user's right.
    return (obj.mirror('XY').translate((0,H/2,0)).rotate((0,0,0),(1,0,0),90-tilt)
            .translate((0,pivot,floor+s*D)))

def wired_parts():
    """Only the two wired shells, in face-view drawing coordinates."""
    if PROFILE != 'straight':
        raise ValueError("The USB fitting pair requires the straight profile")
    return {'front-usb': front(bench=True), 'rear-closed': rear(bench=True)}


def wired_print_pose(name, part):
    if name == 'rear-closed':
        part = part.rotate((0,0,0),(1,0,0),180).translate((0,0,D))
    return part.mirror('YZ')


def export():
    assert abs(wx)+ww/2 < p.w/2-.6 and abs(wy-p.y)+wh/2 < p.h/2-.6
    out=OUT/'print'
    out.mkdir(parents=True,exist_ok=True)
    parts={'01-shell':front(),'02-cover':rear(),'03-cradle':cradle(),
           '04-inlay':slab(16,3.2,-.22,.8,1.58,0,badge_y)}
    colors=[(.93,.90,.84),(.86,.81,.73),(.13,.26,.24),(.99,.40,.12)]
    assy=cq.Assembly(name="T3 Pebble")
    mounted={}
    for (name,a),color in zip(parts.items(),colors):
        assert a.val().isValid() and len(a.solids().vals())==1, name
        in_place= a if name=='03-cradle' else to_desk(a)
        for k,b in mounted.items():
            vol=b.val().intersect(in_place.val()).Volume()
            assert vol < 1e-4,(name,k,vol)
        mounted[name]=in_place
        assy.add(in_place,name=name,color=cq.Color(*color))
        # Convert the drawing coordinates to a right-handed print model.
        if name!='03-cradle': a=a.mirror("YZ")
        if name=='02-cover':
            a=a.rotate((0,0,0),(1,0,0),180)
        a=a.translate((0,0,-a.val().BoundingBox().zmin))
        target=str(out/(name+'.stl'))
        cq.exporters.export(a,target,tolerance=.025,angularTolerance=.1)
        mesh=trimesh.load(target)
        assert mesh.is_volume and len(mesh.split())==1,name
        print(name,mesh.extents.round(2),'mm,',round(mesh.volume/1000,2),'cm³')
    assy.export(str(OUT/'pebble.step'))
    # clearance check for nominal rigid envelopes only; no claim about loaded FPC shape.
    components=dict(glass=slab(p.w,p.h,face+.2,face+.2+p.t,.3,0,p.y),
        pcb=slab(*PCB,board_z,board_z+1.2,.2,bx,by),speaker=post(sx,sy,D-lid-5,D-lid,10),
        pack=slab(34,40,D-lid-9,D-lid-1,1,0,tray_y),
        power=slab(35 if small else 38,21 if small else 22,14.3,22.3,1,px,port_y),
        usb=slab(14,13,6.4 if small else 2.8,13.6 if small else 10.3,.8,bx+PCB[0]/2+7,by))
    if not small:
        components['cable_space']=slab(39,gap_y,face+.1,14,0,0,by+PCB[1]/2+gap_y/2)
    elif not loop:
        # Keep both native tails straight. The block reserves space for a
        # separately designed double-sided turnaround PCB and its sockets.
        components['return_adapter']=slab(37,9,3.1,12.4,.6,-1.5,-48)
        components['tails']=slab(36,15.05,2.0,5.2,0,-1.5,-35.975)
        components['jumpers']=slab(35,16.65,6.0,12.4,0,-1.5,-35.175)
    else:
        # Space envelope only. Not a validation of the bend or component zones.
        components['cable_space']=slab(39,9.0,2.5,13.8,0,0,-42.7)
    check=cq.Assembly(name="Clearances")
    for name,a in parts.items():
        check.add(to_desk(a) if name!='03-cradle' else a,name=name,color=cq.Color(.6,.6,.6,.23))
    for name,a in components.items():
        obj=to_desk(a)
        for k,b in mounted.items():
            vol=b.val().intersect(obj.val()).Volume()
            assert vol<1e-4,(k,name,vol)
        mounted[name]=obj
        check.add(obj,name=name,color=cq.Color(.96,.53,.12,.29) if name=='cable_space' else cq.Color(.13,.4,.36))
    check.export(str(OUT/'clearances.step'))
    alt=OUT/'wired-test'
    if not small:alt.mkdir(parents=True,exist_ok=True)
    for name,part in ({} if small else wired_parts()).items():
        a=wired_print_pose(name,part)
        assert a.val().isValid() and len(a.solids().vals())==1
        target=str(alt/(name+'.stl'))
        cq.exporters.export(a,target,tolerance=.025,angularTolerance=.1)
        mesh=trimesh.load(target)
        assert mesh.is_volume and len(mesh.split())==1
    (OUT/'dimensions.json').write_text(json.dumps(dict(panel=asdict(p),shell=[W,H,D],
        window=[round(ww,2),round(wh,2)],center=[round(wx,2),round(wy,2)],pcb=PCB,
        pcb_center=[round(bx,4),round(by,4)],fpc_x=[round(n,3) for n in fpc_x],gap_y=None if small else gap_y,profile=PROFILE,speaker_xy=[sx,sy],power_xy=[px,port_y],
        port_x=[round(bx+n,4) for n in port_dx],tilt=tilt,tray=[tray_w,tray_h,tray_d],tray_y=tray_y),indent=2)+'\n')
if __name__=='__main__': export()
