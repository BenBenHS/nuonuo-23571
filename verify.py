"""Blender 4.5 | compare evaluated geometry, in metres. See README.md.
Usage after -- : base | moved | make [optional unique report filename.json]
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys
import bpy

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(args) not in (1, 2) or args[0] not in {"base", "moved", "make"}:
    raise ValueError("Expected -- base|moved|make [new-report.json]")
mode = args[0]
report = Path(args[1]) if len(args) == 2 else None
if report and (report.name != str(report) or report.suffix != ".json" or report.exists()):
    raise ValueError("Supply an unused local .json name")
s = bpy.context.scene
objects = s.objects
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
tol = 0.0005
expected_x = 2.345 if mode == "moved" else 1.105
errors = []
result = {"mode": mode, "blender": bpy.app.version_string, "tolerance_m": tol,
          "expected_x_m": expected_x, "errors": errors}


def require(ok, description):
    if not ok:
        errors.append(description)


def near(label, value, target):
    if abs(value - target) > tol:
        errors.append(f"{label} {value:.6f}, expected {target:.6f}")


def same(label, values, targets):
    for axis, a, b in zip("xyz", values, targets):
        near(label + "." + axis, a, b)


def geometry(name, split=False):
    """Collect real world vertices and optional connected components after modifiers."""
    src = objects[name]
    require(src.visible_get() and not src.hide_render, name + " hidden")
    ob = src.evaluated_get(dg)
    data = ob.to_mesh()
    try:
        points = [ob.matrix_world @ v.co for v in data.vertices]
        if not points or not data.polygons:
            raise ValueError(name + " empty mesh")
        if not split:
            return points
        parents = list(range(len(points)))

        def find(a):
            while parents[a] != a:
                parents[a] = parents[parents[a]]
                a = parents[a]
            return a

        for edge in data.edges:
            i, j = edge.vertices
            parents[find(i)] = find(j)
        groups = defaultdict(list)
        for i, pt in enumerate(points):
            groups[find(i)].append(pt)
        return sorted(groups.values(), key=lambda part: min(pt.x for pt in part))
    finally:
        ob.to_mesh_clear()


def limits(pts):
    return [[round(fn(v[i] for v in pts), 7) for i in range(3)] for fn in (min, max)]


def fixed(name, low, high):
    a, b = limits(geometry(name))
    same(name + ".min", a, low)
    same(name + ".max", b, high)
    return [a, b]


def inspect():
    result["inventory"] = {
        "objects": len(objects), "object_types": dict(Counter(o.type for o in objects)),
        "collections": len(bpy.data.collections), "materials": len(bpy.data.materials),
        "modifiers": dict(Counter(m.type for o in objects for m in o.modifiers)),
        "constraints": dict(Counter(c.type for o in objects for c in o.constraints)),
        "external_paths": len(list(bpy.utils.blend_paths())),
        "libraries": len(bpy.data.libraries), "images": len(bpy.data.images),
        "texts": len(bpy.data.texts), "actions": len(bpy.data.actions),
    }
    require(not list(bpy.utils.blend_paths()) and not bpy.data.libraries, "external dependency")
    require(s.render.filepath.startswith("//"), "output path is not relative")
    require(s.unit_settings.system == "METRIC", "units must be metric")
    near("unit scale", s.unit_settings.scale_length, 1.0)
    for name in ("01 Room", "02 Window", "03 Tea", "04 Library", "05 Plan"):
        require(objects[name].type == "CAMERA", name + " absent")
    ctrl = objects["Screen_CTRL"]
    require(ctrl.parent is None, "controller must be world-aligned")
    result["raw_x_m"] = round(ctrl.location.x, 6)
    same("input", ctrl.location, (expected_x, 2.873, .85))
    evaluated = ctrl.evaluated_get(dg).matrix_world.translation
    result["evaluated_x_m"] = round(evaluated.x, 6)
    same("evaluated", evaluated, (expected_x, 2.873, .85))
    stops = [c for c in ctrl.constraints if c.type == "LIMIT_LOCATION"]
    require(len(stops) == 1, "expected one Limit Location")
    for c in stops:
        require(not c.mute and c.is_valid and c.owner_space == "WORLD" and
                c.use_transform_limit and abs(c.influence - 1) < 1e-6, "limit inactive or changed")
        for ax, lo, hi in (("x", 1.105, 2.345), ("y", 2.873, 2.873), ("z", .85, .85)):
            for side, value in (("min", lo), ("max", hi)):
                key = side + "_" + ax
                require(getattr(c, "use_" + key), key + " disabled")
                near(key, getattr(c, key), value)
    for name in ("Screen_back", "Screen_grip", "Screen_blade"):
        require(objects[name].parent == ctrl, name + " detached")
    x = expected_x
    result["back_m"] = fixed("Screen_back", (x, 2.871, .85), (x + 1.25, 2.895, 2.88))
    result["grip_m"] = fixed("Screen_grip", (x + 1.163, 2.792, 1.733), (x + 1.187, 2.816, 2.059))
    arrays = [m for m in objects["Screen_blade"].modifiers if m.type == "ARRAY"]
    require(len(arrays) == 1, "missing or duplicate Array")
    for a in arrays:
        require(a.show_viewport and a.show_render and a.count == 25 and a.fit_type == "FIXED_COUNT"
                and a.use_constant_offset and not a.use_relative_offset and not a.use_object_offset,
                "Array settings changed")
        same("pitch", a.constant_offset_displace, (.05, 0, 0))
    parts = geometry("Screen_blade", split=True)
    require(len(parts) == 25, f"evaluated blade count {len(parts)}")
    result["blade_count"] = len(parts)
    result["blade_intervals_x_m"] = []
    bad = []
    for i, part in enumerate(parts):
        a, b = limits(part)
        result["blade_intervals_x_m"].append([a[0], b[0]])
        left = x + i * .05 + .002
        target = [left, 2.847, .853, left + .046, 2.873, 2.877]
        if any(abs(observed - goal) > tol for observed, goal in zip(a + b, target)):
            bad.append(i + 1)
    require(not bad, "unexpected blade bounds at " + str(bad))
    fixed("Guide", (1.08, 2.864, .84), (3.62, 2.882, .856))
    fixed("Guide.001", (1.08, 2.864, 2.872), (3.62, 2.882, 2.888))
    fixed("Fixed shelf", (1.095, 2.952, 1.256), (3.605, 3.308, 1.286))
    geo = {n: limits(geometry(n)) for n in (
        "North | plaster", "South | passage", "West | pier", "East | return", "Ceiling",
        "Plank", "Nose", "Nose.001", "Down seat", "Down seat.001", "Down seat.002",
        "Bullnose", "Toe kick", "Wool pile", "Iron weight", "Book board", "Field vase")}
    result["reference_bounds_m"] = geo
    same("room", (geo["East | return"][0][0] - geo["West | pier"][1][0],
                  geo["North | plaster"][0][1] - geo["South | passage"][1][1],
                  geo["Ceiling"][0][2] - geo["Plank"][1][2]), (7.30, 7.30, 3.42))
    near("first step", geo["Nose"][1][2], .155)
    near("second step", geo["Nose.001"][1][2], .31)
    near("going", geo["Nose"][1][1] - geo["Nose.001"][1][1], .34)
    for name in ("Toe kick", "Iron weight", "Turned foot", "Turned foot.001", "Turned foot.002",
                 "Glide", "Glide.001", "Glide.002", "Glide.003"):
        near(name + " support", limits(geometry(name))[0][2], geo["Wool pile"][1][2])
    for name in ("Book board", "Field vase"):
        near(name + " support", geo[name][0][2], geo["Bullnose"][1][2])
    result["seat_table_y_gap_m"] = round(min(geo[n][0][1] for n in geo if n.startswith("Down seat"))
                                          - geo["Bullnose"][1][1], 6)


try:
    inspect()
    if not errors and mode == "make":
        out = Path("Moved.blend").resolve()
        if out.exists() or out == Path(bpy.data.filepath).resolve():
            raise FileExistsError("Moved.blend already exists")
        objects["Screen_CTRL"].location.x = 2.345
        bpy.context.view_layer.update()
        status = bpy.ops.wm.save_as_mainfile(filepath=str(out), copy=True,
                                            compress=False, relative_remap=False)
        require("FINISHED" in status and out.is_file(), "copy failed")
except Exception as exc:
    errors.append(type(exc).__name__ + ": " + str(exc))
result["status"] = "FAIL" if errors else "PASS"
summary = json.dumps(result, ensure_ascii=False, indent=2)
if report:
    with report.open("x", encoding="utf-8") as f:
        f.write(summary + "\n")
print(summary, flush=True)
if errors:
    raise RuntimeError("FAIL | " + " | ".join(errors))
print("PASS | " + mode, flush=True)

