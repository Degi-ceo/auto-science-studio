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

TYPES = ("map", "document", "hero", "cutaway", "parallax_scene", "card", "set")
GREY = {"on": False}    # worlds/<id>.json prints.grey: archive pictures take the world's grey (round 7)
# EEVEE switches that cost time on a software GPU (Mesa llvmpipe); worlds/<id>.json render.eevee overrides
EEVEE_DEFAULTS = {"soft_shadows": True, "gtao": True, "bloom": True, "shadow_cube": 1024, "shadow_cascade": 2048,
                  "dof": True, "volumetrics": True}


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
    ee = {**EEVEE_DEFAULTS, **world["render"].get("eevee", {}), **r.get("eevee", {})}
    sc.eevee.taa_render_samples = r["samples"]
    sc.eevee.use_bloom = bool(world["render"].get("bloom")) and ee["bloom"]
    sc.eevee.bloom_threshold = 1.2
    sc.eevee.bloom_intensity = 0.06
    sc.eevee.use_soft_shadows = ee["soft_shadows"]
    sc.eevee.shadow_cube_size = str(ee["shadow_cube"])
    sc.eevee.shadow_cascade_size = str(ee["shadow_cascade"])
    sc.eevee.use_gtao = ee["gtao"]
    sc["bf_eevee"] = ee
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
    # turned 45 degrees it reads as the diagonal crosshatch of a case-file board, not a floor plan
    floor.rotation_euler = (0, 0, math.radians(g.get("angle_deg", 0)))


def haze(density: float) -> None:
    """Thin even fog in the world volume: far things go pale, lights get a soft halo."""
    if not bpy.context.scene.get("bf_eevee", {}).get("volumetrics", True) or density <= 0:
        return
    w = bpy.context.scene.world
    nt = w.node_tree
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (0.75, 0.8, 0.9, 1)
    nt.links.new(vol.outputs[0], nt.nodes["World Output"].inputs["Volume"])
    ee = bpy.context.scene.eevee
    ee.volumetric_start, ee.volumetric_end = 0.5, 80
    ee.volumetric_tile_size = "8"
    ee.volumetric_samples = 32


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
    if GREY["on"]:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(tex.outputs["Color"], bw.inputs["Color"])
        nt.links.new(bw.outputs["Val"], p.inputs["Base Color"])
    else:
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

def _ring_curve(name: str, rings, box_h: float, z: float, fill: bool, mat) -> bpy.types.Object:
    """Land as filled shapes, or (fill False) its coastline as thin tubes without the clip box's edges."""
    if not fill:
        rings = [p for r in rings for p in geom.open_paths(r, 1000.0, box_h)]
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D" if fill else "3D"
    if fill:
        cu.fill_mode = "BOTH"
        cu.extrude = 0.012
    else:
        cu.bevel_depth = 0.014
        cu.bevel_resolution = 1
    for ring in rings:
        sp = cu.splines.new("POLY")
        sp.points.add(len(ring) - 1)
        for i, (x, y) in enumerate(ring):
            px, py = geom.box_to_plate(x, y, box_h)
            sp.points[i].co = (px, py, 0, 1)
        sp.use_cyclic_u = fill
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.location = (0, 0, z)
    ob.data.materials.append(mat)
    return ob


def build_map(world: dict, shot: dict, job: dict):
    """Dark land with a bright coastline lying on the crosshatch floor (the sea is the floor itself), big
    country names on the land, the route drawn in red, concentric red rings pulsing on the target; with the
    camera move 'fly' the shot starts wide and comes down onto the target."""
    mp = job["map"]
    box_h = mp["box_h"]
    land = _ring_curve("bf_land", mp["rings"], box_h, 0.02, True, clay(world, "#4E535B", "bf_land"))
    coast = _ring_curve("bf_coast", mp["rings"], box_h, 0.04, False, material("bf_coast", "#E8EBEF", 0.4, 1.4))
    tilt = math.radians(shot.get("map_turn_deg", -8))
    root = bpy.data.objects.new("bf_map_root", None)
    bpy.context.collection.objects.link(root)
    root.rotation_euler = (0, 0, tilt)
    for ob in (land, coast):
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

    for lb in mp.get("labels", []):
        px, py = geom.box_to_plate(lb["x"], lb["y"], box_h)
        t = text(lb["name"].upper(), world["type"]["title_font"], lb.get("size", 1.2),
                 material("bf_country", "#7D838C", 0.6, 0.25), (px, py, 0.05),
                 rot=(0, 0, math.radians(lb.get("rot_deg", 0))), spacing=1.25)
        t.parent = root

    label_mat = material("bf_label", world["type"]["title_color"], 0.5, 0.8)
    dot_mat = material("bf_dot", "#C9CDD3", 0.5, 0.6)
    rings = []
    for pl in mp["places"]:
        px, py = geom.box_to_plate(pl["x"], pl["y"], box_h)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.06 if pl.get("target") else 0.07, depth=0.04, location=(px, py, 0.07))
        dot = bpy.context.object
        dot.data.materials.append(acc if pl.get("target") else dot_mat)
        dot.parent = root
        size = 0.34 if pl.get("target") else 0.42
        rot = math.radians(pl.get("label_rot_deg", 0))
        if pl.get("target"):
            # the name sits off the rings, turned along the coast like a chart label
            ox, oy = pl.get("label_offset", [-0.45, -0.75])
            loc = (px + ox, py + oy, 0.07)
            t = text(pl["name"], world["type"]["label_font"], size, label_mat, loc, rot=(0, 0, rot),
                     align="LEFT", spacing=1.1)
            for k in range(3):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.018, location=(px, py, 0.08))
                ring = bpy.context.object
                m = material(f"bf_ring{k}", world["accent"]["color"], 0.4, world["accent"]["emission"])
                m.blend_method = "BLEND"
                m.shadow_method = "NONE"
                ring.data.materials.append(m)
                ring.parent = root
                rings.append((ring, m))
        else:
            side = -1 if pl.get("label_side", "below") == "below" else 1
            t = text(pl["name"], world["type"]["label_font"], size, label_mat,
                     (px, py + side * (size * 0.9 + 0.12), 0.07), rot=(0, 0, rot), align="CENTER", spacing=1.1)
        t.parent = root
    key_light(world, dist=14, azimuth_deg=-30, power_scale=2.0, size_scale=3.0)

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
    base = {"eye": (cx - 0.6, cy - d * 0.78, d * 0.55), "target": (cx, cy + 0.3, 0),
            "eye2": (tx - 0.9, ty - 3.4, 2.3), "target2": (tx - 0.2, ty + 0.2, 0), "fstop": 8.0}
    draw = shot.get("route_draw", [0.05, 0.4])

    def update(t: float, t_s: float) -> None:
        k = geom.smooth((t - draw[0]) / max(1e-6, draw[1] - draw[0]))
        rc.bevel_factor_end = max(0.001, k)
        for i, (ring, m) in enumerate(rings):
            # three rings leave the target one after another, growing and fading out
            ph = (t_s / 1.6 + i / 3) % 1.0
            on = 1.0 if k >= 0.999 else 0.0
            sc = 0.25 + 1.0 * ph
            ring.scale = (sc, sc, 1) if on else (1e-3, 1e-3, 1)
            bsdf = m.node_tree.nodes["Principled BSDF"]
            bsdf.inputs["Emission Strength"].default_value = world["accent"]["emission"] * (1 - ph) ** 1.5 * on
            bsdf.inputs["Alpha"].default_value = (1 - ph) * on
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
        if shot.get("rim", True):
            rim_light(world, a["path"], w_m, obj_h, 0.5 + obj_h / 2)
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


def rim_light(world: dict, path: str, w_m: float, h_m: float, z: float) -> None:
    """A back light for a flat cut-out: a light can't reach the photo's edge from behind, so the edge it
    would catch is drawn: the same silhouette, glowing, a hair behind and offset up and to the light's side;
    the front cut-out covers all of it but a thin rim. A cool pool of light on the floor behind the plinth
    separates the dark object from the dark set."""
    r = world.get("rim", {})
    color = r.get("color", "#CFDDF2")
    off = r.get("offset", 0.006)
    m = bpy.data.materials.new("bf_rim")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*geom.hex_rgb(color), 1)
    em.inputs["Strength"].default_value = r.get("strength", 2.2)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.blend_method = "CLIP"
    m.shadow_method = "NONE"
    m.alpha_threshold = 0.5
    bpy.ops.mesh.primitive_plane_add(size=1, location=(off * h_m, 0.04, z + off * h_m))
    ob = bpy.context.object
    ob.name = "bf_rim"
    ob.scale = (w_m, h_m, 1)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.data.materials.append(m)
    data = bpy.data.lights.new("bf_rim_pool", "SPOT")
    data.energy = r.get("pool_w", 1600)
    data.spot_size = math.radians(48)
    data.spot_blend = 0.8
    data.shadow_soft_size = 1.0
    data.color = geom.hex_rgb(color)
    li = bpy.data.objects.new("bf_rim_pool", data)
    bpy.context.collection.objects.link(li)
    li.location = (1.2, 4.5, 6.5)
    li.rotation_euler = geom.look_rotation(li.location, (0, 2.2, 0))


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


# --- parallax_scene: an archive print split into planes in depth (people, ships, places come from prints) ---

def layer_material(name: str, path: str, strength: float) -> bpy.types.Material:
    """A print layer as light, not as a lit surface: the grade was done on the picture (noir), so the
    plane shows it as it is; fog in front of it still dims and pales the far planes."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    tex.extension = "EXTEND"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND"
    m.shadow_method = "NONE"
    m.show_transparent_back = False
    return m


def build_parallax(world: dict, shot: dict, job: dict):
    """An archive print in depth: its planes (studio/depth_layers.py) stood at different distances, each
    sized so that from the start pose they line up into the original picture; the camera moves and the
    near planes slide against the far ones. Fog between them, the title between the farthest plane and the
    next, a red mark drawn on the plane that holds the marked place."""
    px = job["parallax"]
    iw, ih = px["size"]
    layers = px["layers"]
    lens = shot.get("lens", 35)
    half = 18.0 / lens                                   # tan(hfov/2), 36 mm sensor
    aspect = job["render"]["width"] / job["render"]["height"]
    dn = shot.get("depth", {})
    far, near = dn.get("far", 40.0), dn.get("near", 12.0)
    bands = [l for l in layers if l["kind"] == "band"]
    # inverse depth spaced evenly: equal steps of parallax between neighbouring planes
    inv = [1 / far + (1 / near - 1 / far) * i / max(1, len(bands) - 1) for i in range(len(bands))]
    dist = {l["order"]: 1 / v for l, v in zip(bands, inv)}
    for l in layers:
        if l["kind"] == "subject":
            dist[l["order"]] = near * 0.8
    over = shot.get("overscan", 1.18)
    fy = shot.get("frame_y", 0.5)                        # which part of the print's height the frame shows
    z0 = 2.0

    def plane_dims(d: float) -> tuple[float, float]:
        vis_w = 2 * d * half
        w_m = max(over * vis_w, over * vis_w / aspect * iw / ih)
        return w_m, w_m * ih / iw

    def to_world(d: float, x: float, y: float) -> tuple[float, float, float]:
        w_m, h_m = plane_dims(d)
        return ((x - 0.5) * w_m, d, z0 + (fy - y) * h_m)

    strength = world.get("parallax", {}).get("exposure", 1.0)
    for l in layers:
        d = dist[l["order"]]
        w_m, h_m = plane_dims(d)
        bpy.ops.mesh.primitive_plane_add(size=1, location=to_world(d, 0.5, 0.5))
        ob = bpy.context.object
        ob.name = f"bf_layer{l['order']}"
        ob.scale = (w_m, h_m, 1)
        ob.rotation_euler = (math.radians(90), 0, 0)
        ob.data.materials.append(layer_material(f"bf_layer{l['order']}", l["path"], strength))

    if shot.get("title"):
        d_far = dist[bands[0]["order"]]
        d_next = dist[bands[1]["order"]] if len(bands) > 1 else d_far * 0.8
        d = (d_far + d_next) / 2
        vis_w = 2 * d * half
        size = shot.get("title_size", vis_w * shot.get("title_width", 0.62) / (0.78 * max(1, len(shot["title"]))))
        tx = shot.get("title_x", 0.5)
        loc = to_world(d, tx, shot.get("title_y", 0.3))
        title_mat = material("bf_title", world["type"]["title_color"], 0.5, 1.0)
        text(shot["title"].upper(), world["type"]["title_font"], size, title_mat, loc,
             rot=(math.radians(90), 0, 0), extrude=0.0, spacing=1.05)

    bars = []
    mk = shot.get("mark")
    if mk:
        i = px.get("accent_layer", 0)
        d = dist[layers[i]["order"]] - 0.05
        w_m, h_m = plane_dims(d)
        th = h_m * 0.004
        x0, y0, x1, y1 = mk["x"], mk["y"], mk["x"] + mk["w"], mk["y"] + mk["h"]
        acc = accent(world, 0.8)
        if mk.get("kind", "box") == "underline":
            specs = [((x0 + x1) / 2, y1, (mk["w"] * w_m, 0.01, th), "x")]
        else:
            specs = [((x0 + x1) / 2, y0, (mk["w"] * w_m, 0.01, th), "x"),
                     (x1, (y0 + y1) / 2, (th, 0.01, mk["h"] * h_m), "z"),
                     ((x0 + x1) / 2, y1, (mk["w"] * w_m, 0.01, th), "x"),
                     (x0, (y0 + y1) / 2, (th, 0.01, mk["h"] * h_m), "z")]
        for j, (x, y, size, axis) in enumerate(specs):
            b = box(f"bf_mark{j}", size, to_world(d, x, y), acc)
            bars.append((b, size, axis))

    haze(shot.get("haze", 0.012))
    if shot.get("beam", True):
        data = bpy.data.lights.new("bf_beam", "SPOT")
        data.energy = shot.get("beam_w", 9000)
        data.spot_size = math.radians(30)
        data.spot_blend = 0.6
        data.color = geom.hex_rgb(world["light"]["color"])
        li = bpy.data.objects.new("bf_beam", data)
        bpy.context.collection.objects.link(li)
        li.location = (-far * 0.35, far * 0.25, z0 + far * 0.45)
        li.rotation_euler = geom.look_rotation(li.location, (0, far * 0.6, z0))

    d_mid = 1 / ((1 / far + 1 / near) / 2)
    base = {"eye": (0.0, 0.0, z0), "target": (0.0, d_mid, z0), "focus": (0.0, d_mid, z0), "fstop": 11}
    at = shot.get("mark_at", 0.4)

    def update(t: float, t_s: float) -> None:
        for j, (b, size, axis) in enumerate(bars):
            k = geom.smooth((t - at - j * 0.06) / 0.12)
            sx, sy, sz = size
            b.scale = (max(1e-4, sx * k), sy, sz) if axis == "x" else (sx, sy, max(1e-4, sz * k))
    return base, update


def build_card(world: dict, shot: dict, job: dict):
    """Big lettering standing on the grid floor: a case-title sting, or the one number the narration says.
    The title slides up into place, a red rule draws out under it, a small red kicker above and a grey line
    below. No picture: a card is type, so it only carries what the voice says."""
    ty = world["type"]
    z0, y0 = 2.3, 4.0
    n = max(1, len(shot["title"]))
    size = shot.get("title_size", min(2.6, 10.0 / (0.74 * n)))
    title_w = min(11.0, 0.6 * size * n)
    title = text(shot["title"].upper(), ty["title_font"], size, material("bf_title", ty["title_color"], 0.5, 1.2),
                 (0, y0, z0), rot=(math.radians(90), 0, 0), extrude=0.06, spacing=1.04)
    acc = accent(world)
    rule = box("bf_rule", (title_w, 0.05, 0.07), (0, y0 - 0.05, z0 - size * 0.62), acc)
    kicker = sub = None
    if shot.get("kicker"):
        kicker = text(shot["kicker"].upper(), ty["label_font"], 0.42, acc, (0, y0, z0 + size * 0.62 + 0.35),
                      rot=(math.radians(90), 0, 0), spacing=1.25)
    if shot.get("sub"):
        sub = text(shot["sub"].upper(), ty["label_font"], 0.36, material("bf_sub", ty["small_color"], 0.6, 0.6),
                   (0, y0, z0 - size * 0.62 - 0.55), rot=(math.radians(90), 0, 0), spacing=1.15)
    key_light(world, target=(0, y0, z0), dist=11, azimuth_deg=-40, power_scale=1.2)
    spot(world, (0, y0 - 1.0, 0), 8.0, 2400, 40)
    base = {"eye": (0.0, -9.0, 1.6), "target": (0, y0, z0 - 0.2)}

    def update(t: float, t_s: float) -> None:
        k = geom.smooth(t_s / 0.45)
        title.location = (0, y0 + (1 - k) * 1.5, z0 - (1 - k) * 0.6)
        r = geom.smooth((t_s - 0.25) / 0.4)
        rule.scale = (max(1e-4, title_w * r), 0.05, 0.07)
        for ob, delay in ((kicker, 0.15), (sub, 0.45)):
            if ob is not None:
                j = geom.smooth((t_s - delay) / 0.4)
                ob.location = (0, y0 + (1 - j) * 3.0, ob.location[2])
    return base, update


# --- set: real 3D models (Sketchfab, Poly Haven) in the world's clay on the black floor (round 7) ----------

def import_model(path: str, name: str) -> tuple[bpy.types.Object, list[bpy.types.Object]]:
    """A glTF file under one empty; its meshes."""
    before = set(bpy.data.objects)
    res = bpy.ops.import_scene.gltf(filepath=path)
    if "FINISHED" not in res:
        raise RuntimeError(f"glTF import failed: {path}")
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"{path}: no meshes in the model")
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    return root, meshes


def bbox(meshes) -> tuple[list[float], list[float]]:
    from mathutils import Vector  # type: ignore[import-not-found]
    bpy.context.view_layer.update()
    lo, hi = [1e18] * 3, [-1e18] * 3
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = [min(a, b) for a, b in zip(lo, w)]
            hi = [max(a, b) for a, b in zip(hi, w)]
    return lo, hi


def dress(meshes, cmat, amat, whole: bool, parts: list[str]) -> int:
    """Every surface in clay; the whole model, or the parts whose object or material name holds one of
    `parts`, in the red accent. Slots are switched to the object, so shared meshes are not changed for
    other copies. Returns how many objects went red."""
    red = 0
    for o in meshes:
        names = [o.name, o.data.name] + [sl.material.name for sl in o.material_slots if sl.material]
        hot = whole or any(p.lower() in n.lower() for p in parts for n in names)
        mat = amat if hot else cmat
        red += hot
        if not o.material_slots:
            o.data.materials.append(mat)
        for sl in o.material_slots:
            sl.link = "OBJECT"
            sl.material = mat
    return red


def place_model(spec: dict, path: str, cmat, amat, idx: int):
    """One model on the floor: scaled to its height or length, centred on (x, y), standing on z, turned."""
    root, meshes = import_model(path, f"bf_model{idx}")
    if spec.get("keep_parts"):
        keep = [o for o in meshes if any(k.lower() in o.name.lower() for k in spec["keep_parts"])]
        if not keep:
            raise RuntimeError(f"model '{spec['cast']}': no object name contains {', '.join(spec['keep_parts'])}")
        for o in meshes:
            if o not in keep:
                bpy.data.objects.remove(o, do_unlink=True)
        meshes = keep
    lo, hi = bbox(meshes)
    size = [b - a for a, b in zip(lo, hi)]
    if "height_m" in spec:
        k = spec["height_m"] / max(1e-6, size[2])
    else:
        k = spec["length_m"] / max(1e-6, size[0], size[1])
    holder = bpy.data.objects.new(f"bf_place{idx}", None)
    bpy.context.collection.objects.link(holder)
    root.parent = holder
    root.scale = (k, k, k)
    root.location = (-(lo[0] + hi[0]) / 2 * k, -(lo[1] + hi[1]) / 2 * k, -lo[2] * k)
    holder.location = (spec.get("x", 0.0), spec.get("y", 0.0), spec.get("z", 0.0))
    holder.rotation_euler = (0, 0, math.radians(spec.get("rot_deg", 0.0)))
    red = dress(meshes, cmat, amat, bool(spec.get("accent")), spec.get("accent_parts", []))
    if spec.get("accent_parts") and not red:
        raise RuntimeError(f"model '{spec['cast']}': no object or material name contains "
                           f"{', '.join(spec['accent_parts'])}; nothing would be red")
    return meshes


def build_set(world: dict, shot: dict, job: dict):
    """Real models in one clay on the black floor, one cool key and a rim from behind, the red only on what
    matters (a model, parts of one, or the wire), the place's name standing big in the scene. The camera is
    framed round the models (view: azimuth, elevation, distance in sizes of the group) and moves at a constant
    speed, so it is still moving when the flash cuts away."""
    st = world.get("set", {})
    cmat, amat = clay(world), accent(world, 0.7)
    groups: dict[str, list] = {}
    n = 0
    for spec in shot["models"]:
        for c in range(spec.get("copies", 1)):
            s2 = {**spec, "x": spec.get("x", 0.0) + c * spec.get("gap_m", 0.0)}
            groups.setdefault(spec["cast"], []).extend(place_model(s2, job["assets"][spec["cast"]]["path"], cmat, amat, n))
            n += 1
    allm = [o for g in groups.values() for o in g]
    lo, hi = bbox(allm)
    view = shot.get("view", {})
    look = groups.get(view.get("look", ""), allm)
    llo, lhi = bbox(look) if look is not allm else (lo, hi)
    c = [(a + b) / 2 for a, b in zip(llo, lhi)]
    radius = max(0.5, math.dist(llo, lhi) / 2)
    group_r = max(0.5, math.dist(lo, hi) / 2)
    target = (c[0], c[1], llo[2] + view.get("height", 0.4) * (lhi[2] - llo[2]))
    az, el = math.radians(view.get("azimuth_deg", -25)), math.radians(view.get("elevation_deg", 16))
    d = view.get("distance", 1.7) * radius + radius
    eye = (target[0] + d * math.sin(az) * math.cos(el), target[1] - d * math.cos(az) * math.cos(el),
           max(0.15, target[2] + d * math.sin(el)))

    wire = None
    if shot.get("wire"):
        w = shot["wire"]
        cu = bpy.data.curves.new("bf_wire", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = w.get("radius", st.get("wire_radius", 0.06))
        cu.bevel_resolution = 4
        sp = cu.splines.new("NURBS" if len(w["points"]) > 2 else "POLY")
        sp.points.add(len(w["points"]) - 1)
        for i, (x, y, z) in enumerate(w["points"]):
            sp.points[i].co = (x, y, z, 1)
        sp.use_endpoint_u = True
        sp.order_u = min(4, len(w["points"]))
        wire = bpy.data.objects.new("bf_wire", cu)
        bpy.context.collection.objects.link(wire)
        wmat = accent(world, 0.9)
        wire.data.materials.append(wmat)
        wbsdf = wmat.node_tree.nodes["Principled BSDF"]
        live = (tuple(wbsdf.inputs["Base Color"].default_value), wbsdf.inputs["Emission Strength"].default_value)
        dead = (*geom.hex_rgb(world["floor"]["color"]), 1)

    title = None
    if shot.get("title"):
        nch = max(1, len(shot["title"]))
        size = shot.get("title_size", max(0.6, 2.4 * group_r / (0.7 * nch)))
        # behind the models as the camera sees them, standing on the floor
        vx, vy = target[0] - eye[0], target[1] - eye[1]
        vn = math.hypot(vx, vy) or 1.0
        back = group_r * 1.1
        # its lower edge above the middle of the models, so the name is read over them, not hidden behind
        z = max(size * 0.62, 0.3 * (hi[2] - lo[2]) + size * 0.55)
        loc = shot.get("title_at") or (target[0] + vx / vn * back, target[1] + vy / vn * back, z)
        tmat = material("bf_title", st.get("title_color", world["type"]["title_color"]), 0.5,
                        st.get("title_emission", 0.9))
        title = text(shot["title"].upper(), world["type"]["title_font"], size, tmat, tuple(loc),
                     rot=(math.radians(90), 0, math.atan2(eye[0] - loc[0], -(eye[1] - loc[1])) * 0.35),
                     extrude=size * 0.06, spacing=1.04)

    k = max(1.0, group_r / 4.0)
    key_light(world, target=target, dist=12 * k, azimuth_deg=-40, power_scale=st.get("key_scale", 1.6) * k * k,
              size_scale=k)
    rim = bpy.data.lights.new("bf_set_rim", "SPOT")
    rim.energy = st.get("rim_w", 2600) * k * k
    rim.spot_size = math.radians(55)
    rim.spot_blend = 0.6
    rim.shadow_soft_size = 1.0 * k
    rim.color = geom.hex_rgb(st.get("rim_color", world["light"]["color"]))
    li = bpy.data.objects.new("bf_set_rim", rim)
    bpy.context.collection.objects.link(li)
    li.location = (c[0] + 3 * k, hi[1] + 6 * k, hi[2] + 7 * k)
    li.rotation_euler = geom.look_rotation(li.location, (c[0], c[1], llo[2]))
    if shot.get("haze"):
        haze(shot["haze"])
    base = {"eye": eye, "target": target, "focus": target, "unit": radius, "fstop": 5.6}
    draw = (shot.get("wire") or {}).get("draw", [0.0, 0.6])

    def update(t: float, t_s: float) -> None:
        if wire is not None:
            wire.data.bevel_factor_end = max(0.001, geom.smooth((t - draw[0]) / max(1e-6, draw[1] - draw[0])))
            if "dies_at" in shot["wire"]:
                # the line goes dead: the red drains out of the wire to the colour of the floor
                k = geom.smooth((t - shot["wire"]["dies_at"]) / 0.12)
                wbsdf.inputs["Base Color"].default_value = tuple(a + (b - a) * k for a, b in zip(live[0], dead))
                wbsdf.inputs["Emission Strength"].default_value = live[1] * (1 - k)
        if title is not None:
            j = geom.smooth(t_s / 0.5)
            title.location[2] = title["z0"] - (1 - j) * title["drop"]
    if title is not None:
        title["z0"] = title.location[2]
        title["drop"] = title.data.size * 0.5
    return base, update


BUILDERS = {"map": build_map, "document": build_document, "hero": build_hero, "cutaway": build_cutaway,
            "parallax_scene": build_parallax, "card": build_card, "set": build_set}


T0 = __import__("time").time()


def run(job: dict) -> int:
    world, shot, r = job["world"], job["shot"], job["render"]
    if shot["type"] not in BUILDERS:
        print(f"[scene_builder] unknown shot type '{shot['type']}' (known: {', '.join(TYPES)})", file=sys.stderr)
        return 2
    reset()
    GREY["on"] = bool(world.get("prints", {}).get("grey"))
    sc = setup_render(world, r)
    if shot["type"] != "parallax_scene":
        grid_floor(world)
    base, update = BUILDERS[shot["type"]](world, shot, job)
    cam = camera(shot.get("lens", 35))
    dof = world.get("camera", {}).get("dof", False) and bool(sc["bf_eevee"]["dof"])
    cam.data.dof.use_dof = dof
    cam.data.dof.aperture_fstop = shot.get("fstop", base.get("fstop", world.get("camera", {}).get("fstop", 2.8)))
    cm = shot.get("camera", {"move": "push", "amount": 0.12})
    out = Path(r["out"])
    out.mkdir(parents=True, exist_ok=True)
    n = r["frames"]
    frames = r.get("only") or list(range(n))
    import time

    def pose(f: int) -> None:
        t = f / max(1, n - 1)
        update(t, f / r["fps"])
        amount = cm.get("amount", 0.12)
        if shot["type"] == "set" and cm["move"] in ("truck", "rise"):
            amount *= base["unit"]          # metres for a set are sizes of the model in view
        eye, tgt = geom.camera_pose(cm["move"], amount, t, base, ease=shot["type"] != "set")
        cam.location = eye
        cam.rotation_euler = geom.look_rotation(eye, tgt)
        if dof:
            cam.data.dof.focus_distance = max(0.2, math.dist(eye, base.get("focus", tgt)))

    clock = {"t": time.time()}
    print(f"[scene_builder] setup {clock['t'] - T0:.2f}s", flush=True)

    def tick(f: int) -> None:
        now = time.time()
        print(f"[scene_builder] frame {f} {now - clock['t']:.2f}s", flush=True)
        clock["t"] = now

    if len(frames) > 1 and frames == list(range(frames[0], frames[-1] + 1)):
        # one animation render: EEVEE keeps its engine, shaders and shadow maps between frames, instead of
        # starting a new render per frame; the motion is set by a frame handler, so frame N is the same
        # picture as a still at frame N
        bpy.app.handlers.frame_change_pre.append(lambda scene, *a: pose(scene.frame_current))
        bpy.app.handlers.render_post.append(lambda scene, *a: tick(scene.frame_current))
        sc.frame_start, sc.frame_end = frames[0], frames[-1]
        sc.render.filepath = str(out / "#####")
        bpy.ops.render.render(animation=True)
    else:
        for f in frames:
            pose(f)
            sc.frame_set(f)
            sc.render.filepath = str(out / f"{f:05d}.png")
            bpy.ops.render.render(write_still=True)
            tick(f)
    written = sum((out / f"{f:05d}.png").exists() for f in frames)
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
