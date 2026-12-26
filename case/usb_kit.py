"""Create a local two-part A1 project. Re-slice it offline, never send a job."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from usb_p0 import ROOT, PACKAGE, geometry, require
from usb_sheet import sheet

APP = Path("/Applications/BambuStudio.app/Contents")
PROFILES = APP / "Resources/profiles/BBL"
KIT = ROOT / "hardware/first-print"
PROJECT = PACKAGE / "Pebble-A1-PETG.3mf"
STLS = ["front-usb.stl", "rear-closed.stl"]


def profile(kind, name):
    """The Mac app ships inherited JSON and separate machine G-code templates."""
    values = json.loads((PROFILES / kind / (name + ".json")).read_text())
    parent = values.pop("inherits", None)
    result = profile(kind, parent) if parent else {}
    for part in values.pop("include", []):
        result.update(profile(kind, part))
    return result | values


def make_plate(work):
    def save(kind, name, **options):
        data = profile(kind, name)
        for k in ("description", "compatible_printers_condition", "compatible_prints",
                  "compatible_prints_condition"):
            data.pop(k, None)
        (work / f"{kind}.json").write_text(json.dumps(data | options))

    machine = "Bambu Lab A1 0.4 nozzle"
    process = "0.20mm Standard @BBL A1"
    filament = "Generic PETG @BBL A1"
    save("machine", machine, printer_settings_id=machine, curr_bed_type="Textured PEI Plate")
    save("process", process, print_settings_id=process, wall_loops="3", enable_support="1",
         support_type="normal(auto)", support_on_build_plate_only="1",
         support_threshold_angle="35", enable_prime_tower="0", support_top_z_distance="0.2")
    save("filament", filament, filament_settings_id=[filament], filament_colour=["#F2E9D7"])

    def studio(*args):
        subprocess.run([APP / "MacOS/BambuStudio", "--datadir", work / "data",
                        "--orient", "0", "--outputdir", work, *args], cwd=work, check=True,
                       timeout=180)

    (work / "data").mkdir()
    studio("--load-settings", "machine.json;process.json", "--load-filaments", "filament.json",
           "--arrange", "1", "--export-3mf", PROJECT.name,
           *(PACKAGE / "STL" / name for name in STLS))
    plate = work / PROJECT.name
    with ZipFile(plate) as project:
        require(not any(".gcode" in n for n in project.namelist()), "Must ship an editable project")
        model = ET.fromstring(project.read("Metadata/model_settings.config"))
        parts = model.findall("object/part")
        require(len(parts) == 2 and all(p.get("subtype") == "normal_part" for p in parts),
                "Unexpected plate content")
        for part in parts:
            stats = part.find("mesh_stat")
            require(all(int(v) == 0 for k, v in stats.items() if k != "face_count"),
                    "Slicer required mesh repair")

    # Re-open without any external profiles or automatic re-orientation/arrangement.
    studio("--arrange", "0", "--slice", "0", "--export-3mf", "verified.3mf", plate)
    result = json.loads((work / "result.json").read_text())
    require(result["return_code"] == 0 and len(result["sliced_plates"]) == 1, "Plate failed")
    sliced, = result["sliced_plates"]
    objects = sliced["objects"]
    require(sorted(p["name"] for p in objects) == STLS and not sliced["warning_message"],
            "Expected both USB parts on one plate without placement warnings")
    a, b = sorted((p["bbox"] for p in objects), key=lambda b: b["x"])
    require(a["x"] + a["width"] < b["x"], "Parts overlap")
    for box in (a, b):
        require(abs(box["z"]) < 1e-4 and 0 <= box["x"] <= 256 - box["width"]
                and 0 <= box["y"] <= 256 - box["depth"], "Part outside bed")
    gcode = (work / "plate_1.gcode").read_text()
    checks = {"printer_settings_id": machine, "filament_type": "PETG", "nozzle_diameter": "0.4",
              "curr_bed_type": "Textured PEI Plate", "layer_height": "0.2", "wall_loops": "3",
              "sparse_infill_density": "15%", "enable_support": "1", "support_type": "normal(auto)",
              "support_on_build_plate_only": "1", "support_threshold_angle": "35"}
    for key, value in checks.items():
        require(f"; {key} = {value}\n" in gcode, f"Unexpected sliced {key}")
    with ZipFile(work / "verified.3mf") as package:
        info = ET.fromstring(package.read("Metadata/slice_info.config")).find("plate")
        warnings = sorted({node.get("msg") for node in info.findall("warning")})
        require(set(warnings) <= {"not_support_traditional_timelapse"}, str(warnings))
        require(info.find("filament").get("used_for_support") == "true", "No supports")
    data = {"slicer": gcode.splitlines()[1].lstrip("; "), "settings": checks,
            "seconds": round(sliced["total_predication"]),
            "grams": round(sliced["filaments"][0]["total_used_g"], 2),
            "meters": float(info.find("filament").get("used_m")),
            "layers": int(re.search(r"total layer number: (\d+)", gcode)[1]),
            "warnings": warnings, "sliced": True, "printed": False, "board_tested": False,
            "objects_mm": {o["name"]: {k: round(v, 3) for k, v in o["bbox"].items()}
                           for o in objects}}
    print(json.dumps(data, indent=2))
    (PACKAGE / "slice.json").write_text(json.dumps(data, indent=2) + "\n")
    shutil.copyfile(plate, PROJECT)
    return data


def build():
    require(Path(os.environ["PEBBLE_FONT"]).is_file(), "Set PEBBLE_FONT to a CJK TTF")
    geometry()
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as temp:
        report = make_plate(Path(temp))
    pdf = ROOT / "output/pdf/USB-P0-fit.pdf"
    pdf.parent.mkdir(exist_ok=True)
    sheet(PROJECT, pdf, report["grams"], report["seconds"])
    shutil.copyfile(pdf, PACKAGE / pdf.name)
    bundle()


def bundle():
    """Package the verified plate and notices without needing to re-slice."""
    report = json.loads((PACKAGE / "slice.json").read_text())
    sheet(PROJECT, PACKAGE / "USB-P0-fit.en.pdf", report["grams"], report["seconds"], english=True)
    for name in ("README.md", "README.en.md"):
        shutil.copyfile(KIT / name, PACKAGE / name)
    shutil.copyfile(ROOT / "LICENSE", PACKAGE / "LICENSE")
    shutil.copyfile(ROOT / "case/LICENSE", PACKAGE / "CERN-OHL-P-2.0.txt")
    shutil.copyfile(ROOT / "case/NOTICE", PACKAGE / "NOTICE")
    shutil.copyfile(ROOT / "system/probe.sh", PACKAGE / "probe.sh")
    # Never package temporary G-code, other profiles, fixtures or component envelopes.
    files = ["README.md", "README.en.md", "USB-P0-fit.en.pdf", "LICENSE", "CERN-OHL-P-2.0.txt", "NOTICE",
             "USB-P0-fit.pdf", PROJECT.name, "slice.json", "geometry.json", "probe.sh",
             "STL/front-usb.stl", "STL/rear-closed.stl", "STEP/assembled.step",
             "STEP/front-usb.step", "STEP/rear-closed.step"]
    sums = "".join(f"{hashlib.sha256((PACKAGE / f).read_bytes()).hexdigest()}  {f}\n"
                   for f in files)
    (PACKAGE / "SHA256SUMS").write_text(sums)
    with ZipFile(KIT / (PACKAGE.name + ".zip"), "w", compression=ZIP_DEFLATED) as z:
        for f in files + ["SHA256SUMS"]:
            z.write(PACKAGE / f, PACKAGE.name + "/" + f)


if __name__ == "__main__":
    build()
