"""Blender (background): put the CARAPACE shells on the rigged Dropbear so they move with the animation.

usage: blender -b <any scene that holds the rigged robot>.blend --python tools/bl_bind_rig.py -- <spec.json>

spec: {"manifest": out/manifest.json, "shells": dir of <id>.ply (CAD rest frame, metres), "fit": data/rig_fit.json,
       "colorway": "bone" | "obsidian",  "hardware": "dark" (default) | "keep",
       "save_blend": path (optional; never the source file),
       "render": {"out": dir, "frames": [first, last], "step": 1, "camera": name (optional), "res": [w, h],
                  "engine": "BLENDER_EEVEE", "samples": 6, "light": true (no shadows, no GI: the safe mode on this laptop), "pause": seconds between frames, "hide": [object names],
                  "find_missing": dir to search for missing textures} (optional)}

Each shell is parented to the bone that carries the hardware it mounts on (tools/fit_rig.py found the bone and where
the CAD body sits in the rig's rest pose).  For a bone parent Blender computes
    world = rig.matrix_world @ pose_bone.matrix @ Translation(0, bone.length, 0) @ parent_inverse
so with the shell's mesh left in CAD coordinates, parent_inverse = inverse(bone_rest @ Translation) @ inverse(rig_world
at fit time) @ [R t] puts it exactly on the hardware in every pose.  Nothing in the rig is changed, except that the old
cosmetic skins and the carry handle, which the shells replace, are hidden.
"""
import bpy, sys, json, os, re, math, time
import numpy as np
from mathutils import Matrix

SPEC = json.load(open(sys.argv[sys.argv.index("--") + 1]))
man = json.load(open(SPEC["manifest"]))["parts"]
fit = json.load(open(SPEC["fit"]))
src = bpy.data.filepath

CW = {
    "bone": dict(A=((0.66, 0.645, 0.60), 0.42, 0.0), B=((0.035, 0.038, 0.043), 0.42, 0.0)),
    "obsidian": dict(A=((0.016, 0.017, 0.019), 0.28, 0.0), B=((0.10, 0.105, 0.11), 0.34, 0.85)),
    "stealth": dict(A=((0.010, 0.011, 0.012), 0.34, 0.0), B=((0.022, 0.023, 0.026), 0.46, 0.0)),      # all black, dark frame
}[SPEC.get("colorway", "bone")]
STEALTH = SPEC.get("colorway") == "stealth"


def mat(name, color, rough, metal, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.12
    m.diffuse_color = (*color, 1)
    return m


MATS = {k: mat("CARAPACE | " + k, *CW[k], coat=(0.25 if k == "A" else 0.0)) for k in ("A", "B")}
MAT_LIT = mat("CARAPACE | accent", (0.95, 0.97, 1.0), 0.3, 0.0)
_p = MAT_LIT.node_tree.nodes["Principled BSDF"]
_p.inputs["Emission Color"].default_value = (0.95, 0.97, 1.0, 1)
_p.inputs["Emission Strength"].default_value = SPEC.get("accent_glow", 6.0)
ACC_DIR = SPEC.get("accents", os.path.join(os.path.dirname(os.path.abspath(SPEC["shells"])), "assembly"))
scene = bpy.context.scene
col = bpy.data.collections.new("CARAPACE shells")


def add_lit(pid, ob):
    """The inlay strip of a shell's accent channel rides exactly as the shell does."""
    path = os.path.join(ACC_DIR, pid + "_lit.ply")
    if not os.path.exists(path):
        return
    before = set(bpy.data.objects)
    bpy.ops.wm.ply_import(filepath=path)
    lo = (set(bpy.data.objects) - before).pop()
    lo.name = "CARAPACE " + pid + " accent"
    lo.data.materials.clear(); lo.data.materials.append(MAT_LIT)
    for c in list(lo.users_collection):
        c.objects.unlink(lo)
    col.objects.link(lo)
    lo.parent = ob.parent; lo.parent_type = ob.parent_type
    if ob.parent_type == 'BONE':
        lo.parent_bone = ob.parent_bone
    lo.matrix_parent_inverse = ob.matrix_parent_inverse.copy()
    lo.matrix_basis = ob.matrix_basis.copy()

scene.collection.children.link(col)


def rig_object(name):
    o = bpy.data.objects.get(name)
    if o is None or o.type != 'ARMATURE':
        raise SystemExit("rig object %s not found in %s" % (name, src))
    return o


# Two kinds of robot scene:
#  "rig"  the hand-animated rig (helper armatures): shells are parented to bones, placed through data/rig_fit.json
#  "sim"  the studio's simulator-driven asset (hyperspawn-studio/forge/blender/wbc_bind2.py): every simulated body has
#         an empty drv_<body> keyed with the body's pose, and its parts carry matrix_parent_inverse =
#         inverse(A @ T_rest[body]).  A shell is CAD geometry of that same body, so it takes the same parent inverse
#         and matrix_basis = A (CAD frame -> scene frame).  No fitting: the shell rides the physics exactly.
MODE = SPEC.get("binding") or ("sim" if any(o.name.startswith("drv_") for o in bpy.data.objects) and "Legs_Rig" not in bpy.data.objects else "rig")
print("BINDING", MODE)
A_SIM = None
if MODE == "sim":
    cad = json.load(open(SPEC["bodies"]))
    mpi_of, As = {}, {}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.parent is not None and o.parent.name.startswith("drv_") and o.parent.name[4:] not in mpi_of:
            mpi_of[o.parent.name[4:]] = o.matrix_parent_inverse.copy()
    for b, mpi in mpi_of.items():
        if b in cad:
            As[b] = np.linalg.inv(np.array(mpi)) @ np.linalg.inv(np.array(cad[b]["T_world"]))
    ref = "world" if "world" in As else sorted(As)[0]
    A_SIM = As[ref]
    dev = {b: (float(np.linalg.norm(a[:3, 3] - A_SIM[:3, 3]) * 1000), float(np.degrees(np.arccos(np.clip((np.trace(a[:3, :3] @ A_SIM[:3, :3].T) - 1) / 2, -1, 1)))))
           for b, a in As.items()}
    worst = max(dev.items(), key=lambda kv: kv[1][0])
    print("SIM frame from body %s; %d bodies agree to within %.2f mm / %.3f deg (worst %s)" % (ref, len(As), worst[1][0], max(v[1] for v in dev.values()), worst[0]))

n_ok = 0
for pid, part in man.items():
    path = os.path.join(SPEC["shells"], pid + ".ply")
    if MODE == "sim":
        drv = bpy.data.objects.get("drv_" + part["body"])
        if drv is None or part["body"] not in mpi_of or not os.path.exists(path):
            print("SKIP", pid)
            continue
        before = set(bpy.data.objects)
        bpy.ops.wm.ply_import(filepath=path)
        ob = (set(bpy.data.objects) - before).pop()
        ob.name = "CARAPACE " + pid
        ob.data.materials.clear(); ob.data.materials.append(MATS[part.get("tone", "A")])
        try:
            ob.data.shade_auto_smooth(angle=math.radians(38))
        except Exception:
            pass
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)
        ob.parent = drv
        ob.matrix_parent_inverse = mpi_of[part["body"]]
        ob.matrix_basis = Matrix(A_SIM.tolist())
        add_lit(pid, ob)
        n_ok += 1
        continue
    f = fit["shells"].get(pid)
    if f is None or not os.path.exists(path):
        print("SKIP", pid)
        continue
    rig_name, bone_name = f["rig"], f["bone"]
    if rig_name.startswith("Robo_Rig_ctrl"):          # the -X toe hangs on the control rig; its twin in Legs_Rig moves with it
        rig_name, bone_name = "Legs_Rig", "Leg_Bone14.L"
    rig = rig_object(rig_name)
    bone = rig.data.bones[bone_name]
    before = set(bpy.data.objects)
    bpy.ops.wm.ply_import(filepath=path)
    ob = (set(bpy.data.objects) - before).pop()
    ob.name = "CARAPACE " + pid
    ob.data.materials.clear(); ob.data.materials.append(MATS[part.get("tone", "A")])
    try:
        ob.data.shade_auto_smooth(angle=math.radians(38))
    except Exception:
        for p in ob.data.polygons:
            p.use_smooth = True
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    W = np.eye(4); W[:3, :3] = np.array(f["R"]); W[:3, 3] = np.array(f["t"])
    rig_world_fit = np.array(fit["rig_world"][f["rig"] if not f["rig"].startswith("Robo_Rig_ctrl") else "Legs_Rig"])
    bone_rest = np.array(bone.matrix_local) @ np.array(Matrix.Translation((0, bone.length, 0)))
    P = np.linalg.inv(bone_rest) @ np.linalg.inv(rig_world_fit) @ W
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = bone_name
    ob.matrix_parent_inverse = Matrix(P.tolist())
    ob.matrix_basis = Matrix.Identity(4)
    add_lit(pid, ob)
    n_ok += 1
print("BOUND", n_ok, "shells")

# the cosmetic skins and the handle the shells replace
hidden = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and re.match(r"^(flank|calf[-_ ]?skin|calf[-_ ]?cover|handle)", o.name, re.I):
        o.hide_render = True
        o.hide_viewport = True
        hidden += 1
print("HID", hidden, "legacy skins")

# In the animation scenes the whole robot wears one pale material, which hides pale shells.  "hardware": "dark" gives
# the structure the same four hardware materials as the stills (printed parts black, extrusion aluminium, motors
# black, steel).  The head housing and the hands keep the materials they came with.
if SPEC.get("hardware", "dark") == "dark":
    HW = [mat("HW | printed structure", (0.045, 0.048, 0.052), 0.62, 0.0), mat("HW | aluminium", (0.42, 0.43, 0.45), 0.38, 1.0),
          mat("HW | actuator", (0.018, 0.019, 0.021), 0.33, 0.85), mat("HW | steel", (0.55, 0.56, 0.58), 0.28, 1.0)]
    if STEALTH:                          # black-anodised frame, dark fasteners
        HW = [mat("HW | printed structure", (0.014, 0.015, 0.017), 0.60, 0.0), mat("HW | aluminium", (0.020, 0.021, 0.024), 0.36, 1.0),
              mat("HW | actuator", (0.010, 0.010, 0.012), 0.36, 0.85), mat("HW | steel", (0.16, 0.165, 0.175), 0.30, 1.0)]

    def classify(name):
        p = name.lower().replace("-", "_")
        if "rmd" in p or "rotor" in p or "stator" in p or "nema" in p or "mg99" in p:
            return 2
        if "2020" in p or "exal" in p or "_al_" in p or "aluminum" in p or "aluminium" in p or "100m" in p:
            return 1
        if "bearing" in p or "rod" in p or "screw" in p or "shaft" in p or "ujoint" in p or "u_joint" in p or "sheath" in p:
            return 3
        return 0

    def body_rig(o):
        names = []
        q = o
        while q is not None:
            names.append(q.name); q = q.parent
        names += [m.object.name for m in o.modifiers if m.type == 'ARMATURE' and m.object]
        if any(n.startswith(("Hand_Rig", "Head_Rig")) for n in names):
            return False
        return any(n.startswith(("Arms_Rig", "Legs_Rig", "Torso_Rig", "Shaft_Rig", "Robo_Rig_ctrl", "drv_")) for n in names)

    restyled = 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("CARAPACE ") or not body_rig(o):
            continue
        m = HW[classify(o.name)]
        if o.data.users > 1:
            o.data = o.data.copy()
        if len(o.material_slots) == 0:
            o.data.materials.append(m)
        for sl in o.material_slots:
            sl.material = m
        restyled += 1
    print("RESTYLED", restyled, "hardware objects")
    if STEALTH:
        # the head housing and the hands come pale in these files: in the all-black finish their pale, unlit materials
        # go dark (anything that glows or is already dark, such as lenses and LEDs, is left alone); fingers go steel
        dark = mat("HW | housing dark", (0.014, 0.015, 0.017), 0.42, 0.0)
        steel = mat("HW | finger steel", (0.30, 0.31, 0.33), 0.32, 1.0)
        n_dark = 0
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.name.startswith("CARAPACE "):
                continue
            names = []
            q = o
            while q is not None:
                names.append(q.name); q = q.parent
            names += [m.object.name for m in o.modifiers if m.type == 'ARMATURE' and m.object]
            head = any(n.startswith("Head_Rig") for n in names); hand = any(n.startswith("Hand_Rig") for n in names)
            if not (head or hand):
                continue
            finger = hand and any("Finger" in c.name for c in o.users_collection)
            for sl in o.material_slots:
                m = sl.material
                if m is None or not m.node_tree:
                    continue
                pr = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if pr is None:
                    continue
                c = pr.inputs["Base Color"].default_value
                lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
                sat = max(c[0], c[1], c[2]) - min(c[0], c[1], c[2])
                glow = pr.inputs["Emission Strength"].default_value if "Emission Strength" in pr.inputs else 0.0
                if pr.inputs["Base Color"].is_linked or pr.inputs["Emission Strength"].is_linked or glow > 0 or lum < 0.25 or sat > 0.3:
                    continue
                sl.material = steel if finger else dark
                n_dark += 1
        print("DARKENED", n_dark, "head and hand material slots")

if SPEC.get("save_blend"):
    out = os.path.abspath(SPEC["save_blend"])
    assert os.path.normcase(out) != os.path.normcase(os.path.abspath(src)), "refusing to save over the source file"
    assert "dropbear-blender" not in out.replace("\\", "/"), "the source folder is read-only"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
    print("SAVED", out)

R = SPEC.get("render")
if R:
    from pathlib import Path
    os.makedirs(R["out"], exist_ok=True)
    if not scene.camera and not R.get("studio"):
        scene = next(s_ for s_ in bpy.data.scenes if s_.camera)
        bpy.context.window.scene = scene
    # textures the scene lost track of: find them by file name under the scene's own folder
    lookup = {}
    for path in Path(src).parent.rglob("*"):
        if path.is_file():
            lookup.setdefault(path.name.lower(), []).append(path)
    relinked = 0
    for image in bpy.data.images:
        if image.source not in {'FILE', 'TILED'} or image.packed_file or not image.filepath:
            continue
        if Path(bpy.path.abspath(image.filepath)).is_file():
            continue
        cand = lookup.get(image.filepath.replace("\\", "/").rsplit("/", 1)[-1].lower(), [])
        if len(cand) == 1:
            image.filepath = str(cand[0])
            try:
                image.reload(); relinked += 1
            except RuntimeError:
                pass
    essentials = Path(bpy.app.binary_path).parent / ("%d.%d" % bpy.app.version[:2]) / "datafiles" / "assets" / "nodes" / "geometry_nodes_essentials.blend"
    for library in bpy.data.libraries:
        if not Path(bpy.path.abspath(library.filepath)).is_file() and Path(library.filepath).name == essentials.name and essentials.is_file():
            library.filepath = str(essentials)
            try:
                bpy.ops.wm.lib_reload(library=library.filepath)
            except RuntimeError:
                pass
    print("RELINKED", relinked, "textures")
    ST = R.get("studio")
    if ST:
        # a plain set for robot-only assets: floor, three lights, a camera that follows the robot at a fixed offset
        from mathutils import Vector
        tgt = bpy.data.objects.get(ST.get("follow", "wbc_root"))
        if ST.get("set") == "garage":
            # the garage bay (tools/bl_garage.py), laid along the robot's path; the camera and the shaping lights
            # travel with the robot, the bay and its tubes stand still
            import math
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from bl_garage import build_garage
            fa, fb = R["frames"]
            feet = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent is not None and o.parent.name.startswith("drv_")
                    and "skateboard_bearing_left_2" in o.parent.name]
            lows, path = [], []
            for f in range(fa, fb + 1, max(1, (fb - fa) // 12)):
                scene.frame_set(f)
                dg = bpy.context.evaluated_depsgraph_get()
                for o in feet:
                    ev = o.evaluated_get(dg)
                    lows.append(min((ev.matrix_world @ Vector(c)).z for c in ev.bound_box))
                if tgt is not None:
                    path.append(tgt.evaluated_get(dg).matrix_world.translation.copy())
            floor_z = sorted(lows)[max(0, len(lows) // 50)] if lows else 0.0
            p0, p1 = (path[0], path[-1]) if len(path) > 1 else (Vector((0, 0, 0)), Vector((0, -1, 0)))
            d = p1 - p0
            yaw = math.atan2(d.y, d.x) if d.length > 0.3 else -math.pi / 2          # standing still: the rig faces -Y
            mid = (p0 + p1) / 2
            print("GARAGE floor z %.3f, path %.2f m, yaw %.1f deg" % (floor_z, d.length, math.degrees(yaw)), flush=True)
            w = bpy.data.worlds.new("Garage night"); scene.world = w; w.use_nodes = True
            w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.004, 0.005, 1)
            rigroot = bpy.data.objects.new("studio_follow", None); scene.collection.objects.link(rigroot)
            rigroot.location = (0, 0, floor_z)
            if tgt is not None:
                c = rigroot.constraints.new('COPY_LOCATION'); c.target = tgt; c.use_z = False
            build_garage(scene, origin=(mid.x, mid.y, floor_z), yaw=yaw, platform=False, follow=rigroot,
                         shadows=("*",) if R.get("engine") == "CYCLES" else ("key", "rim_l", "rim_r"), power=ST.get("power", 1.0))
            cd = bpy.data.cameras.new("garage cam"); cd.lens = ST.get("lens", 35)
            cam = bpy.data.objects.new("garage cam", cd); scene.collection.objects.link(cam)
            holder = bpy.data.objects.new("garage cam holder", None); scene.collection.objects.link(holder)
            holder.parent = rigroot; holder.rotation_euler = (0, 0, yaw)
            cam.parent = holder
            cam.location = ST.get("cam", (4.3, 2.3, 1.20))
            look = Vector(ST.get("look", (0, 0, 1.00)))
            cam.rotation_euler = (look - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
            scene.camera = cam
            scene.view_settings.view_transform = 'AgX'
            try:
                scene.view_settings.look = 'AgX - Medium High Contrast'
            except Exception:
                pass
        else:
            w = bpy.data.worlds.new("Carapace studio"); scene.world = w; w.use_nodes = True
            w.node_tree.nodes["Background"].inputs[0].default_value = (*ST.get("bg", (0.05, 0.053, 0.06)), 1)
            w.node_tree.nodes["Background"].inputs[1].default_value = ST.get("ambient", 1.0)
            floor_z = ST.get("floor_z", "auto")
            if floor_z == "auto":
                # the ground is where the feet come down: lowest point of the two foot bodies over the shot
                feet = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent is not None and o.parent.name.startswith("drv_")
                        and "skateboard_bearing_left_2" in o.parent.name]
                lows = []
                fa, fb = R["frames"]
                for f in range(fa, fb + 1, max(1, (fb - fa) // 12)):
                    scene.frame_set(f)
                    dg = bpy.context.evaluated_depsgraph_get()
                    for o in feet:
                        ev = o.evaluated_get(dg)
                        lows.append(min((ev.matrix_world @ Vector(c)).z for c in ev.bound_box))
                floor_z = (sorted(lows)[max(0, len(lows) // 50)] if lows else 0.0)
                print("FLOOR at z = %.4f (from %d foot samples)" % (floor_z, len(lows)), flush=True)
            bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
            fl = bpy.context.object; fl.name = "Studio floor"
            fm = mat("Studio floor", ST.get("floor", (0.085, 0.09, 0.10)), ST.get("floor_rough", 0.3), 0.0)
            fl.data.materials.append(fm)
            # ground squares fixed in the world (1 m), so travel over the floor can be seen; the floor itself follows the robot
            # and fades into the background a few metres out, so there is no horizon
            anchor = bpy.data.objects.new("studio_world_anchor", None); scene.collection.objects.link(anchor)
            nt = fm.node_tree
            pr = nt.nodes["Principled BSDF"]; outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
            tw = nt.nodes.new("ShaderNodeTexCoord"); tw.object = anchor
            ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0
            c0 = ST.get("floor", (0.085, 0.09, 0.10)); ck.inputs["Color1"].default_value = (*c0, 1)
            ck.inputs["Color2"].default_value = (*[x * 1.5 for x in c0], 1)
            nt.links.new(tw.outputs["Object"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], pr.inputs["Base Color"])
            tl = nt.nodes.new("ShaderNodeTexCoord"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 2.5; mr.inputs["From Max"].default_value = 8.0
            mr.interpolation_type = 'SMOOTHSTEP'
            em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*ST.get("bg", (0.05, 0.053, 0.06)), 1)
            mx = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(tl.outputs["Object"], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], mx.inputs["Fac"]); nt.links.new(pr.outputs["BSDF"], mx.inputs[1]); nt.links.new(em.outputs["Emission"], mx.inputs[2])
            nt.links.new(mx.outputs["Shader"], outn.inputs["Surface"])
            rigroot = bpy.data.objects.new("studio_follow", None); scene.collection.objects.link(rigroot)
            rigroot.location = (0, 0, floor_z)             # camera, lights and floor are all set out from the floor
            if tgt is not None:
                c = rigroot.constraints.new('COPY_LOCATION'); c.target = tgt; c.use_z = False
            fl.parent = rigroot
            for name, loc, power, colr, size in (("key", (2.5, -3.0, 3.6), 900, (1.0, 0.96, 0.9), 3.0), ("rim", (-3.0, 2.5, 2.8), 700, (0.75, 0.86, 1.0), 2.0),
                                                  ("fill", (-2.8, -2.6, 1.4), 220, (0.9, 0.93, 1.0), 4.0)):
                ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = colr; ld.size = size
                ld.use_shadow = (name == "key") and bool(ST.get("shadow", True))
                lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.parent = rigroot
                lo.location = loc
                lo.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cd = bpy.data.cameras.new("studio cam"); cd.lens = ST.get("lens", 50)
            cam = bpy.data.objects.new("studio cam", cd); scene.collection.objects.link(cam); cam.parent = rigroot
            cam.location = ST.get("cam", (2.9, -4.9, 1.15))
            look = Vector(ST.get("look", (0, 0, 0.98)))
            cam.rotation_euler = (look - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
            scene.camera = cam
            scene.view_settings.view_transform = 'AgX'
    if R.get("camera"):
        scene.camera = bpy.data.objects[R["camera"]]
    for n in R.get("hide", []):
        o = bpy.data.objects.get(n)
        if o:
            o.hide_render = True
    r = scene.render
    r.engine = R.get("engine", "BLENDER_EEVEE")
    if r.engine == 'CYCLES':
        cy = scene.cycles
        cy.samples = R.get("samples", 40); cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04
        cy.use_denoising = True
        cy.max_bounces = 5; cy.glossy_bounces = 4; cy.diffuse_bounces = 2; cy.transmission_bounces = 2
        try:
            prefs = bpy.context.preferences.addons['cycles'].preferences
            prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
            for dev in prefs.devices:
                dev.use = dev.type != 'CPU'
            cy.device = 'GPU'
            cy.denoiser = 'OPTIX'
        except Exception as e:
            print("GPU setup failed", e)
        r.use_persistent_data = True          # the bay does not move: keep its acceleration structure between frames
    ee = scene.eevee
    if hasattr(ee, "taa_render_samples"):
        ee.taa_render_samples = R.get("samples", 16)
    if hasattr(ee, "use_raytracing"):
        ee.use_raytracing = bool(R.get("raytracing", False))
    if R.get("light", True) and not (ST and ST.get("shadow", True)):
        # Light mode: no shadow maps and no screen-space GI.  Measured on this laptop in the heaviest set (2026-11-17):
        # a frame is a 17 W average, 40 W peak GPU burst and ends at 58 C; with shadows it peaked at 77 W and 76 C.
        ee.use_shadows = False
        ee.use_fast_gi = False
    if ST and ST.get("shadow", True):
        ee.use_shadows = True; ee.use_fast_gi = False        # one shadow-casting light over the robot only: a small load
        ee.shadow_resolution_scale = 0.5; ee.shadow_step_count = 3
    r.use_simplify = True
    r.simplify_subdivision_render = 0
    r.use_motion_blur = False
    r.use_compositing = False
    r.use_sequencer = False
    for o in scene.objects:
        if o.type == 'CAMERA':
            o.data.dof.use_dof = False
    r.resolution_x, r.resolution_y = R.get("res", [1280, 720])
    r.resolution_percentage = 100
    r.threads_mode = 'FIXED'
    r.threads = R.get("threads", 8)
    ims = r.image_settings
    if hasattr(ims, "media_type"):
        ims.media_type = 'IMAGE'
    ims.file_format = 'JPEG'
    ims.quality = 92
    f0, f1 = R["frames"]
    scene.frame_start, scene.frame_end, scene.frame_step = f0, f1, R.get("step", 1)
    r.use_overwrite = False            # resumable: frames already on disk are skipped
    r.use_placeholder = False
    r.use_file_extension = True
    r.filepath = os.path.join(R["out"], "f")
    pause = R.get("pause", 1.5)
    state = dict(n=0, t0=time.time())

    def gpu_temp():
        # Stops the run (exit code 4) when the temperature cannot be read: the checks below treated "no reading" as
        # "cool enough", and nvidia-smi 621 prints decimals ("54.32") that int() could not parse (found 2026-11-19).
        import subprocess
        for _ in range(3):
            try:
                out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                                     capture_output=True, text=True, timeout=20).stdout
                return float(out.strip().splitlines()[0].split(",")[0])
            except Exception:
                time.sleep(2)
        print("TEMPERATURE UNREADABLE: stopping, nvidia-smi gave no number", flush=True)
        sys.stdout.flush()
        os._exit(4)

    # This laptop cuts its power when the GPU gets near 80 C (two cuts on 2026-11-16, at 79 C, with frames that took
    # 8 s of full GPU load each).  So: a frame starts only when the GPU is cool, every frame is logged with the
    # temperature it ended at, and the run stops itself long before the cut-off.
    START_C = R.get("gpu_start_c", 56)      # do not start a frame above this
    STOP_C = R.get("gpu_stop_c", 70)        # a frame that ends this hot ends the run (exit code 3)

    def before(scene_, *a):
        # wait for a cool GPU; with Blender holding it awake the idle temperature can sit a few degrees above START_C,
        # so a reading that has stopped falling and is within 5 C of it is accepted too
        hist = []
        for i in range(400):
            t = gpu_temp()
            if t is None or t <= START_C:
                break
            hist.append(t)
            if t <= START_C + 5 and len(hist) >= 4 and min(hist[-4:-1]) <= t:
                break
            if i % 10 == 0:
                print("COOLING gpu %s C, waiting for %d" % (t, START_C), flush=True)
            time.sleep(3)

    def after(scene_, *a):
        state["n"] += 1
        t = gpu_temp()
        print("FRAME %d  (%d done, %.1f s each, gpu %s C)" % (scene_.frame_current, state["n"], (time.time() - state["t0"]) / state["n"], t), flush=True)
        if t is not None and t >= STOP_C:
            print("TOO HOT: %d C after one frame. Stopping this run; lower samples or resolution." % t, flush=True)
            sys.stdout.flush()
            os._exit(3)
        time.sleep(pause if state["n"] % 20 else R.get("rest", 20))

    tl = R.get("tiles")
    if tl:
        # Path-traced frames as small tiles: a whole frame in one go is a long full-power GPU burst that this laptop
        # cannot take.  Each tile is a few seconds, starts from a cool GPU and is checked afterwards; tiles are joined
        # outside Blender (tools/sim_clip.py).  Frames and tiles already on disk are skipped.
        nx, ny = tl
        ov = 24
        Wv, Hv = r.resolution_x, r.resolution_y
        tdir = os.path.join(R["out"], "_t")
        os.makedirs(tdir, exist_ok=True)
        json.dump(dict(W=Wv, H=Hv, nx=nx, ny=ny, ov=ov), open(os.path.join(tdir, "tiles.json"), "w"))
        r.use_border = True; r.use_crop_to_border = True
        ims.file_format = 'PNG'
        print("RENDER tiled frames", f0, f1, "step", R.get("step", 1), "tiles", nx, ny, flush=True)
        for f in range(f0, f1 + 1, R.get("step", 1)):
            if os.path.exists(os.path.join(R["out"], "f%04d.jpg" % f)):
                continue
            scene.frame_set(f)
            for ty in range(ny):
                for tx in range(nx):
                    fn = os.path.join(tdir, "f%04d_%d_%d.png" % (f, tx, ty))
                    if os.path.exists(fn) and os.path.getsize(fn) > 1000:
                        continue
                    x0 = max(0, tx * Wv // nx - ov); x1 = min(Wv, (tx + 1) * Wv // nx + ov)
                    y0 = max(0, ty * Hv // ny - ov); y1 = min(Hv, (ty + 1) * Hv // ny + ov)
                    r.border_min_x = x0 / Wv; r.border_max_x = x1 / Wv
                    r.border_min_y = y0 / Hv; r.border_max_y = y1 / Hv
                    before(scene)
                    r.filepath = fn
                    t_a = time.time()
                    bpy.ops.render.render(write_still=True)
                    t = gpu_temp()
                    print("TILE %d %d %d  %.1f s  gpu %s C" % (f, tx, ty, time.time() - t_a, t), flush=True)
                    if t is not None and t >= STOP_C:
                        print("TOO HOT: %d C after one tile. Stopping this run; use more tiles or fewer samples." % t, flush=True)
                        sys.stdout.flush()
                        os._exit(3)
                    time.sleep(pause)
            print("FRAME", f, "done", flush=True)
    else:
        bpy.app.handlers.render_pre.append(before)
        bpy.app.handlers.render_post.append(after)
        print("RENDER frames", f0, f1, "step", scene.frame_step, "camera", scene.camera.name if scene.camera else None, flush=True)
        bpy.ops.render.render(animation=True)
    print("RENDERED", R["out"])
