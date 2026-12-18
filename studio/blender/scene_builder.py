"""Build one blackfiles shot in Blender and render it: frames for a clip, or chosen frames as stills.

    blender --background --factory-startup --python studio/blender/scene_builder.py -- <job.json>

The job is written by studio/blender/pipeline.py: the world, one resolved shot, the asset files it uses,
the map geometry already projected (geo.py), and the render settings. Everything is built from code
(procedural bpy shapes); the only external files are the archive prints named in the job, which
audit_scene.py has checked before Blender starts.

Motion is computed per frame in Python (geom.py) instead of keyframes, so a still at frame N and frame N of
the clip are the same picture. Exit code 0 only when every requested frame was written.
"""
import json
import math
import sys
from pathlib import Path

import bpy  # type: ignore[import-not-found]

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from studio.blender import geom  # noqa: E402

TYPES = ("map", "document", "hero", "cutaway")


# --- scene ------------------------------------------------------------------------------------------

def reset() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render(world: dict, r: dict) -> bpy.types.Scene:
    sc = bpy.context.scene
    sc.render.engine = world["render"]["engine"]
    sc.render.resolution_x, sc.render.resolution_y = r["width"], r["height"]
    sc.render.resolution_percentage = 100
    sc.render.fps = r["fps"]
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.eevee.taa_render_samples = r["samples"]
    sc.eevee.use_bloom = bool(world["render"].get("bloom"))
    sc.eevee.bloom_threshold = 1.2
    sc.eevee.bloom_intensity = 0.06
    sc.eevee.use_soft_shadows = True
    sc.eevee.shadow_cube_size = "1024"
    sc.eevee.shadow_cascade_size = "2048"
    sc.eevee.use_gtao = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("bf_world")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*geom.hex_rgb(world["world_color"]), 1)
    bg.inputs["Strength"].default_value = 1.0 + world["light"]["fill"] * 10
    sc.world = w
    return sc


def material(name: str, color: str, rough: float = 0.6, emit: float = 0.0) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    rgb = (*geom.hex_rgb(color), 1)
    p.inputs["Base Color"].default_value = rgb
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = 0.35
    if emit:
        p.inputs["Emission Color"].default_value = rgb
        p.inputs["Emission Strength"].default_value = emit
    return m


def accent(world: dict, scale: float = 1.0) -> bpy.types.Material:
    return material("bf_accent", world["accent"]["color"], 0.4, world["accent"]["emission"] * scale)


def clay(world: dict, color: str | None = None, name: str = "bf_clay") -> bpy.types.Material:
    return material(name, color or world["clay"]["color"], world["clay"]["roughness"])


def grid_floor(world: dict) -> None:
    """A big dark floor with a faint grid that fades with distance (the 'perspective grid')."""
    f, g = world["floor"], world["grid"]
    bpy.ops.mesh.primitive_plane_add(size=f["size_m"], location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "bf_floor"
    m = material("bf_floor", f["color"], f["roughness"])
    nt = m.node_tree
    n, links = nt.nodes, nt.links
    p = n["Principled BSDF"]
    coord = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"], sep.inputs[0])

    def line(axis: str):
        div = n.new("ShaderNodeMath")
        div.operation = "DIVIDE"
        links.new(sep.outputs[axis], div.inputs[0])
        div.inputs[1].default_value = g["step_m"]
        fr = n.new("ShaderNodeMath")
        fr.operation = "FRACT"
        links.new(div.outputs[0], fr.inputs[0])
        sub = n.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        links.new(fr.outputs[0], sub.inputs[0])
        sub.inputs[1].default_value = 0.5
        ab = n.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        links.new(sub.outputs[0], ab.inputs[0])
        gt = n.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        links.new(ab.outputs[0], gt.inputs[0])
        gt.inputs[1].default_value = 0.5 - g["line_m"] / g["step_m"] / 2
        return gt

    mx = n.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    links.new(line("X").outputs[0], mx.inputs[0])
    links.new(line("Y").outputs[0], mx.inputs[1])
    # fade: 1 - clamp(|xy| / fade)
    vec = n.new("ShaderNodeVectorMath")
    vec.operation = "LENGTH"
    links.new(coord.outputs["Object"], vec.inputs[0])
    fade = n.new("ShaderNodeMapRange")
    links.new(vec.outputs["Value"], fade.inputs["Value"])
    fade.inputs["From Min"].default_value = 0.0
    fade.inputs["From Max"].default_value = g["fade_m"]
    fade.inputs["To Min"].default_value = g["strength"]
    fade.inputs["To Max"].default_value = 0.0
    k = n.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    links.new(mx.outputs[0], k.inputs[0])
    links.new(fade.outputs["Result"], k.inputs[1])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(k.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*geom.hex_rgb(f["color"]), 1)
    mix.inputs[7].default_value = (*geom.hex_rgb(g["color"]), 1)
    links.new(mix.outputs[2], p.inputs["Base Color"])
    # the lines glow a little so the grid reads outside the light's pool too
    links.new(mix.outputs[2], p.inputs["Emission Color"])
    em = n.new("ShaderNodeMath")
    em.operation = "MULTIPLY"
    links.new(k.outputs[0], em.inputs[0])
    em.inputs[1].default_value = 0.35
    links.new(em.outputs[0], p.inputs["Emission Strength"])
    floor.data.materials.append(m)


def key_light(world: dict, target=(0, 0, 0), dist: float = 12.0, azimuth_deg: float = -35.0,
              power_scale: float = 1.0, size_scale: float = 1.0) -> bpy.types.Object:
    li = world["light"]
    el = math.radians(li["angle_deg"])
    az = math.radians(azimuth_deg)
    loc = (target[0] + dist * math.cos(el) * math.sin(az), target[1] - dist * math.cos(el) * math.cos(az),
           target[2] + dist * math.sin(el))
    data = bpy.data.lights.new("bf_key", "AREA")
    data.energy = li["power_w"] * power_scale
    data.size = li["size_m"] * size_scale
    data.color = geom.hex_rgb(li["color"])
    ob = bpy.data.objects.new("bf_key", data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = geom.look_rotation(loc, target)
    return ob


def spot(world: dict, target, height: float, power: float, angle_deg: float) -> bpy.types.Object:
    data = bpy.data.lights.new("bf_spot", "SPOT")
    data.energy = power
    data.spot_size = math.radians(angle_deg)
    data.spot_blend = 0.35
    data.shadow_soft_size = 0.4
    data.color = geom.hex_rgb(world["light"]["color"])
    ob = bpy.data.objects.new("bf_spot", data)
    bpy.context.collection.objects.link(ob)
    ob.location = (target[0] + 0.8, target[1] - 1.2, height)
    ob.rotation_euler = geom.look_rotation(ob.location, target)
    return ob


def camera(lens: float = 35.0) -> bpy.types.Object:
    data = bpy.data.cameras.new("bf_cam")
    data.lens = lens
    data.clip_start, data.clip_end = 0.05, 200
    ob = bpy.data.objects.new("bf_cam", data)
    bpy.context.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    return ob


def text(body: str, font_path: str, size: float, mat: bpy.types.Material, loc, rot=(0, 0, 0),
         align: str = "CENTER", extrude: float = 0.0, spacing: float = 1.0) -> bpy.types.Object:
    cu = bpy.data.curves.new("bf_text", "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font_path, check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.space_character = spacing
    ob = bpy.data.objects.new("bf_text", cu)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    return ob


def image_material(name: str, path: str, alpha: bool = False, rough: float = 0.85) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = 0.2
    if alpha:
        nt.links.new(tex.outputs["Alpha"], p.inputs["Alpha"])
        m.blend_method = "CLIP"
        m.shadow_method = "CLIP"
        m.alpha_threshold = 0.5
    return m


def box(name: str, size, loc, mat) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    ob.data.materials.append(mat)
    return ob


# --- the four shot types ----------------------------------------------------------------------------
# Each returns (base camera pose, update(t, t_s)) where update moves things for progress t (0..1).

def build_map(world: dict, shot: dict, job: dict):
    mp = job["map"]
    box_h = mp["box_h"]
    plate_h = geom.MAP_W_M * box_h / 1000.0
    plate_mat = material("bf_plate", "#15181D", 0.8)
    plate = box("bf_plate", (geom.MAP_W_M, plate_h, 0.05), (0, 0, 0.025), plate_mat)
    land_mat = clay(world, "#5A6069", "bf_land")
    cu = bpy.data.curves.new("bf_land", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = 0.012
    for ring in mp["rings"]:
        sp = cu.splines.new("POLY")
        sp.points.add(len(ring) - 1)
        for i, (x, y) in enumerate(ring):
            px, py = geom.box_to_plate(x, y, box_h)
            sp.points[i].co = (px, py, 0, 1)
        sp.use_cyclic_u = True
    land = bpy.data.objects.new("bf_land", cu)
    bpy.context.collection.objects.link(land)
    land.location = (0, 0, 0.05 + geom.MAP_LIFT_M + 0.012)
    land.data.materials.append(land_mat)
    # the map lies on the floor turned a little, like a sheet dropped on the grid
    tilt = math.radians(shot.get("map_turn_deg", -8))
    root = bpy.data.objects.new("bf_map_root", None)
    bpy.context.collection.objects.link(root)
    root.rotation_euler = (0, 0, tilt)
    for ob in (plate, land):
        ob.parent = root

    acc = accent(world)
    pts = [geom.box_to_plate(x, y, box_h) for x, y in mp["route"]]
    curve_pts = []
    for a, b in zip(pts, pts[1:]):
        seg = geom.arc_points(a, b, height=0.35)
        curve_pts += seg if not curve_pts else seg[1:]
    rc = bpy.data.curves.new("bf_route", "CURVE")
    rc.dimensions = "3D"
    rc.bevel_depth = 0.035
    rc.bevel_resolution = 3
    sp = rc.splines.new("POLY")
    sp.points.add(len(curve_pts) - 1)
    for i, (x, y, z) in enumerate(curve_pts):
        sp.points[i].co = (x, y, z + 0.08, 1)
    route = bpy.data.objects.new("bf_route", rc)
    bpy.context.collection.objects.link(route)
    route.data.materials.append(acc)
    route.parent = root

    label_mat = material("bf_label", world["type"]["title_color"], 0.5, 0.6)
    dot_mat = clay(world, "#C9CDD3", "bf_dot")
    marker = None
    for pl in mp["places"]:
        px, py = geom.box_to_plate(pl["x"], pl["y"], box_h)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.04, location=(px, py, 0.09))
        dot = bpy.context.object
        dot.data.materials.append(acc if pl.get("target") else dot_mat)
        dot.parent = root
        size = 0.62 if pl.get("target") else 0.42
        side = -1 if pl.get("label_side", "below") == "below" else 1
        t = text(pl["name"], world["type"]["label_font"], size, label_mat,
                 (px, py + side * (size * 0.9 + 0.12), 0.08), align="CENTER", spacing=1.1)
        t.parent = root
        if pl.get("target"):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.025, location=(px, py, 0.1))
            marker = bpy.context.object
            marker.data.materials.append(acc)
            marker.parent = root
    key_light(world, dist=14, azimuth_deg=-30, power_scale=2.6, size_scale=3.0)

    # frame the whole route, leaning towards the target so it ends up nearer the camera's centre
    c, s_ = math.cos(tilt), math.sin(tilt)
    xy = [(x * c - y * s_, x * s_ + y * c) for x, y in pts]
    tgt = next((p for p in mp["places"] if p.get("target")), mp["places"][0])
    tx, ty = geom.box_to_plate(tgt["x"], tgt["y"], box_h)
    tx, ty = tx * c - ty * s_, tx * s_ + ty * c
    cx = (min(p[0] for p in xy) + max(p[0] for p in xy)) / 2 * 0.85 + tx * 0.15
    cy = (min(p[1] for p in xy) + max(p[1] for p in xy)) / 2 * 0.85 + ty * 0.15
    span = max(max(p[0] for p in xy) - min(p[0] for p in xy), 4.0)
    d = span * 1.55 + 3.0
    base = {"eye": (cx - 0.6, cy - d * 0.78, d * 0.55), "target": (cx, cy + 0.3, 0)}
    draw = shot.get("route_draw", [0.08, 0.6])

    def update(t: float, t_s: float) -> None:
        k = geom.smooth((t - draw[0]) / max(1e-6, draw[1] - draw[0]))
        rc.bevel_factor_end = max(0.001, k)
        if marker:
            p = geom.pulse(t_s)
            sc = 0.8 + 0.9 * p if k >= 0.999 else 0.001
            marker.scale = (sc, sc, 1)
    return base, update


def build_document(world: dict, shot: dict, job: dict):
    a = job["assets"][shot["cast"]]
    w_m = shot.get("width_m", 6.0)
    h_m = w_m * a["h"] / a["w"]
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.006))
    pr = bpy.context.object
    pr.scale = (w_m, h_m, 1)
    pr.rotation_euler = (0, 0, math.radians(shot.get("turn_deg", 4)))
    pr.data.materials.append(image_material("bf_print", a["path"]))
    acc = accent(world, 0.6)
    bars = []
    mk = shot.get("mark")
    if mk:
        x0, y0 = (mk["x"] - 0.5) * w_m, (0.5 - mk["y"]) * h_m
        mw, mh = mk["w"] * w_m, mk["h"] * h_m
        th = 0.035
        if mk.get("kind", "box") == "underline":
            specs = [((x0 + mw / 2, y0 - mh, 0.02), (mw, th, 0.01), "x")]
        else:
            specs = [((x0 + mw / 2, y0, 0.02), (mw, th, 0.01), "x"),
                     ((x0 + mw, y0 - mh / 2, 0.02), (th, mh, 0.01), "y"),
                     ((x0 + mw / 2, y0 - mh, 0.02), (mw, th, 0.01), "x"),
                     ((x0, y0 - mh / 2, 0.02), (th, mh, 0.01), "y")]
        rz = pr.rotation_euler[2]
        for i, ((lx, ly, lz), size, axis) in enumerate(specs):
            loc = (lx * math.cos(rz) - ly * math.sin(rz), lx * math.sin(rz) + ly * math.cos(rz), lz)
            b = box(f"bf_mark{i}", size, loc, acc)
            b.rotation_euler = (0, 0, rz)
            bars.append((b, size, axis))
    spot(world, (0, 0, 0), height=9, power=2600, angle_deg=48)
    key_light(world, dist=12, azimuth_deg=-60, power_scale=0.25)
    base = {"eye": (0.4, -h_m * 0.9 - 1.5, h_m * 1.05 + 1.2), "target": (0, -0.15 * h_m, 0)}
    if mk:
        cx, cy = (mk["x"] + mk["w"] / 2 - 0.5) * w_m, (0.5 - mk["y"] - mk["h"] / 2) * h_m
        base["target"] = (cx * 0.5, cy * 0.5, 0)
    at = shot.get("mark_at", 0.35)

    def update(t: float, t_s: float) -> None:
        for i, (b, size, axis) in enumerate(bars):
            k = geom.smooth((t - at - i * 0.06) / 0.12)
            sx, sy, sz = size
            b.scale = (max(1e-4, sx * k), sy, sz) if axis == "x" else (sx, max(1e-4, sy * k), sz)
    return base, update


def build_hero(world: dict, shot: dict, job: dict):
    cmat = clay(world)
    plinth = box("bf_plinth", (2.2, 2.2, 0.5), (0, 0, 0.25), cmat)
    acc = accent(world)
    if shot.get("accent", "plinth_edge") == "plinth_edge":
        box("bf_edge", (2.22, 0.03, 0.03), (0, -1.11, 0.5), acc)
    obj_h = shot.get("height_m", 3.0)
    a = job["assets"].get(shot.get("cast", ""))
    if a:
        w_m = obj_h * a["w"] / a["h"]
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.5 + obj_h / 2))
        ob = bpy.context.object
        ob.scale = (w_m, obj_h, 1)
        ob.rotation_euler = (math.radians(90), 0, 0)
        ob.data.materials.append(image_material("bf_hero", a["path"], alpha=True, rough=0.55))
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=obj_h / 2, location=(0, 0, 0.5 + obj_h / 2))
        bpy.context.object.data.materials.append(cmat)
    title_mat = material("bf_title", world["type"]["title_color"], 0.5, 1.2)
    size = shot.get("title_size", min(3.0, 15.0 / (0.78 * max(1, len(shot["title"])))))
    title = text(shot["title"].upper(), world["type"]["title_font"], size, title_mat,
                 (0, 6.0, 2.3), rot=(math.radians(90), 0, 0), extrude=0.05, spacing=1.05)
    key_light(world, dist=11, azimuth_deg=-50, power_scale=1.3)
    base = {"eye": (0.0, -10.5, 1.5), "target": (0, 0, 1.9)}

    def update(t: float, t_s: float) -> None:
        k = geom.smooth(t / 0.35)
        title.location = (0, 6.0 + (1 - k) * 2.0, 2.3)
    return base, update


def half_tube(name: str, r_in: float, r_out: float, length: float, mat, x0: float) -> bpy.types.Object:
    """A tube along +X from x0, of radius r_out with a hole r_in (r_in 0 = solid)."""
    import bmesh  # type: ignore[import-not-found]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    seg = 48
    ring_o, ring_i = [], []
    for end in (0.0, length):
        ro, ri = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ro.append(bm.verts.new((x0 + end, r_out * math.cos(a), r_out * math.sin(a))))
            if r_in > 0:
                ri.append(bm.verts.new((x0 + end, r_in * math.cos(a), r_in * math.sin(a))))
        ring_o.append(ro)
        ring_i.append(ri)
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((ring_o[0][i], ring_o[0][j], ring_o[1][j], ring_o[1][i]))
        if r_in > 0:
            bm.faces.new((ring_i[0][j], ring_i[0][i], ring_i[1][i], ring_i[1][j]))
    for e in (0, 1):
        if r_in > 0:
            for i in range(seg):
                j = (i + 1) % seg
                f = (ring_o[e][i], ring_o[e][j], ring_i[e][j], ring_i[e][i])
                bm.faces.new(f if e else f[::-1])
        else:
            bm.faces.new(ring_o[e] if e else ring_o[e][::-1])
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def build_cutaway(world: dict, shot: dict, job: dict):
    """A stylised stripped section: each layer stops shorter than the one inside it, so the core shows.
    Layers come from the shot (inside out); exactly the layer marked accent is red."""
    acc = accent(world, 0.8)
    length = shot.get("length_m", 7.0)
    step = shot.get("step_m", 0.9)
    lift = 1.0
    root = bpy.data.objects.new("bf_cut_root", None)
    bpy.context.collection.objects.link(root)
    root.location = (0, 0, lift)
    parts = []
    r_prev = 0.0
    tones = ["#5E636B", "#7C8087", "#9A9EA5", "#6C7077", "#8A8E95"]
    for i, layer in enumerate(shot["layers"]):
        mat = acc if layer.get("accent") else clay(world, tones[i % len(tones)], f"bf_layer{i}")
        x0 = -length / 2 + i * step
        ln = length - i * step
        strands = layer.get("strands")
        if strands:
            group = []
            rr = (layer["r"] + r_prev) / 2
            sr = (layer["r"] - r_prev) / 2 * 0.95
            for k in range(strands["count"]):
                if strands.get("centre") and k == 0:
                    cy = cz = 0.0
                else:
                    n = strands["count"] - (1 if strands.get("centre") else 0)
                    a = 2 * math.pi * (k - (1 if strands.get("centre") else 0)) / n
                    cy, cz = rr * math.cos(a), rr * math.sin(a)
                    if strands.get("centre"):
                        sr = layer["r"] / 3 * 0.95
                        cy, cz = 2 * sr / 0.95 * math.cos(a), 2 * sr / 0.95 * math.sin(a)
                ob = half_tube(f"bf_strand{i}_{k}", 0, sr, ln, mat, x0)
                ob.location = (0, cy, cz)
                ob.parent = root
                group.append(ob)
            parts.append((group, x0))
        else:
            ob = half_tube(f"bf_layer{i}", r_prev * 0.999, layer["r"], ln, mat, x0)
            ob.parent = root
            parts.append(([ob], x0))
        r_prev = layer["r"]
    key_light(world, dist=10, azimuth_deg=-25, power_scale=1.2)
    base = {"eye": (-length * 0.75, -length * 0.9, lift + 2.6), "target": (0.6, 0, lift)}
    reveal = shot.get("reveal", [0.1, 0.55])

    def update(t: float, t_s: float) -> None:
        k = geom.smooth((t - reveal[0]) / max(1e-6, reveal[1] - reveal[0]))
        for i, (group, x0) in enumerate(parts):
            # before the reveal the outer layers cover more of the core; they slide back to their steps
            for ob in group:
                ob.location.x = (k - 1) * i * step * 0.85
    return base, update


BUILDERS = {"map": build_map, "document": build_document, "hero": build_hero, "cutaway": build_cutaway}


def run(job: dict) -> int:
    world, shot, r = job["world"], job["shot"], job["render"]
    if shot["type"] not in BUILDERS:
        print(f"[scene_builder] unknown shot type '{shot['type']}' (known: {', '.join(TYPES)})", file=sys.stderr)
        return 2
    reset()
    sc = setup_render(world, r)
    grid_floor(world)
    base, update = BUILDERS[shot["type"]](world, shot, job)
    cam = camera(shot.get("lens", 35))
    cm = shot.get("camera", {"move": "push", "amount": 0.12})
    out = Path(r["out"])
    out.mkdir(parents=True, exist_ok=True)
    n = r["frames"]
    frames = r.get("only") or list(range(n))
    written = 0
    for f in frames:
        t = f / max(1, n - 1)
        update(t, f / r["fps"])
        eye, tgt = geom.camera_pose(cm["move"], cm.get("amount", 0.12), t, base)
        cam.location = eye
        cam.rotation_euler = geom.look_rotation(eye, tgt)
        sc.frame_set(f)
        sc.render.filepath = str(out / f"{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        written += (out / f"{f:05d}.png").exists()
    if written != len(frames):
        print(f"[scene_builder] wrote {written} of {len(frames)} frames", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(argv) != 1:
        print("usage: blender --background --python scene_builder.py -- <job.json>", file=sys.stderr)
        sys.exit(2)
    sys.exit(run(json.loads(Path(argv[0]).read_text(encoding="utf-8"))))
