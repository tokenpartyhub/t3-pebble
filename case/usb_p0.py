"""Build the wired pair only. Run with the same dependencies as pebble.py."""
from itertools import combinations
import json
from pathlib import Path

import cadquery as cq
import trimesh

import pebble as c


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "output/Pebble-USB-P0"


def require(value, message):
    if not value:
        raise ValueError(message)


def nominal_parts():
    """Measurement gauges in drawing coordinates, never added to print/CAD files."""
    p = c.p
    edge = c.bx + c.PCB[0] / 2
    reach = c.W / 2 - edge + 4  # carry the plug through the entire wall
    return {
        "glass": c.slab(p.w, p.h, c.face + .2, c.face + .2 + p.t, .3, 0, p.y),
        "bare_pcb": c.slab(*c.PCB, c.board_z, c.board_z + 1.2, .2, c.bx, c.by),
        "tails_zone": c.slab(39, c.gap_y, c.face + .1, 14, 0, 0,
                             c.by + c.PCB[1] / 2 + c.gap_y / 2),
        "plug_sweep": c.slab(reach, 13, 2.8, 10.3, 0, edge + reach / 2, c.by),
        "visible_pixels": c.slab(p.aw, p.ah, -1, c.face + .2, 0, c.wx, c.wy),
    }


def geometry():
    parts = c.wired_parts()
    gauges = nominal_parts()
    stats = {}
    for (a, obj), (b, other) in combinations({**parts, **gauges}.items(), 2):
        overlap = obj.val().intersect(other.val()).Volume()
        require(overlap < 1e-4, f"{a} / {b}: {overlap} mm3 interference")
        if a in parts and b in gauges:
            stats[f"{a}_to_{b}"] = round(obj.val().distance(other.val()), 4)

    for folder in ("STL", "STEP"):
        (PACKAGE / folder).mkdir(parents=True, exist_ok=True)
    pair = cq.Assembly(name="Pebble-USB-P0")
    volumes = {}
    for name, part in parts.items():
        solid = part.val()
        require(solid.isValid() and len(solid.Solids()) == 1, name)
        # Assembly looks at the screen from +Z. PCB USB exits toward +X.
        mounted = part.mirror("XY").translate((0, 0, c.D))
        pair.add(mounted, name=name)
        posed = c.wired_print_pose(name, part)
        for ext, folder in (("step", "STEP"), ("stl", "STL")):
            cq.exporters.export(posed, str(PACKAGE / folder / f"{name}.{ext}"),
                                tolerance=.025, angularTolerance=.1)
        # Check the files after conversion, including USB handedness and zero Z.
        step = cq.importers.importStep(str(PACKAGE / "STEP" / f"{name}.step")).val()
        require(step.isValid() and len(step.Solids()) == 1, f"STEP {name}")
        mesh = trimesh.load(PACKAGE / "STL" / f"{name}.stl")
        require(mesh.is_volume and mesh.is_watertight and mesh.is_winding_consistent
                and len(mesh.split(only_watertight=False)) == 1, f"STL {name}")
        require(abs(mesh.bounds[0, 2]) < 1e-5, f"{name} above bed")
        require(abs(mesh.volume / solid.Volume() - 1) < .001, f"{name} STL volume")
        require(abs(step.Volume() / solid.Volume() - 1) < 1e-5, f"{name} STEP volume")
        if name == "front-usb":
            require(step.intersect(gauges["plug_sweep"].mirror("YZ").val()).Volume()
                    < 1e-4, "USB corridor reversed or obstructed")
        volumes[name] = round(solid.Volume(), 4)
        print(name, mesh.extents.round(2), "mm", volumes[name], "mm3")

    target = PACKAGE / "STEP" / "assembled.step"
    pair.export(str(target))
    joined = cq.importers.importStep(str(target)).val()
    require(joined.isValid() and len(joined.Solids()) == 2, "Assembly solid count")
    require(abs(joined.Volume() - sum(volumes.values())) < .01, "Assembly volume")
    box = joined.BoundingBox()
    require(all(abs(u - v) < .001 for u, v in
                zip((box.xlen, box.ylen, box.zlen), (c.W, c.H, c.D))), "Assembly size")
    require(joined.intersect(gauges["plug_sweep"].mirror("XY")
                             .translate((0, 0, c.D)).val()).Volume() < 1e-4,
            "USB obstructed in STEP assembly")
    report = {"profile": "straight/wired-test", "body_mm": [c.W, c.H, c.D],
              "window_mm": [round(c.ww, 3), round(c.wh, 3)], "board_center_mm": [round(c.bx, 4), c.by],
              "pcb_right_edge_to_outer_wall_mm": round(c.W/2-c.bx-c.PCB[0]/2, 4),
              "solid_volume_mm3": volumes, "nominal_minimum_distance_mm": stats}
    (PACKAGE / "geometry.json").write_text(json.dumps(report, indent=2) + "\n")
    print(stats)


if __name__ == "__main__":
    geometry()
